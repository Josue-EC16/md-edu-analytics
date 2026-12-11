"""Resultados de la segunda iteración; interpretación posterior a la selección congelada."""
import json
from datetime import datetime,timezone
import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import make_scorer,f1_score
from sklearn.tree import export_text
from threadpoolctl import threadpool_limits
from .core import *
from . import busqueda as search
from ..evaluacion import errors,calibration


def frame(path):
    f=pd.read_csv(path,sep=';',float_precision='round_trip')
    assert f._row_id.is_unique and f.Student_ID.is_unique
    return f


def flat(m):
    excluded={'by_class','confusion','confusion_normalized','high','classes','ece_by_class'}
    out={k:v for k,v in m.items() if k not in excluded}
    out.update({f'{k}_high':v for k,v in m['high'].items()})
    return out


def datasets(d):
    records={}
    for s in ESCENARIOS:
        for family in ['referencia']+MODELOS:
            for protocol in ['exterior_OOF','confirmacion_interna']:
                path=(d/s/f'{family}_predicciones_exteriores.csv' if protocol=='exterior_OOF' else
                      d/s/'confirmacion/evaluados'/f'{family}_predicciones.csv')
                records[(protocol,s,family)]=frame(path)
    return records


def pareto_flags(data):
    values=data[['recall_high','precision_high','macro_f1']].to_numpy(float)
    unique,inverse=np.unique(values,axis=0,return_inverse=True)
    order=np.lexsort((-unique[:,2],-unique[:,1],-unique[:,0]));front=[];flags=np.zeros(len(unique),bool)
    for k in order:
        point=unique[k]
        if front:
            prior=unique[front]
            if np.any(np.all(prior>=point-TOL,axis=1)&np.any(prior>point+TOL,axis=1)):continue
        flags[k]=True;front.append(k)
    return flags[inverse]


def interpretation(d):
    out=d/'interpretabilidad'
    if (out/'recibo.json').exists():check_receipt(out);return
    out.mkdir(parents=True,exist_ok=True);X,y,t=dataset('validation');importance=[];coefficients=[]
    old=pd.read_csv(LEGACY/'interpretabilidad/importancia_variables.csv',sep=';')
    structure={}
    for family in MODELOS:
        wrapped=joblib.load(d/'principal/confirmacion/evaluados'/f'{family}.joblib')
        clf=wrapped.pipeline.named_steps['clasificador'];names=wrapped.pipeline.named_steps['preprocesamiento'].get_feature_names_out()
        # Callable multiclase: evita el pos_label binario implícito del adaptador
        # make_scorer con el wrapper y etiquetas textuales en sklearn 1.7.2.
        def scorer(estimator,features,truth):
            return f1_score(truth,estimator.predict(features),average='macro',labels=CLASES,zero_division=0)
        with threadpool_limits(limits=1):
            result=permutation_importance(wrapped,X,y,scoring=scorer,n_repeats=5,random_state=42,n_jobs=1)
        for i,c in enumerate(X):
            historic=old[(old.family==family)&(old.method=='permutation_macro_f1')&(old.feature==c)]
            oldmean=float(historic.iloc[0]['mean'])
            importance.append({'family':family,'method':'permutation_macro_f1','feature':c,
                'mean':result.importances_mean[i],'std':result.importances_std[i],'iteration1_mean':oldmean,
                'delta_mean':result.importances_mean[i]-oldmean,
                **{f'repetition_{j}':v for j,v in enumerate(result.importances[i])}})
        if family=='logistica':
            for c,values in zip(clf.classes_,clf.coef_):
                for feature,v in zip(names,values):coefficients.append({'class':c,'feature':feature,'coefficient':v})
        else:
            for feature,v in zip(names,clf.feature_importances_):importance.append({'family':family,
                'method':'impurity','feature':feature,'mean':v,'std':0.})
            (out/'reglas_arbol.txt').write_text(export_text(clf,feature_names=list(names),max_depth=clf.get_depth()+1,
                decimals=6),encoding='utf-8',newline='\n')
            transformed=wrapped.pipeline.named_steps['preprocesamiento'].transform(X)
            leaves=clf.apply(transformed);paths=[];leafrows=[]
            for leaf in np.unique(leaves):
                mask=leaves==leaf
                leafrows.append({'leaf':int(leaf),'validation_rows':int(mask.sum()),
                    **{f'actual_{c}':int(np.sum(np.asarray(y)[mask]==c)) for c in CLASES},
                    **{f'training_weighted_fraction_{c}':float(clf.tree_.value[leaf,0,list(clf.classes_).index(c)]) for c in CLASES},
                    'training_n_node_samples':int(clf.tree_.n_node_samples[leaf]),
                    'training_weighted_n_node_samples':float(clf.tree_.weighted_n_node_samples[leaf])})
            # Tres rutas de hojas diferentes, seleccionadas por orden de fila, no por acierto.
            chosen=[]
            for i,leaf in enumerate(leaves):
                if leaf not in [leaves[j] for j in chosen]:chosen.append(i)
                if len(chosen)==3:break
            for i in chosen:
                nodes=clf.decision_path(transformed[i:i+1]).indices;steps=[]
                for node in nodes:
                    f=clf.tree_.feature[node]
                    if f>=0:
                        v=float(transformed[i,f]);cut=float(clf.tree_.threshold[node])
                        steps.append({'node':int(node),'feature':str(names[f]),'value':v,'threshold':cut,
                            'operator':'<=' if v<=cut else '>','impurity':float(clf.tree_.impurity[node]),
                            'training_samples':int(clf.tree_.n_node_samples[node])})
                paths.append({'_row_id':int(t.iloc[i]._row_id),'Student_ID':int(t.iloc[i].Student_ID),
                    'actual':str(y.iloc[i]),'leaf':int(leaves[i]),'steps':steps,
                    'leaf_argmax':str(clf.predict(transformed[i:i+1])[0]),
                    'final_prediction':str(wrapped.predict(X.iloc[i:i+1])[0]),'high_threshold':wrapped.threshold,
                    'interpretation':'Seguir las comparaciones sobre características transformadas; después aplicar el umbral High si existe.'})
            structure={'depth':clf.get_depth(),'nodes':clf.tree_.node_count,'leaves':clf.get_n_leaves(),
                'estimator_classes':clf.classes_.tolist(),'high_threshold':wrapped.threshold,'paths':paths,
                'root_feature':str(names[clf.tree_.feature[0]]),'training_class_values_are_weighted':True}
            write_csv(out/'distribucion_hojas.csv',pd.DataFrame(leafrows))
    write_csv(out/'importancia_variables.csv',pd.DataFrame(importance))
    write_csv(out/'coeficientes_logistica.csv',pd.DataFrame(coefficients))
    write_json(out/'arbol_estructura_y_rutas.json',structure)
    numeric=dataset()[0].select_dtypes(include='number')
    write_csv(out/'correlaciones_predictoras.csv',numeric.corr(method='spearman').rename_axis('variable').reset_index())
    receipt(out)


def historical_rows():
    rows=[];classrows=[]
    for s in ESCENARIOS:
        for family in ['referencia']+MODELOS:
            for protocol in ['exterior_OOF','confirmacion_interna']:
                path=(LEGACY/s/f'{family}_predicciones_exteriores.csv' if protocol=='exterior_OOF' else
                      LEGACY/'confirmacion'/f'{s}_{family}_predicciones.csv')
                f=frame(path);p=f[['prob_'+c for c in CLASES]].to_numpy();m=evaluate(f.actual,f.predicted,p)
                rows.append({'iteration':1,'protocol':protocol,'scenario':s,'family':family,**flat(m)})
    for family,name in [('arbol','arbol'),('referencia','logistica'),('random_forest','random_forest')]:
        f=frame(HIST/'principal'/name/'predicciones_validacion.csv');p=f[['prob_'+c for c in CLASES]].to_numpy()
        rows.append({'iteration':0,'protocol':'Fase4_validacion_historica','scenario':'principal','family':family,
            'source':'Fase4 fixed validation; same samples, different selection history',**flat(evaluate(f.actual,f.predicted,p))})
    return rows


def counters(d):
    records=[];warnings_rows=[]
    for p in d.glob('*/**/interiores/*/*/ajustes.json'):
        x=read_json(p);records.append({'kind':'inner','family':x['family'],'scenario':x['scenario'],
            'stage':x['stage'],'config_key':x['config_key'],'params':canonical(x['params']),
            'new_fits':x['new_fits'],'reused_fits':x['reused_fits'],'fit_seconds_new':x['fit_seconds_new'],
            'converged':x['converged'],'origin':x.get('origin'),'iterations':canonical([f.get('iterations') for f in x['folds']])})
        for fold in x['folds']:
            for w in fold.get('warnings',[]):warnings_rows.append({'path':p.relative_to(d).as_posix(),'fold':fold['fold'],**w})
    for p in d.glob('*/**/complejidad/*.json'):
        x=read_json(p);records.append({'kind':'complexity_tie_audit','new_fits':x['new_fits'],'reused_fits':0,
            'fit_seconds_new':x['fit_seconds_new'],'source':p.relative_to(d).as_posix()})
    for p in d.glob('*/**/evaluados/*_resultado.json'):
        x=read_json(p);log=x['fit'];records.append({'kind':'confirmation' if 'confirmacion' in str(p) else 'outer_refit',
            'family':p.name.removesuffix('_resultado.json'),'new_fits':log['new_fits'],
            'reused_fits':int(log['reused']),'fit_seconds_new':log['fit_seconds'],'source':p.relative_to(d).as_posix()})
    selected=read_json(d/'seleccion_final.json')
    for family,r in selected['models'].items():
        if r['refitted_export']:records.append({'kind':'approved_final_refit','family':family,'new_fits':1,
            'reused_fits':0,'fit_seconds_new':r['fit']['fit_seconds']})
    f=pd.DataFrame(records);write_csv(d/'comparaciones/entrenamientos.csv',f)
    write_csv(d/'comparaciones/advertencias.csv',pd.DataFrame(warnings_rows,columns=['path','fold','category','message']))
    summary={'inner_configurations':int((f.kind=='inner').sum()),'new_classifier_fits':int(f.new_fits.sum()),
        'reused_classifier_fits':int(f.reused_fits.sum()),'classifier_fit_seconds_new':float(f.fit_seconds_new.sum()),
        'new_random_forest_fits':0,'new_kmeans_fits':0,'warning_count':len(warnings_rows),
        'interpretation':'Accumulated fitting time excludes scoring, I/O, analysis, notebooks and checks.'}
    interior=f[f.kind=='inner']
    summary['unique_parameter_configurations_by_family']={family:int(interior[interior.family==family].config_key.nunique()) for family in MODELOS}
    summary['configuration_evaluations_per_family_selection']=120
    summary['threshold_and_argmax_policies_evaluated']=178560
    timing=d/'tiempos_busqueda.json'
    if not timing.exists():
        portions=[]
        for name,endpaths in [('busqueda',list(d.glob('*/metricas_exteriores.json'))),
                              ('congelacion',[d/'configuraciones_congeladas.json'])]:
            startpath=d/f'inicio_{name}_operativo.json'
            if startpath.exists():
                # El primer lanzamiento se midió por hora real de inicio del proceso de Windows.
                startrecord=json.loads(startpath.read_text(encoding='utf-8-sig'))
                write_json(startpath,startrecord)
                started=pd.Timestamp(startrecord['started_utc']).timestamp()
                finished=max(p.stat().st_mtime for p in endpaths)
                portions.append({'stage':name,'started_utc':startrecord['started_utc'],
                    'finished_utc':datetime.fromtimestamp(finished,timezone.utc).isoformat(),
                    'wall_seconds':finished-started,
                    'measurement':'OS process start to last output write; includes selection/scoring/I-O, excludes subsequent process teardown'})
        if portions:write_json(timing,{'stages':portions,'wall_seconds':sum(x['wall_seconds'] for x in portions),
            'exceeds_two_hours':sum(x['wall_seconds'] for x in portions)>7200,
            'complete_protocol_authorized_even_if_exceeds_guide':True})
    if timing.exists():summary['search_wall']=read_json(timing)
    write_json(d/'tiempos.json',summary);return summary


def analyze(d=None):
    d=d or current();assert (d/'seleccion_final.json').exists()
    records=datasets(d);rows=[];classrows=[];cals=[];folds=[];paired=[];agreements=[];agree_rows=[];cmrows=[]
    source=pd.read_csv(ROOT/'dataset/ai_student_impact_dataset (1).csv',sep=';',float_precision='round_trip')
    errorstats=[];errorcats=[];errorrecords=[]
    for (protocol,s,family),f in records.items():
        p=f[['prob_'+c for c in CLASES]].to_numpy();m=evaluate(f.actual,f.predicted,p)
        meta={'iteration':2,'protocol':protocol,'scenario':s,'family':family}
        if protocol=='exterior_OOF':
            detail=read_json(d/s/'metricas_exteriores.json')[family]
            fitseconds=sum(v['fit']['fit_seconds'] for v in detail['folds']);inference=sum(v['inference_seconds'] for v in detail['folds'])
            trainmean=float(np.mean([v['train']['macro_f1'] for v in detail['folds']]))
            for k,v in enumerate(detail['folds']):folds.append({**meta,'outer_fold':k,**flat(v['metrics']),
                'train_macro_f1':v['train']['macro_f1'],'gap_macro_f1':v['train']['macro_f1']-v['metrics']['macro_f1'],
                'fit_seconds':v['fit']['fit_seconds'],'inference_seconds':v['inference_seconds'],
                'params':canonical(v['settings']['params']),'threshold':v['settings']['threshold']})
        else:
            detail=read_json(d/s/'confirmacion/evaluados'/f'{family}_resultado.json')
            fitseconds=detail['fit']['fit_seconds'];inference=detail['inference_seconds'];trainmean=detail['train']['macro_f1']
        rows.append({**meta,**flat(m),'fit_seconds_new':fitseconds,'inference_seconds':inference,
            'train_macro_f1':trainmean,'gap_macro_f1':trainmean-m['macro_f1']})
        for c,v in m['by_class'].items():classrows.append({**meta,'class':c,**v})
        for i,c in enumerate(CLASES):
            for j,predicted in enumerate(CLASES):cmrows.append({**meta,'actual':c,'predicted':predicted,
                'count':m['confusion'][i][j],'fraction_within_true_class':m['confusion_normalized'][i][j]})
        cals.extend([{**meta,**v} for v in calibration(f,f'{protocol}/{s}/{family}')])
        if s=='principal' and family in MODELOS:
            stat,cat,err=errors(f,f'iter2/{protocol}/{family}',source)
            errorstats.append(stat);errorcats.append(cat);err['protocol']=protocol;err['family']=family;errorrecords.append(err)
    combined=pd.DataFrame(historical_rows()+rows)
    out=d/'comparaciones';out.mkdir(exist_ok=True)
    write_csv(out/'comparacion_iteraciones.csv',combined)
    iteration_deltas=[]
    for protocol in ['exterior_OOF','confirmacion_interna']:
        for s in ESCENARIOS:
            for family in MODELOS:
                older=combined[(combined.iteration==1)&(combined.protocol==protocol)&(combined.scenario==s)&(combined.family==family)].iloc[0]
                newer=combined[(combined.iteration==2)&(combined.protocol==protocol)&(combined.scenario==s)&(combined.family==family)].iloc[0]
                row={'protocol':protocol,'scenario':s,'family':family,
                    'fn_reduced_vs_iteration1':int(older.fn_high-newer.fn_high),
                    'fp_additional_vs_iteration1':int(newer.fp_high-older.fp_high)}
                for metric in ['macro_f1','recall_high','precision_high','f2_high','accuracy']:
                    row['delta_'+metric]=float(newer[metric]-older[metric])
                    row['relative_delta_'+metric]=float((newer[metric]-older[metric])/older[metric]) if older[metric] else None
                iteration_deltas.append(row)
    write_csv(out/'diferencias_iteraciones.csv',pd.DataFrame(iteration_deltas))
    write_csv(out/'metricas_globales.csv',pd.DataFrame(rows));write_csv(out/'comparacion_modelos.csv',pd.DataFrame(rows))
    write_csv(out/'metricas_por_clase.csv',pd.DataFrame(classrows));write_csv(out/'resultados_validacion_cruzada.csv',pd.DataFrame(folds))
    write_csv(out/'metricas_f2_high.csv',combined[['iteration','protocol','scenario','family','f2_high']])
    write_csv(out/'calibracion.csv',pd.DataFrame(cals))
    write_csv(out/'matrices_confusion.csv',pd.DataFrame(cmrows))
    er=pd.concat(errorrecords,ignore_index=True)
    write_csv(out/'analisis_falsos_negativos.csv',er[er.group.isin(['FN_High_Medium','FN_High_Low'])])
    write_csv(out/'analisis_falsos_positivos.csv',er[er.group.isin(['FP_Low_High','FP_Medium_High'])])
    write_csv(out/'errores_todos.csv',er);write_csv(out/'errores_estadisticas.csv',pd.concat(errorstats,ignore_index=True))
    write_csv(out/'errores_categorias.csv',pd.concat(errorcats,ignore_index=True))
    for protocol in ['exterior_OOF','confirmacion_interna']:
        for s in ESCENARIOS:
            ref=records[protocol,s,'referencia'];refm=evaluate(ref.actual,ref.predicted)
            for family in MODELOS:
                f=records[protocol,s,family];m=evaluate(f.actual,f.predicted)
                assert np.array_equal(f._row_id,ref._row_id)
                reduced=refm['high']['fn']-m['high']['fn'];extra=m['high']['fp']-refm['high']['fp']
                pair={'protocol':protocol,'scenario':s,'family':family,'fn_reduced':reduced,'fp_additional':extra,
                    'additional_detections_per_extra_fp':reduced/extra if extra>0 else None,
                    'delta_macro_f1':m['macro_f1']-refm['macro_f1'],
                    'delta_recall_high':m['high']['recall']-refm['high']['recall'],
                    'delta_precision_high':m['high']['precision']-refm['high']['precision'],
                    'delta_f2_high':m['high']['f2']-refm['high']['f2'],
                    'wins':int(((f.predicted==f.actual)&(ref.predicted!=ref.actual)).sum()),
                    'losses':int(((f.predicted!=f.actual)&(ref.predicted==ref.actual)).sum())}
                for key,new,old in [('macro_f1',m['macro_f1'],refm['macro_f1']),
                    ('recall_high',m['high']['recall'],refm['high']['recall']),
                    ('precision_high',m['high']['precision'],refm['high']['precision']),
                    ('f2_high',m['high']['f2'],refm['high']['f2'])]:
                    pair['relative_delta_'+key]=(new-old)/old if old else None
                paired.append(pair)
            if s!='principal':continue
            a,b=records[protocol,s,'arbol'],records[protocol,s,'logistica']
            assert np.array_equal(a._row_id,b._row_id)
            joint=a[prep.TRAZABILIDAD+['actual']].copy();joint['arbol']=a.predicted;joint['logistica']=b.predicted
            ca=a.predicted==a.actual;cb=b.predicted==b.actual;ha=a.predicted=='High';hb=b.predicted=='High';truth=a.actual=='High'
            groups={'ambos_correctos':ca&cb,'ambos_incorrectos':~ca&~cb,'solo_arbol_correcto':ca&~cb,'solo_logistica_correcta':~ca&cb,
                'High_ambos':truth&ha&hb,'High_solo_arbol':truth&ha&~hb,'High_solo_logistica':truth&~ha&hb,'High_omitido_ambos':truth&~ha&~hb,
                'predicciones_coinciden':a.predicted==b.predicted,'predicciones_difieren':a.predicted!=b.predicted}
            for group,mask in groups.items():agreements.append({'protocol':protocol,'category':group,'n':int(mask.sum())})
            joint['protocol']=protocol;joint['both_wrong']=~ca&~cb;agree_rows.append(joint)
    write_csv(out/'diferencias_pareadas.csv',pd.DataFrame(paired))
    write_csv(out/'coincidencias_resumen.csv',pd.DataFrame(agreements));write_csv(out/'coincidencias_modelos.csv',pd.concat(agree_rows))
    foldtable=pd.DataFrame(folds);pairedfold=[]
    for s in ESCENARIOS:
        ref=foldtable[(foldtable.scenario==s)&(foldtable.family=='referencia')].set_index('outer_fold')
        for family in MODELOS:
            f=foldtable[(foldtable.scenario==s)&(foldtable.family==family)].set_index('outer_fold')
            for k in range(5):pairedfold.append({'scenario':s,'family':family,'outer_fold':k,
                **{f'delta_{m}':f.loc[k,m]-ref.loc[k,m] for m in ['macro_f1','recall_high','precision_high','f2_high']}})
    write_csv(out/'diferencias_pareadas_pliegues.csv',pd.DataFrame(pairedfold))
    allthresholds=[];configs=[];weights=[];pareto=[];sensitivity=[]
    frozen=read_json(d/'configuraciones_congeladas.json')
    for s in ESCENARIOS:
        for stage in [f'exterior_{i}' for i in range(5)]+['seleccion_final']:
            t=pd.read_csv(d/s/stage/'evaluacion_umbrales.csv',sep=';',float_precision='round_trip')
            allthresholds.append(t)
            if stage!='seleccion_final':continue
            ref=frozen['settings'][s]['reference_inner']
            for family in MODELOS:
                f=t[t.family==family].copy();f['pareto']=pareto_flags(f);pareto.append(f)
                for delta in [0.,.001,.0025,.005,.01,.02]:
                    for minimum in [.55,.60,.65,.70]:
                        mask=(f.macro_f1+TOL>=ref['macro_f1']-delta)&(f.precision_high+TOL>=minimum)&(f.recall_high>ref['recall_high']+TOL)&f.converged
                        sensitivity.append({'scenario':s,'family':family,'delta_macro_f1':delta,'min_precision':minimum,
                            'feasible_policies':int(mask.sum()),'feasible_configurations':int(f.loc[mask,'config_key'].nunique()),
                            'max_recall_high':float(f.loc[mask,'recall_high'].max()) if mask.any() else None,
                            'official':delta==DELTA and minimum==MIN_PRECISION})
                # Serie controlada argmax: solo cambia el peso dentro de cada grupo estructural/C.
                for _,v in f[f.threshold=='argmax'].iterrows():
                    params=json.loads(v.params);w=params.pop('class_weight')
                    weights.append({**v.to_dict(),'weight':canonical(w),'controlled_structure':canonical(params)})
    thresholdtable=pd.concat(allthresholds,ignore_index=True)
    write_csv(out/'evaluacion_umbrales.csv',thresholdtable)
    write_csv(out/'evaluacion_class_weight.csv',pd.DataFrame(weights))
    write_csv(d/'pareto/frontera_pareto.csv',pd.concat(pareto,ignore_index=True))
    descriptive=[]
    for s in ESCENARIOS:
        for family in MODELOS:
            f=combined[(combined.protocol=='exterior_OOF')&(combined.scenario==s)&combined.family.isin(['referencia',family])].copy()
            f['comparison_family']=family;f['pareto_descriptive_only']=pareto_flags(f);descriptive.append(f)
    write_csv(d/'pareto/frontera_exterior_descriptiva.csv',pd.concat(descriptive,ignore_index=True))
    write_csv(d/'sensibilidad/sensibilidad_criterios.csv',pd.DataFrame(sensitivity))
    configtable=thresholdtable.drop_duplicates(['scenario','stage','family','config_key'])
    write_csv(out/'hiperparametros_evaluados.csv',configtable)
    write_csv(out/'resultados_oof.csv',pd.concat([v.assign(scenario=s,family=f) for (p,s,f),v in records.items() if p=='exterior_OOF']))
    write_csv(out/'resultados_confirmacion.csv',pd.concat([v.assign(scenario=s,family=f) for (p,s,f),v in records.items() if p=='confirmacion_interna']))
    interpretation(d);timings=counters(d)
    oldcluster=read_json(LEGACY/'kmeans/evaluacion.json');check_receipt(LEGACY/'kmeans')
    write_json(d/'kmeans_reutilizado.json',{'source':(LEGACY/'kmeans').relative_to(ROOT).as_posix(),
        'receipt_sha256':sha(LEGACY/'kmeans/recibo.json'),'metrics':oldcluster,'new_fits':0})
    receipt(out)
    from .figuras import figures
    figures(d)
    return timings


def md_table(df,columns=None):
    if columns:df=df[columns]
    def fmt(v):
        if isinstance(v,(float,np.floating)):return f'{v:.6f}' if np.isfinite(v) else '—'
        return str(v).replace('|','/').replace('\n',' ')
    return '| '+' | '.join(df.columns)+' |\n| '+' | '.join(['---']*len(df.columns))+' |\n'+'\n'.join('| '+' | '.join(fmt(v) for v in row)+' |' for row in df.itertuples(index=False,name=None))


def report(d=None):
    d=d or current();selection=read_json(d/'seleccion_final.json');timings=read_json(d/'tiempos.json')
    table=pd.read_csv(d/'comparaciones/comparacion_iteraciones.csv',sep=';')
    paired=pd.read_csv(d/'comparaciones/diferencias_pareadas.csv',sep=';')
    confirmed=read_json(d/'resultados_confirmacion.json');frozen=read_json(d/'configuraciones_congeladas.json')
    structure=read_json(d/'interpretabilidad/arbol_estructura_y_rutas.json')
    importance=pd.read_csv(d/'interpretabilidad/importancia_variables.csv',sep=';')
    criteria={family:{'outer':confirmed['principal'][family]['acceptance_outer'],
        'confirmation':confirmed['principal'][family]['acceptance_validation'],
        'final_inner_feasible':confirmed['principal'][family]['settings']['feasible_inner'],
        'approved_internal':selection['models'][family]['internal_criteria_met'],
        'aspirational_targets':selection['models'][family]['targets']} for family in MODELOS}
    write_json(d/'criterios_cumplimiento.json',criteria)
    write_json(d/'decision_despliegue.json',{'experiment_id':d.name,'models':{f:{k:v for k,v in r.items() if k in
        ['role','verdict','internal_criteria_met','refitted_export','scope']} for f,r in selection['models'].items()},
        'kmeans':'Aprobado con restricciones descriptivas','institutional_use':False,
        'external_confirmation':'Confirmación externa independiente pendiente.','no_automatic_replacement':True})
    schema=read_json(PREP/'manifest.json')['schema']
    specification={'experiment_id':d.name,'status':'specification only; no dashboard implemented',
        'models':selection['models'],'kmeans':{'scope':'descriptive only','source':(LEGACY/'kmeans').relative_to(ROOT).as_posix(),
            'receipt_sha256':sha(LEGACY/'kmeans/recibo.json'),'verdict':'Aprobado con restricciones'},
        'features':{'ordered_predictors':predictors('principal'),'original_dtypes':schema['original_dtypes'],
            'categories':read_json(FASE/'artefactos'/LEGACY_ID/'protocolo.json')['predictors'],
            'validation':'require exact 14 predictor names and order, finite numeric inputs, bool Paid_Subscription; categorical strings; unknown categories encoded as zeros and flagged',
            'numeric_reference_bounds':{'Pre_Semester_GPA':[0,4],'Post_Semester_GPA':[0,4],
                'Perceived_AI_Dependency':[1,10],'Anxiety_Level_During_Exams':[1,10],'Skill_Retention_Score':[0,100]},
            'bounds_policy':'validated domains and training-observed ranges are separate; no clipping; reject impossible inputs, flag extrapolation',
            'validation_function':'scripts.iteracion_2.inferencia.predecir',
            'hard_domains':{'Pre_Semester_GPA':[0,4],'Post_Semester_GPA':[0,4],
                'Skill_Retention_Score':[0,100],'Perceived_AI_Dependency':[1,10],
                'Anxiety_Level_During_Exams':[1,10],'Weekly_GenAI_Hours':[0,168],
                'Traditional_Study_Hours':[0,168],'Tool_Diversity_minimum':1},
            'domain_provenance':'GPA/score limits follow project dictionary; dependence/anxiety are observed 1–10, not accredited instruments; 168 hours/week is a plausibility guard, not a learned limit'},
        'class_order':CLASES,'probabilities':'raw model label estimates; not calibrated clinical or future risk',
        'output_fields':['predicted_label','prob_Low','prob_Medium','prob_High','threshold_high','experiment_id','model_role','warnings'],
        'rules':'keep tree and logistic outputs separate; predict applies the serialized threshold; no voting',
        'metrics':{'evaluated_train_rows':35000,'confirmation_rows':7500,'refitted_rows_if_approved':42500,
            'metrics_for_refitted_models':None,'verified_metrics_file':(d/'comparaciones/metricas_globales.csv').relative_to(ROOT).as_posix()},
        'versions':versions(),'dependencies':['requirements.txt','requirements-lock.txt'],
        'limitations':['retrospective complete records','unknown label generation and unconfirmed synthetic origin',
            'whole CSV explored; fixed validation and outer folds reused','external independent confirmation pending'],
        'prohibited_uses':['clinical diagnosis','automatic academic sanctions','individual interventions solely from model'],
        'institutional_use':False}
    # Categorías reales de las entradas; nunca confundir una lista de predictores con el dominio.
    specification['features']['categories']={c:sorted(dataset()[0][c].unique().tolist(),key=str) for c in prep.CATEGORICAS}
    specification['features']['training_observed_ranges']={c:{'min':float(dataset()[0][c].min()),
        'max':float(dataset()[0][c].max())} for c in prep.NUMERICAS}
    write_json(d/'especificacion_fase6.json',specification)
    cols=['iteration','family','macro_f1','precision_high','recall_high','f2_high','accuracy','fn_high','fp_high']
    sections=[]
    sections.append('### Fase 4: validación histórica (7.500 muestras; selección histórica diferente)\n\n'+
        md_table(table[(table.iteration==0)&(table.scenario=='principal')],cols))
    for protocol in ['exterior_OOF','confirmacion_interna']:
        sections.append(f'### {protocol}: 14 predictores\n\n'+md_table(table[(table.scenario=='principal')&(table.protocol==protocol)],cols))
    configs=[]
    for family,r in selection['models'].items():
        top=importance[(importance.family==family)&(importance.method=='permutation_macro_f1')].sort_values('mean',ascending=False).head(5)
        cv=confirmed['principal'][family];reference=confirmed['principal']['referencia']['metrics']
        reasons=f'Puertas OOF: `{canonical(cv["acceptance_outer"])}`; confirmación: `{canonical(cv["acceptance_validation"])}`. '
        reasons+=f'Macro F1 mínimo de confirmación {reference["macro_f1"]-DELTA:.12f}; observado {cv["metrics"]["macro_f1"]:.12f}. '
        reasons+=f'Precision High mínima 0,600000; observada {cv["metrics"]["high"]["precision"]:.12f}. '
        configs.append(f'### {family}\n\nParámetros: `{canonical(r["settings"]["params"])}`. Umbral: `{r["settings"]["threshold"]}` (None=argmax). '
            f'Factibilidad interior final: **{r["settings"]["feasible_inner"]}**. Dictamen: **{r["verdict"]}**.\n\n'
            +reasons+'\n\n'+
            f'Variables con mayor importancia por permutación: {", ".join(top.feature)}. Importancias predictivas, no causales. '
            'La logística conserva todas las categorías one-hot: un coeficiente aislado no es una comparación inequívoca con una categoría de referencia.\n')
    errorsummary=md_table(paired[paired.scenario=='principal'],['protocol','family','fn_reduced','fp_additional',
        'additional_detections_per_extra_fp','delta_macro_f1','delta_recall_high','delta_f2_high'])
    agreement=pd.read_csv(d/'comparaciones/coincidencias_resumen.csv',sep=';')
    weights=pd.read_csv(d/'comparaciones/evaluacion_class_weight.csv',sep=';')
    weight_summary=weights[(weights.scenario=='principal')&(weights.family=='logistica')].copy()
    weight_summary['C']=weight_summary.params.map(lambda x:json.loads(x)['C'])
    weight_summary=weight_summary[weight_summary.C==1]
    sensitivetable=table[(table.iteration==2)&(table.protocol=='confirmacion_interna')]
    sensitivity_text=md_table(sensitivetable,['scenario','family','macro_f1','precision_high','recall_high','f2_high'])
    reliability=md_table(sensitivetable[sensitivetable.scenario=='principal'],['family','brier_high','brier_multiclass_sum','log_loss','ece_macro'])
    incidents=read_json(d/'incidencias_ejecucion.json') if (d/'incidencias_ejecucion.json').exists() else []
    closure=read_json(d/'cierre.json') if (d/'cierre.json').exists() else None
    closure_text=('**Fase 5, segunda iteración completa, ejecutada y verificada.** El nuevo notebook pasó desde raíz, carpeta de fase y copia limpia; '
        'las pruebas y recarga independiente constan en sus evidencias. No quedaron configuraciones pendientes del presupuesto congelado. '
        'El cierre académico no equivale a aprobar clasificadores ni a completar Fase 6.' if closure else
        'Cierre formal pendiente de registrar la prueba final de copia limpia y sus evidencias; los resultados experimentales ya están calculados.')
    timing_table=md_table(pd.DataFrame([
        {'indicador':'Evaluaciones de configuración (familia × escenario × selección)','valor':timings['inner_configurations']},
        {'indicador':'Combinaciones distintas del árbol, agregadas entre procesos','valor':timings['unique_parameter_configurations_by_family']['arbol']},
        {'indicador':'Combinaciones distintas de logística, agregadas entre procesos','valor':timings['unique_parameter_configurations_by_family']['logistica']},
        {'indicador':'Ajustes nuevos / ajustes reutilizados','valor':f"{timings['new_classifier_fits']} / {timings['reused_classifier_fits']}"},
        {'indicador':'Tiempo acumulado de ajuste nuevo (segundos)','valor':f"{timings['classifier_fit_seconds_new']:.3f}"},
        {'indicador':'Duración de búsqueda y selección final (segundos)','valor':f"{timings.get('search_wall',{}).get('wall_seconds',0):.3f}"},
        {'indicador':'Políticas umbral/argmax evaluadas','valor':timings['threshold_and_argmax_policies_evaluated']},
        {'indicador':'Advertencias de convergencia / ajustes nuevos RF / K-means','valor':f"{timings['warning_count']} / 0 / 0"}]))
    content=f'''# EduAnalytics · Fase 5: segunda optimización y cierre

Experimento `{d.name}`. Referencia histórica intacta: `{LEGACY_ID}`. Python 3.10.6 / scikit-learn 1.7.2.

## Estado inicial, auditoría y decisiones

Se verificaron las 1.698 huellas de la primera iteración antes de preservar su documentación y código. Sus datos, particiones, modelos y dictamen no se sobrescriben. Las reparaciones anteriores se conservan; no se repiten búsquedas de Fase 4/primera iteración ni K-means. Los verificadores antiguos siguen documentados como dependientes del README histórico; la verificación actual comprueba entradas, instantáneas y experimentos con su contexto correcto, sin modificar huellas antiguas.

Esta iteración cambia el criterio **después de conocer resultados anteriores**: pérdida absoluta máxima de Macro F1 **0,005**, Precision High **≥0,60** y Recall High **estrictamente superior** a la misma referencia reajustada. Es una decisión exploratoria nueva, no una corrección del dictamen anterior. La Fase 1 verificable no fijaba las metas numéricas 0,78 / 85 % / silhouette >0,60; se mantienen como metas aspiracionales declaradas durante Fase 5, con procedencia separada. El KPI descriptivo sigue en **24,974 %** y no mide calidad predictiva ni reducción real de burnout.

## Diseño y presupuesto ejecutado

35.000 registros de entrenamiento; cinco pliegues exteriores históricos y tres interiores estratificados semilla 42. Dos escenarios: 14 predictores y sensibilidad sin GPA final/retención. 80 configuraciones amplias +40 locales por familia/proceso, 10 ponderaciones efectivas, 61 umbrales y argmax. Refinamiento dirigido solo por resultados interiores. Reutilización por equivalencia de ajuste, no por conveniencia de resultados. Referencia común: logística C100 sin pesos/argmax, mismas muestras y escenario. Ningún clasificador nuevo usa prueba histórica. RF y K-means: **cero ajustes nuevos**.

Selección: Recall High, F2 High, Macro F1, Precision High y simplicidad entre configuraciones factibles. Sin factibles, mejor argmax por Macro F1 como diagnóstico no aprobado. Aprobación exige factibilidad interior final y las tres restricciones en OOF agregado y confirmación histórica. Configuraciones congeladas antes de cargar validación. No se retoca después de confirmación. Se acordó completar el protocolo aunque excediera dos horas; tiempos de ajuste acumulados y duración de búsqueda se distinguen.

{timing_table}

La duración de búsqueda se midió desde el inicio real de sus procesos hasta la escritura de sus últimos resultados; incluye selección, scoring y E/S, excluye verificaciones/notebooks posteriores. No es la suma de los tiempos de ajuste. El registro operativo conserva también duraciones por etapa e intentos fallidos reparados, sin confundirlos con ajustes nuevos. Detalle en `tiempos.json` y `operacional/`.

## Resultados comparables

{chr(10).join(sections)}

La tabla OOF describe procedimientos seleccionados dentro de cada pliegue; la configuración congelada de confirmación se obtuvo con selección interior sobre todo entrenamiento. No son el mismo ajuste. La media/desviación entre cinco pliegues no es un intervalo de confianza ni prueba automática de superioridad. Las tablas pareadas por pliegue están exportadas.

## Configuraciones, interpretabilidad y dictamen

{chr(10).join(configs)}

Árbol evaluado: profundidad **{structure['depth']}**, **{structure['nodes']} nodos**, **{structure['leaves']} hojas**, raíz `{structure['root_feature']}`. Las reglas CART, distribución por hoja (incluyendo pesos), tres rutas distintas y la regla High adicional se exportan. La vista gráfica trunca niveles por legibilidad. Las reglas operan sobre características transformadas; no son reglas clínicas ni evidencia de la fórmula original de la etiqueta.

**{selection['message']}** Cada familia se evalúa individualmente. La logística no reemplaza automáticamente al árbol. Aprobación académica restringida no acredita metas aspiracionales ni aptitud institucional. Ver `criterios_cumplimiento.json` y `decision_despliegue.json`.

La configuración logística de la primera iteración cumpliría numéricamente los límites relajados al reevaluar sus métricas conocidas. Eso es una comparación retrospectiva, no una aprobación retroactiva. El procedimiento congelado de esta iteración eligió otra configuración mediante interiores. No se estableció una regla para volver a la anterior si fallaba confirmación; hacerlo ahora usaría esa validación para seleccionar y requeriría un experimento adicional, fuera de esta última iteración planificada.

## Ponderaciones y umbrales

Comparación controlada logística C=1, argmax, predicciones interiores de selección final:

{md_table(weight_summary,['weight','macro_f1','precision_high','recall_high','f2_high','fn_high','fp_high','recall_low','recall_medium'])}

Las series controladas del árbol conservan idéntica estructura al variar pesos; se exportan todas las configuraciones. Mayor peso High no garantiza factibilidad y puede degradar Low/Medium. Las curvas de 61 umbrales muestran zonas factibles. Los umbrales reutilizan probabilidades, sin entrenamiento adicional. F2 favorece Recall pero no reemplaza las tres restricciones. Ningún umbral se escoge con resultados exteriores o confirmación.

## Frontera de Pareto y sensibilidad

La frontera interior considera Recall, Precision y Macro F1; F2 es complementaria. No selecciona retrospectivamente con exteriores. Las seis tolerancias y cuatro mínimos de Precision permiten describir costes de restricciones, pero **solo 0,005 y 0,60** gobiernan la aprobación. Se exportan las políticas dominadas/no dominadas y las matrices de sensibilidad.

Sensibilidad de variables, confirmación interna:

{sensitivity_text}

El escenario de 12 predictores no cambia el escenario principal ni acredita detección anticipada. No se eliminan variables por importancia baja o negativa. Las correlaciones y cambios de importancias describen redundancias posibles, no causas.

## Falsos negativos, falsos positivos y coincidencias

{errorsummary}

El cociente de detecciones adicionales por falso positivo solo se calcula con incremento positivo; no es utilidad económica. Los CSV conservan High→Low, High→Medium, Low→High y Medium→High, probabilidades, identificadores, medias, medianas y dispersión. La superposición de clases, información insuficiente y ruido de etiquetas siguen siendo hipótesis, no causas demostradas.

{md_table(agreement)}

Se conserva cada salida por separado, sin ensemble. La coincidencia histórica de validación (915 High detectados por ambos, 74 solo árbol, 84 solo logística y 800 omitidos por ambos) permanece identificada como primera iteración, no como resultado nuevo.

## Fiabilidad de probabilidades

Se calcularon Brier High, Brier multiclase (suma), Log Loss, ECE por clase y macro con diez intervalos fijos, además de diagramas de fiabilidad. No se recalibró. La ponderación y el umbral alteran la decisión; las probabilidades crudas son estimaciones respecto de etiquetas, no riesgo clínico ni futuro validado. Los errores de calibración deben mostrarse junto a las probabilidades en una eventual demostración.

{reliability}

## K-means reutilizado

Tres clusters sobre seis variables del CSV completo, 50.000 registros. Silhouette **0,163155**, ARI **0,977–0,981**. El perfil de mayor IA tiene **9.765 registros (19,53 %)** y **5.849 High (46,84 % de todos los High; 59,90 % dentro del perfil)**. Dictamen conservado: **Aprobado con restricciones descriptivas**. Separación limitada; estabilidad no prueba categorías naturales. Sin nueva optimización ni uso como predictor supervisado.

## Cumplimiento de negocio y Fase 6

Los resultados cuantifican discriminación parcial de tres etiquetas, detecciones adicionales, errores y compromisos, no una reducción real de burnout. Variables y rutas apoyan explicación académica. Las metas aspiracionales se evalúan separadamente de factibilidad interna. Solo los clasificadores aprobados pueden formar parte del prototipo predictivo académico, conservando los papeles principal/secundario. Los no aprobados permanecen experimentales; K-means aporta perfiles descriptivos.

Los modelos aprobados se reajustan sobre 42.500 registros con configuración/umbral congelados. Se conservan los modelos exactos de 35.000 evaluados y no se atribuyen sus métricas al pipeline reajustado. `especificacion_fase6.json` contiene entradas, tipos, orden, validaciones, salidas, umbrales, rutas, versiones y restricciones. No se implementó dashboard.

**Confirmación externa independiente pendiente.** El CSV completo fue explorado; validación fija, prueba y exteriores anteriores son conocidos. Esta es la última iteración planificada, interna y exploratoria, no una cohorte nueva. Fórmula de generación de etiquetas y origen sintético sin confirmar. No se demuestra causalidad, diagnóstico, detección anticipada ni representatividad institucional. UNIFRANZ es la institución del equipo. No se autorizan decisiones clínicas, sanciones automatizadas ni intervenciones individuales basadas exclusivamente en los modelos.

## Reproducción y estado de cierre

{closure_text}

Consultar README, manifiesto, verificación y notebook ejecutado de iteración 2. El cierre formal requiere que las pruebas y ejecución del notebook estén registradas, no solo crear archivos. El manifiesto separa resultados reproducibles de fechas/tiempos operativos. Los experimentos anteriores se verifican mediante sus archivos originales o instantáneas, sin modificar sus huellas.

Incidencias efectivamente detectadas y reparadas (sin repetir búsquedas ni cambiar configuraciones): `{canonical(incidents)}`.

Referencias: [validación anidada](https://scikit-learn.org/1.7/auto_examples/model_selection/plot_nested_cross_validation_iris.html), [F-beta](https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.fbeta_score.html), [métricas](https://scikit-learn.org/1.7/modules/model_evaluation.html), [calibración](https://scikit-learn.org/1.7/modules/calibration.html).
'''
    content='\n'.join(line.rstrip() for line in content.splitlines()).rstrip()+'\n'
    (FASE/'informes/segunda_optimizacion.md').write_text(content,encoding='utf-8',newline='\n')
    (FASE/'INFORME_FINAL_FASE_5.md').write_text(content,encoding='utf-8',newline='\n')
    (FASE/'informes/nuevos_criterios.md').write_text('# Nuevos criterios exploratorios\n\n'+canonical(read_json(d/'criterios_aceptacion.json'))+
        '\n\nIntroducidos tras observar la primera iteración; no cambian su dictamen. Metas aspiracionales separadas de aprobación interna.\n',encoding='utf-8',newline='\n')
    (FASE/'informes/comparacion_iteraciones.md').write_text('# Comparación por protocolo\n\n'+'\n\n'.join(sections)+'\n',encoding='utf-8',newline='\n')
    (FASE/'informes/decision_despliegue_iteracion_2.md').write_text('# Dictamen individual\n\n'+selection['message']+'\n\n'+
        '\n'.join(f'- {f}: {v["verdict"]}.' for f,v in selection['models'].items())+
        '\n- K-means: aprobado con restricciones descriptivas.\n\nConfirmación externa independiente pendiente. Sin dashboard ni aptitud institucional.\n',encoding='utf-8',newline='\n')
    return content
