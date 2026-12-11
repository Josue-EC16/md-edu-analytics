"""Análisis trazable de errores, variables, clustering e informes."""
from pathlib import Path
import json
import time
from contextlib import contextmanager
import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (silhouette_score, silhouette_samples, davies_bouldin_score,
                             calinski_harabasz_score, adjusted_rand_score)
from sklearn.inspection import permutation_importance
from sklearn.metrics import make_scorer, f1_score
from threadpoolctl import threadpool_limits
from .base import *
from .metricas import evaluate
from .umbrales import decide
from . import optimizacion as opt

KMEANS_VARS=['Weekly_GenAI_Hours','Traditional_Study_Hours','Perceived_AI_Dependency',
             'Anxiety_Level_During_Exams','Skill_Retention_Score','Post_Semester_GPA']


def _readpred(path):
    f=pd.read_csv(path,sep=';',float_precision='round_trip')
    assert f._row_id.is_unique and f.Student_ID.is_unique
    p=f[['prob_'+c for c in CLASES]].to_numpy()
    evaluate(f.actual,f.predicted,p)
    return f,p


def historical(d):
    records={}
    for scenario in ['principal','reducido']:
        for name in (['dummy'] if scenario=='principal' else [])+['arbol','logistica','random_forest']:
            f,p=_readpred(HIST/scenario/name/'predicciones_validacion.csv')
            met=evaluate(f.actual,f.predicted,p)
            saved=read_json(HIST/scenario/name/'resultado.json')['validation']
            assert abs(met['macro_f1']-saved['macro_f1'])<TOL
            assert met['confusion']==saved['confusion']
            records[f'{scenario}_{name}']={'protocol':'Fase4_validacion_historica','metrics':met}
    f,p=_readpred(HIST/'final/predicciones_prueba.csv')
    met=evaluate(f.actual,f.predicted,p)
    assert met['confusion']==read_json(HIST/'final/resultado.json')['test']['confusion']
    records['prueba_logistica']={'protocol':'Fase4_prueba_historica_solo_diagnostico','metrics':met}
    write_json(d/'historico/metricas.json',records)
    return records


def errors(frame, dataset, source):
    f=frame.reset_index(drop=True).copy()
    assert np.array_equal(source.iloc[f._row_id].Student_ID,f.Student_ID)
    x=source.iloc[f._row_id].reset_index(drop=True)
    f['group']='Otros'
    for group,mask in [
        ('TP_High',f.actual.eq('High')&f.predicted.eq('High')),
        ('FN_High_Medium',f.actual.eq('High')&f.predicted.eq('Medium')),
        ('FN_High_Low',f.actual.eq('High')&f.predicted.eq('Low')),
        ('FP_Low_High',f.actual.eq('Low')&f.predicted.eq('High')),
        ('FP_Medium_High',f.actual.eq('Medium')&f.predicted.eq('High'))]:f.loc[mask,'group']=group
    summaries=[];categorical=[]
    for group,indices in f.groupby('group').groups.items():
        g=x.iloc[indices]
        for variable in prep.NUMERICAS+['prob_High']:
            values=f.loc[indices,variable] if variable=='prob_High' else g[variable]
            summaries.append({'dataset':dataset,'group':group,'variable':variable,'n':len(g),
                'mean':values.mean(),'median':values.median(),'std':values.std(ddof=0),
                'q1':values.quantile(.25),'q3':values.quantile(.75),'min':values.min(),'max':values.max()})
        for variable in prep.CATEGORICAS+prep.BOOLEANAS:
            for category,count in g[variable].value_counts(dropna=False).items():
                categorical.append({'dataset':dataset,'group':group,'variable':variable,
                    'category':str(category),'n':int(count),'percent':100*count/len(g)})
    return pd.DataFrame(summaries),pd.DataFrame(categorical),f


def calibration(frame,dataset):
    rows=[]
    for c in CLASES:
        p=frame['prob_'+c].to_numpy();true=frame.actual.eq(c).to_numpy()
        bins=np.minimum((p*10).astype(int),9)
        for k in range(10):
            mask=bins==k;n=int(mask.sum())
            if n:rows.append({'dataset':dataset,'class':c,'bin':k,'n':n,
                              'mean_probability':float(p[mask].mean()),'observed_frequency':float(true[mask].mean())})
    return rows


def analyze(d=None):
    d=d or opt.current();hist=historical(d)
    if not (d/'confirmacion/recibo.json').exists():return hist
    check_receipt(d/'confirmacion');confirmed=read_json(d/'confirmacion/resultados.json')
    source=pd.read_csv(ROOT/'dataset/ai_student_impact_dataset (1).csv',sep=';',float_precision='round_trip')
    datasets={};metrics=[];perclass=[];comparisons=[]
    for key,r in hist.items():
        m=r['metrics']
        family=key.removeprefix('principal_').removeprefix('reducido_').removeprefix('prueba_')
        comparisons.append({'dataset':key,'protocol':r['protocol'],
            'scenario':'sensibilidad' if key.startswith('reducido_') else 'principal',
            'family':family,**_flat(m)})
    datasets['historico_prueba_logistica']=_readpred(HIST/'final/predicciones_prueba.csv')[0]
    for family in ['logistica','arbol']:
        datasets[f'historico_validacion_{family}']=_readpred(HIST/'principal'/family/'predicciones_validacion.csv')[0]
    for scenario in ESCENARIOS:
        outer=read_json(d/scenario/'metricas_exteriores.json')
        for family in ['referencia']+MODELOS:
            for protocol,result,path in [
                ('exterior_OOF',outer[family],d/scenario/f'{family}_predicciones_exteriores.csv'),
                ('confirmacion_interna',confirmed[scenario][family],d/'confirmacion'/f'{scenario}_{family}_predicciones.csv')]:
                key=f'{protocol}_{scenario}_{family}';m=result['metrics']
                comparisons.append({'dataset':key,'protocol':protocol,'scenario':scenario,'family':family,**_flat(m),
                    'fit_seconds':result['fit_seconds'], 'inference_seconds':result.get('inference_seconds'),
                    'train_macro_f1':result.get('train',{}).get('macro_f1')})
                datasets[key]=_readpred(path)[0]
    sums=[];cats=[];errorframes=[];cal=[]
    for key,f in datasets.items():
        p=f[['prob_'+c for c in CLASES]].to_numpy();m=evaluate(f.actual,f.predicted,p)
        metrics.append({'dataset':key,**_flat(m)})
        perclass.extend({'dataset':key,'class':c,**m['by_class'][c]} for c in CLASES)
        s,c,e=errors(f,key,source);sums.append(s);cats.append(c)
        if 'principal' in key or key.startswith('historico'):errorframes.append(e.assign(dataset=key))
        cal.extend(calibration(f,key))
    folder=d/'comparaciones';folder.mkdir(exist_ok=True)
    numeric=pd.concat(sums,ignore_index=True);categorical=pd.concat(cats,ignore_index=True)
    write_csv(folder/'metricas_globales.csv',pd.DataFrame(metrics))
    write_csv(folder/'metricas_por_clase.csv',pd.DataFrame(perclass))
    write_csv(folder/'comparacion_modelos.csv',pd.DataFrame(comparisons))
    write_csv(folder/'analisis_falsos_negativos.csv',numeric[numeric.group.str.startswith('FN')])
    write_csv(folder/'analisis_falsos_positivos.csv',numeric[numeric.group.str.startswith('FP')])
    write_csv(folder/'perfiles_errores_numericos.csv',numeric)
    write_csv(folder/'perfiles_errores_categoricos.csv',categorical)
    write_csv(folder/'registros_errores.csv',pd.concat(errorframes,ignore_index=True))
    write_csv(folder/'calibracion.csv',pd.DataFrame(cal))
    # Concordancia entre modelos, no combinación de sus predicciones.
    agreement=[];counts=[]
    for protocol in ['exterior_OOF','confirmacion_interna']:
        a=datasets[f'{protocol}_principal_arbol'];l=datasets[f'{protocol}_principal_logistica']
        assert np.array_equal(a._row_id,l._row_id) and np.array_equal(a.actual,l.actual)
        ac=a.predicted.eq(a.actual);lc=l.predicted.eq(l.actual);high=a.actual.eq('High')
        labels=np.select([ac&lc,ac&~lc,~ac&lc],['ambos_correctos','solo_arbol_correcto','solo_logistica_correcta'],default='ambos_incorrectos')
        hlabel=np.where(~high,'No_High',np.select([a.predicted.eq('High')&l.predicted.eq('High'),a.predicted.eq('High'),l.predicted.eq('High')],
                        ['High_ambos','High_solo_arbol','High_solo_logistica'],default='High_omitido_ambos'))
        g=a[prep.TRAZABILIDAD+['actual']].copy();g['pred_arbol']=a.predicted;g['pred_logistica']=l.predicted
        g['agreement']=labels;g['high_agreement']=hlabel;g['protocol']=protocol
        agreement.append(g)
        for col in ['agreement','high_agreement']:
            counts.extend({'protocol':protocol,'type':col,'category':cat,'n':int(n)} for cat,n in g[col].value_counts().items())
    write_csv(folder/'coincidencias_modelos.csv',pd.concat(agreement,ignore_index=True))
    write_csv(folder/'coincidencias_resumen.csv',pd.DataFrame(counts))
    searchframes=[];hyper=[];foldmetrics=[]
    for s in ESCENARIOS:
        for stage in [f'exterior_{k}' for k in range(5)]+['seleccion_final']:
            frame=pd.read_csv(d/s/stage/'evaluacion_umbrales.csv',sep=';',float_precision='round_trip')
            searchframes.append(frame)
            hyper.append(frame.drop_duplicates(['family','config_index'])[['family','scenario','stage','config_index','params','fit_seconds']])
        for family,r in read_json(d/s/'metricas_exteriores.json').items():
            for k,result in enumerate(r['folds']):
                foldmetrics.append({'scenario':s,'family':family,'outer_fold':k,**_flat(result['metrics']),
                    'train_macro_f1':result['train']['macro_f1'],'fit_seconds':result['fit_seconds'],
                    'params':canonical(result['settings']['params']),'threshold':result['settings']['threshold']})
    thresholds=pd.concat(searchframes,ignore_index=True)
    write_csv(folder/'evaluacion_umbrales.csv',thresholds)
    write_csv(folder/'hiperparametros_evaluados.csv',pd.concat(hyper,ignore_index=True))
    weights=thresholds.copy()
    def weight_label(params):
        w=json.loads(params).get('class_weight')
        return 'sin_ponderacion' if w is None else ('balanced' if w=='balanced' else f'High_x{w["High"]}')
    weights['class_weight']=weights.params.map(weight_label)
    write_csv(folder/'evaluacion_class_weight.csv',weights)
    weight_summary=[]
    for (s,family,w),group in weights[weights.stage=='seleccion_final'].groupby(['scenario','family','class_weight']):
        eligible=group[group.feasible]
        if len(eligible):
            best=eligible.sort_values(['recall_high','macro_f1','precision_high'],ascending=False).iloc[0]
        else:
            best=group[group.threshold=='argmax'].sort_values('macro_f1',ascending=False).iloc[0]
        probabilities=np.load(d/s/'seleccion_final/interiores'/family/f'{int(best.config_index):02d}'/'probabilidades.npz')['p']
        _,labels,_=load('train',s)
        threshold=None if best.threshold=='argmax' else float(best.threshold)
        full=evaluate(labels,decide(probabilities,threshold),probabilities)
        weight_summary.append({'scenario':s,'family':family,'class_weight':w,
            'feasible':bool(len(eligible)),'config_index':int(best.config_index),'threshold':best.threshold,
            'params':best.params,**_flat(full),
            **{f'{metric}_{c}':full['by_class'][c][metric] for c in CLASES for metric in ['precision','recall','f1']}})
    write_csv(folder/'resumen_class_weight.csv',pd.DataFrame(weight_summary))
    write_csv(folder/'resultados_validacion_cruzada.csv',pd.DataFrame(foldmetrics))
    calib=pd.DataFrame(cal)
    ece=[]
    for (dataset,c),group in calib.groupby(['dataset','class']):
        ece.append({'dataset':dataset,'class':c,'ece_10_bins':float(np.average(
            np.abs(group.mean_probability-group.observed_frequency),weights=group.n)),
            'interpretation':'diagnostic; bin-dependent; no clinical calibration claim'})
    write_csv(folder/'calibracion_resumen.csv',pd.DataFrame(ece))
    _paired(d,datasets)
    interpretation(d)
    receipt(folder)
    return pd.DataFrame(comparisons)


def _flat(m):
    return {k:m[k] for k in ['accuracy','balanced_accuracy','macro_f1','weighted_f1','macro_precision',
         'macro_recall','mcc','average_precision_high','brier_high','brier_multiclass_sum','log_loss'] if k in m} | {
            'precision_high':m['high']['precision'],'recall_high':m['high']['recall'],'f1_high':m['high']['f1'],
            'tp_high':m['high']['tp'],'fp_high':m['high']['fp'],'fn_high':m['high']['fn'],'tn_high':m['high']['tn'],
            'fnr_high':m['high']['fnr'],'fpr_high':m['high']['fpr']}


def _paired(d,datasets):
    rows=[]
    for protocol in ['exterior_OOF','confirmacion_interna']:
        ref=datasets[f'{protocol}_principal_referencia']
        rmet=evaluate(ref.actual,ref.predicted)
        for family in MODELOS:
            f=datasets[f'{protocol}_principal_{family}'];m=evaluate(f.actual,f.predicted)
            rows.append({'protocol':protocol,'family':family,'n':len(f),
                'delta_macro_f1':m['macro_f1']-rmet['macro_f1'],
                'delta_recall_high':m['high']['recall']-rmet['high']['recall'],
                'delta_precision_high':m['high']['precision']-rmet['high']['precision'],
                'fn_reduced':rmet['high']['fn']-m['high']['fn'],
                'wins_over_reference':int((f.predicted.eq(f.actual)&~ref.predicted.eq(ref.actual)).sum()),
                'losses_to_reference':int((~f.predicted.eq(f.actual)&ref.predicted.eq(ref.actual)).sum())})
    write_csv(d/'comparaciones/diferencias_pareadas.csv',pd.DataFrame(rows))


def interpretation(d):
    folder=d/'interpretabilidad'
    if (folder/'recibo.json').exists():check_receipt(folder);return
    folder.mkdir(exist_ok=True)
    X,y,t=load('validation');imp=[];coefs=[];rules_meta={}
    # Muestras de confirmación no usadas para ajustar estos modelos; no alimentan más selección.
    for family in MODELOS:
        model=joblib.load(d/'confirmacion'/f'principal_{family}.joblib')
        pipe=model.pipeline;clf=pipe.named_steps['clasificador']
        names=pipe.named_steps['preprocesamiento'].get_feature_names_out()
        scorer=make_scorer(f1_score,average='macro',labels=CLASES,zero_division=0,pos_label='High')
        with warnings_for_macro(),threadpool_limits(limits=1):
            result=permutation_importance(model,X,y,scoring=scorer,n_repeats=5,random_state=42,n_jobs=1)
        for i,c in enumerate(X.columns):
            imp.append({'family':family,'method':'permutation_macro_f1','feature':c,
                        'mean':result.importances_mean[i],'std':result.importances_std[i],
                        **{f'repetition_{j}':result.importances[i,j] for j in range(5)}})
        if family=='arbol':
            from sklearn.tree import export_text
            (folder/'reglas_arbol.txt').write_text(export_text(clf,feature_names=list(names),max_depth=clf.get_depth()+1,decimals=5),encoding='utf-8',newline='\n')
            for c,v in zip(names,clf.feature_importances_):imp.append({'family':family,'method':'impurity','feature':c,'mean':v,'std':0.})
            paths=[];trans=pipe.named_steps['preprocesamiento'].transform(X)
            for row in [0,1,2]:
                path=clf.decision_path(trans[row:row+1]).indices.tolist();leaf=int(clf.apply(trans[row:row+1])[0])
                steps=[]
                for node in path:
                    if clf.tree_.feature[node]>=0:
                        idx=clf.tree_.feature[node];value=float(trans[row,idx]);cut=float(clf.tree_.threshold[node])
                        steps.append({'node':node,'feature':str(names[idx]),'value':value,'cut':cut,'direction':'left' if value<=cut else 'right'})
                paths.append({'_row_id':int(t.iloc[row]._row_id),'Student_ID':int(t.iloc[row].Student_ID),
                    'actual':str(y.iloc[row]),'leaf':leaf,'steps':steps,'raw_leaf_argmax':str(clf.predict(trans[row:row+1])[0]),
                    'final_prediction':str(model.predict(X.iloc[row:row+1])[0]),'threshold':model.threshold})
            rules_meta={'depth':clf.get_depth(),'nodes':clf.tree_.node_count,'leaves':clf.get_n_leaves(),
                        'feature_names':list(names),'estimator_classes':clf.classes_.tolist(),'paths':paths,
                        'threshold_rule':model.threshold}
        else:
            for c,values in zip(clf.classes_,clf.coef_):
                for feature,v in zip(names,values):coefs.append({'class':c,'feature':feature,'coefficient':v})
    write_csv(folder/'importancia_variables.csv',pd.DataFrame(imp))
    write_csv(folder/'coeficientes_logistica.csv',pd.DataFrame(coefs))
    write_json(folder/'arbol_estructura_y_rutas.json',rules_meta);receipt(folder)


@contextmanager
def warnings_for_macro():
    import warnings
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message="Note that pos_label .* is ignored when average",category=UserWarning)
        yield


def kmeans(d=None):
    d=d or opt.current();out=d/'kmeans'
    if (out/'recibo.json').exists():check_receipt(out);return read_json(out/'evaluacion.json')
    out.mkdir(exist_ok=True);start=time.perf_counter()
    source=ROOT/'edu_analitycs_clusterizacion_kmeans.ipynb'
    notebook=json.loads(source.read_text(encoding='utf-8'))
    sources='\n'.join(''.join(c.get('source',[])) for c in notebook['cells'])
    assert all(c in sources for c in KMEANS_VARS) and 'N_INIT' in sources
    df=pd.read_csv(ROOT/'dataset/ai_student_impact_dataset (1).csv',sep=';',float_precision='round_trip')
    assert len(df)==50000 and 'Burnout_Risk_Level' not in KMEANS_VARS
    scaler=StandardScaler();X=scaler.fit_transform(df[KMEANS_VARS])
    sample=np.random.RandomState(0).choice(len(X),10000,replace=False)
    rows=[];models={}
    from sklearn import config_context
    for k in [2,3,4,5,6]:
        with threadpool_limits(limits=1),config_context(working_memory=128):
            model=KMeans(n_clusters=k,n_init=20,random_state=42).fit(X)
            sil=silhouette_score(X[sample],model.labels_[sample])
        models[k]=model;rows.append({'k':k,'silhouette_sample':sil,'inertia':model.inertia_,
            'davies_bouldin':davies_bouldin_score(X,model.labels_),
            'calinski_harabasz':calinski_harabasz_score(X,model.labels_),'iterations':model.n_iter_})
    model=models[3];labels=model.labels_
    stable=[]
    for seed in [1,7,99]:
        with threadpool_limits(limits=1):alt=KMeans(n_clusters=3,n_init=20,random_state=seed).fit(X)
        stable.append({'seed':seed,'ari':adjusted_rand_score(labels,alt.labels_),'inertia':alt.inertia_})
    df['Cluster']=labels
    profile=df.groupby('Cluster')[KMEANS_VARS].mean()
    profile['n']=pd.Series(labels).value_counts().sort_index()
    profile['percent_total']=100*profile.n/len(df)
    high=df.Burnout_Risk_Level.eq('High');profile['high_n']=high.groupby(labels).sum()
    profile['percent_high_within']=100*profile.high_n/profile.n
    profile['percent_all_high']=100*profile.high_n/high.sum()
    dep=int(profile.Weekly_GenAI_Hours.idxmax())
    assert int(profile.loc[dep,'n'])==9765 and int(profile.loc[dep,'high_n'])==5849
    assert np.isclose(np.average(profile.percent_high_within,weights=profile.n),24.974)
    counts=pd.crosstab(df.Cluster,df.Burnout_Risk_Level).reindex(columns=CLASES)
    evalrow=rows[1];target=evalrow['silhouette_sample']>.60
    result={'variables':KMEANS_VARS,'k':3,'n_init':20,'seed':42,'sample_seed':0,'sample_rows':10000,
        'source_notebook_sha256':sha(source),'fit_rows':50000,'metrics':evalrow,'stability':stable,
        'high_profile':int(dep),'profile_high_n':5849,'profile_n':9765,
        'high_profile_percent_total':float(profile.loc[dep,'percent_total']),
        'high_profile_percent_all_high':float(profile.loc[dep,'percent_all_high']),
        'target_silhouette_gt060_met':target,'verdict':'Aprobado con restricciones',
        'reason':'Perfiles descriptivos interpretables y estables; separación limitada y meta silhouette incumplida.',
        'scope':'CSV completo retrospectivo; no predictor ni diagnóstico; no se incorpora al clasificador',
        'fit_seconds':time.perf_counter()-start}
    write_csv(out/'evaluacion_clusters.csv',pd.DataFrame(rows));write_csv(out/'perfiles_clusters.csv',profile.reset_index())
    write_csv(out/'distribucion_riesgo.csv',counts.reset_index());write_csv(out/'estabilidad.csv',pd.DataFrame(stable))
    centers=pd.DataFrame(scaler.inverse_transform(model.cluster_centers_),columns=KMEANS_VARS)
    centers.index.name='Cluster';write_csv(out/'centroides.csv',centers.reset_index())
    assign=df[['Student_ID','Cluster','Burnout_Risk_Level']].copy();assign.insert(0,'_row_id',np.arange(len(df)))
    write_csv(out/'asignaciones.csv',assign)
    with threadpool_limits(limits=1),config_context(working_memory=128):ss=silhouette_samples(X[sample],labels[sample])
    write_csv(out/'silhouette_muestra.csv',pd.DataFrame({'_row_id':sample,'Cluster':labels[sample],'silhouette':ss}))
    joblib.dump({'scaler':scaler,'kmeans':model,'predictors':KMEANS_VARS},out/'segmentacion_descriptiva.joblib',compress=3)
    write_json(out/'evaluacion.json',result);receipt(out)
    return result


def markdown_table(frame):
    def value(x):
        if pd.isna(x):return '—'
        if isinstance(x,(float,np.floating)):return f'{x:.6f}'
        return str(x).replace('|','/').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(map(str,frame.columns))+' |','| '+' | '.join(['---']*len(frame.columns))+' |']+
                     ['| '+' | '.join(value(x) for x in row)+' |' for row in frame.itertuples(index=False,name=None)])


def report(d=None):
    d=d or opt.current()
    selection=opt.export(d);cluster=kmeans(d)
    analyze(d)
    from .visualizaciones import figures,cluster_figures
    images=figures(d)+cluster_figures(d)
    confirmations=read_json(d/'confirmacion/resultados.json')
    exterior=read_json(d/'principal/metricas_exteriores.json')
    frozen=read_json(d/'configuraciones_congeladas.json')
    comparisons=pd.read_csv(d/'comparaciones/comparacion_modelos.csv',sep=';')
    delta=pd.read_csv(d/'comparaciones/diferencias_pareadas.csv',sep=';')
    imp=pd.read_csv(d/'interpretabilidad/importancia_variables.csv',sep=';')
    agree=pd.read_csv(d/'comparaciones/coincidencias_resumen.csv',sep=';')
    claims=[];decisions=[];criteria=[]
    for family in MODELOS:
        r=confirmations['principal'][family];meta=selection['models'][family]
        decisions.append({'Modelo':family,'Función':meta['role'],'Macro F1 confirmación':r['metrics']['macro_f1'],
            'Recall High':r['metrics']['high']['recall'],'Precision High':r['metrics']['high']['precision'],
            'Mejora interna':meta['internal_criteria_met'],'Dictamen':meta['verdict']})
        criteria.append({'model':family,'outer':r['acceptance_outer'],'confirmation':r['acceptance_validation'],
            'full_training_feasible':r['settings']['feasible_inner'],'declared_targets':r['targets'],
            'internal_approved':r['approved_internal'],'verdict':meta['verdict']})
        row=delta[(delta.protocol=='confirmacion_interna')&(delta.family==family)].iloc[0]
        top=imp[(imp.family==family)&(imp.method=='permutation_macro_f1')].nlargest(3,'mean')
        claims.append(f"### {family}: resultado y configuración\n\n"
            f"Parámetros `{canonical(r['settings']['params'])}`; regla "
            f"`{'argmax' if r['settings']['threshold'] is None else 'High si P(High) >= '+str(r['settings']['threshold'])}`. "
            f"Selección interior factible: **{r['settings']['feasible_inner']}**. "
            f"Dictamen **{meta['verdict']}**.\n\n"
            f"Frente a la referencia sobre los mismos 7.500 registros: Δ Recall High **{row.delta_recall_high:+.6f}**, "
            f"Δ Macro F1 **{row.delta_macro_f1:+.6f}**, falsos negativos reducidos **{int(row.fn_reduced)}**. "
            f"High→Medium **{r['metrics']['confusion'][2][1]}**; High→Low **{r['metrics']['confusion'][2][0]}**; "
            f"falsos positivos de High **{r['metrics']['high']['fp']}**.\n\n"
            f"Variables de mayor caída media de Macro F1 por permutación: **{', '.join(top.feature)}**. "
            'Importancia del modelo, sin interpretación causal. No se altera el criterio después de ver estas cifras.')
    decisions.append({'Modelo':'kmeans','Función':'apoyo descriptivo','Macro F1 confirmación':None,
        'Recall High':None,'Precision High':None,'Mejora interna':'No aplica','Dictamen':cluster['verdict']})
    write_csv(d/'comparaciones/matriz_decision.csv',pd.DataFrame(decisions))
    criteria.append({'model':'kmeans','silhouette':cluster['metrics']['silhouette_sample'],
                     'declared_target_met':cluster['target_silhouette_gt060_met'],'verdict':cluster['verdict']})
    write_json(d/'criterios_cumplimiento.json',{'criteria':criteria,'targets_provenance':'Declaradas ahora por el usuario; no constan en Fase 1',
        'external_confirmation':'Confirmación externa independiente pendiente.','institutional_approved':False})
    fullselection={**selection,'kmeans':cluster,'deployment':{'tree_priority_only_if_approved':True,
        'no_automatic_logistic_substitution':True,'no_ensemble':True,'institutional_use':False,
        'academic_descriptive_only_if_no_classifier_approved':not any(x['internal_criteria_met'] for x in selection['models'].values())}}
    write_json(d/'seleccion_final.json',fullselection)
    alltimings=[read_json(p) for p in d.glob('*/*/interiores/*/*/ajustes.json')]
    fitcount=sum(p['fits'] for p in alltimings)
    fitseconds=sum(p['total_fit_seconds'] for p in alltimings)
    outercount=0
    for p in d.glob('*/*/evaluados/resultados.json'):
        values=read_json(p);outercount+=len(values);fitseconds+=sum(x['fit_seconds'] for x in values.values())
    confirmcount=sum(len(v) for v in confirmations.values());fitseconds+=sum(r['fit_seconds'] for v in confirmations.values() for r in v.values())
    exportcount=sum(r['refitted_export'] is not None for r in selection['models'].values())
    fitseconds+=sum(r.get('fit_seconds',0) for r in selection['models'].values())
    timing={'inner_fits':fitcount,'outer_refits':outercount,'confirmation_fits':confirmcount,
        'approved_final_refits':exportcount,'classifier_fits_total':fitcount+outercount+confirmcount+exportcount,
        'classifier_fit_seconds_total':fitseconds,'kmeans_analysis_seconds':cluster['fit_seconds'],
        'note':'Measured fitting time; excludes interpretation, I/O, notebook rendering and verification; no repeated searches in notebooks.'}
    write_json(d/'tiempos.json',timing)
    spec={'experiment_id':d.name,'status':'academic only; external validation pending',
        'models':selection['models'],'feature_order':predictors('principal'),
        'input_validation':{'columns':'exact 14 names and order','no_nulls':True,'numeric_finite':True,
            'known_categorical_values':'schema from Phase 3; unknown one-hot categories ignored, report incidence',
            'boolean':'Paid_Subscription actual booleans','ranges':'Phase 2 plausibility criteria; not clinical scales'},
        'output':{'classification':['Low','Medium','High'],'probability_columns':CLASES,
            'probability_meaning':'uncalibrated estimated label probabilities; diagnostic reliability checked',
            'trace_fields_outside_predictors':prep.TRAZABILIDAD,'independent_model_outputs':True},
        'kmeans':{'file':'kmeans/segmentacion_descriptiva.joblib','variables':KMEANS_VARS,'k':3,
            'scope':'only descriptive profiles; no risk prediction or causal recommendations'},
        'versions':versions(),'prohibited':['clinical decisions','punitive academic automation','individual intervention based only on a prediction'],
        'dashboard_implemented':False}
    write_json(d/'especificacion_fase6.json',spec)
    folders=FASE/'informes';folders.mkdir(exist_ok=True)
    audit=read_json(FASE/'configuraciones/auditoria_inicial.json')
    legacy=read_json(FASE/'configuraciones/verificadores_heredados.json')
    inherited=pd.DataFrame([{'Contexto/herramienta':k,'Código salida':v['exit_code']} for k,v in legacy.items()])
    text_audit=('# Auditoría y reparación\n\n'+markdown_table(pd.DataFrame(audit['repairs']))+'\n\n'+markdown_table(inherited)+
        '\n\nLos verificadores históricos pasan en la revisión aislada e7d0cf0a. En la raíz actual fallan por el hash del README posterior: '
        'se registra el fallo, no se altera el manifiesto histórico ni se declara compatible el flujo antiguo completo. '
        'Fase 5 verifica explícitamente datos, particiones y artefactos de aquella revisión y separa los cambios documentales actuales.')
    (folders/'auditoria_fase_4.md').write_text(text_audit+'\n',encoding='utf-8',newline='\n')
    compact=comparisons[['protocol','scenario','family','macro_f1','accuracy','precision_high','recall_high','fn_high','fp_high']]
    wsummary=pd.read_csv(d/'comparaciones/resumen_class_weight.csv',sep=';')
    wsummary=wsummary[wsummary.scenario=='principal'][['family','class_weight','feasible','threshold',
                    'macro_f1','accuracy','precision_high','recall_high','fn_high','fp_high','f1_Low','f1_Medium']]
    csummary=pd.read_csv(d/'comparaciones/calibracion_resumen.csv',sep=';')
    csummary=csummary[csummary.dataset.str.startswith('confirmacion_interna_principal')]
    rules=read_json(d/'interpretabilidad/arbol_estructura_y_rutas.json')
    summary=markdown_table(pd.DataFrame(decisions))
    q=[
        '1. **Diferenciación de clases:** las métricas por clase muestran discriminación parcial y errores relevantes. '
           'No se demuestra una clasificación suficientemente fiable para decisiones institucionales.',
        '2–3. **Identificación de High y falsos negativos:** las diferencias pareadas siguientes cuantifican mejoras y pérdidas sobre las mismas muestras, sin mezclar prueba histórica con OOF o confirmación.\n\n'+markdown_table(delta),
        '4–5. **Precision y Macro F1:** ambos requisitos se verifican sin redondear en exteriores y confirmación. '
           'Una pérdida pequeña sigue siendo incumplimiento bajo el criterio acordado de pérdida cero.',
        f'6–7. **Variables y reglas:** ver importancias por permutación e impureza y coeficientes exportados. '
           f'El árbol evaluado tiene profundidad {rules["depth"]}, {rules["nodes"]} nodos y {rules["leaves"]} hojas. '
           'Las reglas CART completas y las tres rutas de ejemplo están exportadas; cuando existe umbral High la decisión final incluye esa regla adicional.',
        '8. **Complementariedad:** aciertos y High exclusivos de cada modelo se cuantifican en coincidencias_resumen.csv. '
           'Se conservan ambas salidas; no hay votación, stacking ni sustitución automática.',
        f'9. **K-Means:** perfil de mayor uso de IA: {cluster["profile_n"]} registros '
           f'({cluster["high_profile_percent_total"]:.2f} %); {cluster["profile_high_n"]} High '
           f'({cluster["high_profile_percent_all_high"]:.2f} % de todos los High). Describe asociaciones retrospectivas.',
        '10. **Metas técnicas:** F1 macro ≥0,78, Recall High ≥0,85 y silhouette >0,60 son metas declaradas ahora. '
           'Los criterios históricos verificables no contenían esos números. Su cumplimiento se registra separado; no se modificó la Fase 1.',
        '11–12. **Criterios internos y despliegue:** el dictamen individual determina qué puede mostrarse. '
           'Los modelos no aprobados se conservan como experimentales, sin autorización de despliegue predictivo. '
           'La logística no sustituye al árbol cuando este falla.',
        '13. **Límites:** fórmula de la etiqueta y origen sintético no confirmados; sin validación institucional, '
           'sin inferencia causal o clínica. GPA final y retención son retrospectivos. Los errores no prueban ruido de etiquetas ni una causa concreta.'
    ]
    sections=[f'# EduAnalytics · Informe final de Fase 5\n\nExperimento `{d.name}`. Python 3.10.6, scikit-learn 1.7.2.',
        '## Objetivo y decisiones\n\nEvaluar un prototipo académico retrospectivo. Árbol candidato principal, logística secundaria y K-Means descriptivo. '
        'Random Forest conserva su papel histórico y no se volvió a entrenar: no ganó el Macro F1 histórico, '
        'tiene mayor complejidad y queda fuera del despliegue por la arquitectura interpretable acordada. '
        'Esto no demuestra que otra búsqueda del bosque fuera incapaz de mejorar; no fue el alcance autorizado. '
        'El KPI permanece **24,974 % de etiquetas High**; '
        'mejorar la predicción no demuestra reducir ese KPI ni burnout real.',
        '## Auditoría y procedencia de criterios\n\n'+text_audit,
        '## Protocolo congelado\n\nCinco pliegues exteriores históricos sobre 35.000 registros, tres interiores estratificados con semilla 42, '
        '24 configuraciones de árbol y 16 de logística, cuatro ponderaciones, argmax y 13 umbrales. '
        'Mismas combinaciones en escenarios principal de 14 y sensibilidad de 12 predictores. '
        'Preprocesamiento aprendido dentro de cada ajuste. Referencia logística C=100 sin pesos reajustada en las mismas muestras. '
        'Solo las predicciones interiores seleccionan parámetros y umbrales. Exteriores evalúan el procedimiento. '
        'Si no hay configuración interior factible, se conserva el mejor argmax por Macro F1 como diagnóstico explícito, sin aprobación automática. '
        'Ambas configuraciones finales se congelaron antes de una sola confirmación fija de 7.500 registros. '
        'La regla High usa P(High)≥umbral y después argmax Low/Medium. La prueba histórica no se reutilizó para estos ajustes ni aprobación.',
        '## Resultados por protocolo\n\n'+markdown_table(compact),
        '## Configuraciones y diagnóstico individual\n\n'+'\n\n'.join(claims),
        '## Pesos y umbrales\n\nTodas las combinaciones efectivas, sus pesos y los 14 mecanismos de decisión se conservan en '
        '`hiperparametros_evaluados.csv`, `evaluacion_class_weight.csv` y `evaluacion_umbrales.csv`. '
        'Las curvas proceden de OOF interior: no se emplea confirmación para elegir umbral. '
        'Las probabilidades se alinean mediante classes_, se comprobaron sumas y rango. '
        'Brier, log-loss y diagramas de fiabilidad diagnostican calibración; no se declara calibración perfecta ni significado clínico.',
        '### Resumen conjunto por ponderación (OOF interior de selección)\n\n'+markdown_table(wsummary)+
        '\n\nCada fila es una configuración y regla conjuntas, no máximos de columnas de modelos distintos. '
        'Sin factibilidad se muestra el mejor argmax diagnóstico. En el árbol las seis estructuras muestreadas por peso '
        'no son necesariamente idénticas: este resumen no aísla el efecto puro de ponderar. '
        'Estos resultados seleccionan; no son evaluación independiente.',
        '### Fiabilidad de probabilidades\n\n'+markdown_table(csummary)+
        '\n\nECE depende de los diez intervalos elegidos. Sus valores, Brier y log-loss describen desviaciones de fiabilidad; '
        'no se entrenó un calibrador posterior ni se autorizó mostrar estas estimaciones como riesgo clínico. '
        'Ponderar etiquetas puede desplazar probabilidades; una recalibración futura requeriría protocolo propio dentro de entrenamiento.',
        '## Interpretación y variabilidad\n\nLos coeficientes se interpretan conjuntamente, con numéricas estandarizadas y one-hot completo; '
        'no son efectos causales ni contrastes contra una categoría omitida. Impureza puede favorecer variables con más cortes; '
        'permutación depende del modelo y de correlaciones. DE de cinco permutaciones y DE entre pliegues no son intervalos de confianza. '
        'Las diferencias son pareadas, pero no se declara superioridad estadística. La revisión histórica de prueba es retrospectiva; '
        'los perfiles OOF orientan el diagnóstico de la nueva iteración.',
        '## Coincidencias y discrepancias\n\n'+markdown_table(agree)+
        '\n\nEl análisis no combina los clasificadores. La prioridad de árbol solo es aplicable si está aprobado.',
        '## K-Means\n\n'+markdown_table(pd.read_csv(d/'kmeans/evaluacion_clusters.csv',sep=';'))+
        f'\n\nSe mantienen tres perfiles por interpretación académica. Silhouette **{cluster["metrics"]["silhouette_sample"]:.6f}**, '
        f'meta >0,60 cumplida: **{cluster["target_silhouette_gt060_met"]}**. '
        f'ARI de inicializaciones: {[round(v["ari"],6) for v in cluster["stability"]]}. '
        'Una inicialización estable no demuestra separación fuerte ni tres tipos naturales de estudiante. '
        'El ajuste descriptivo utiliza 50.000 registros; la etiqueta se cruza después y no entra en las distancias. '
        'Los porcentajes dentro del perfil, sobre todos los registros y sobre todos los High se muestran separados. '
        f'Dictamen: **{cluster["verdict"]}** para descripción, con objetivo técnico incumplido.',
        '## Cumplimiento del objetivo y preguntas de negocio\n\n'+'\n\n'.join(q),
        '## Matriz de decisión\n\n'+summary+'\n\n**'+selection['message']+'**\n\n'
        'Cada dictamen separa utilidad académica, mejora interna, metas técnicas y aptitud institucional. '
        'Los clasificadores solo se exportan reajustados con 42.500 registros si cumplen todos los criterios. '
        'Se conservan siempre los artefactos exactos evaluados con 35.000 registros. No se asignan métricas de prueba a un modelo reajustado que no recibió dicha evaluación.',
        '## Ejecución y reproducibilidad\n\n'+markdown_table(pd.DataFrame([timing]))+
        '\n\nVer `verificacion.json` y `ejecucion_notebooks_*.json` para controles efectivamente ejecutados. '
        'Las búsquedas se reanudan mediante recibos y probabilidades interiores; los notebooks no repiten entrenamientos ya verificados. '
        'Las horas de cómputo de ajuste no incluyen lectura, figuras ni renderizado.',
        '## Preparación de Fase 6\n\nVer `especificacion_fase6.json`: entradas, orden, clases, reglas, probabilidades y modelos con su estado. '
        'No se construyó dashboard. Un futuro dashboard mostrará cada salida separadamente y deberá identificar los modelos no aprobados como experimentales. '
        '**Confirmación externa independiente pendiente.** La validación fija ya se usó en Fase 4 y el CSV completo fue explorado: '
        'la confirmación es interna. No se autorizan decisiones clínicas, sanciones automatizadas ni intervenciones individuales basadas solo en modelos.',
        '## Referencias\n\n[CRISP-DM: siguientes pasos](https://www.ibm.com/docs/en/spss-modeler/18.6.0?topic=evaluation-determining-next-steps), '
        '[validación anidada](https://scikit-learn.org/1.7/auto_examples/model_selection/plot_nested_cross_validation_iris.html), '
        '[métricas](https://scikit-learn.org/1.7/modules/model_evaluation.html), '
        '[clustering](https://scikit-learn.org/1.7/modules/clustering.html).']
    if (d/'cierre.json').exists():
        sections.append('## Estado formal de la fase\n\nFase 5 completa: protocolo ejecutado, cinco notebooks con salidas, '
            'verificaciones e inferencia independiente realizadas. El cierre no equivale a aprobar modelos. '
            'Ver `cierre.json`, `copia_limpia.json` y `verificacion.json` para evidencia y alcance de cada prueba. '
            'Fase 6 queda especificada, con clasificadores no habilitados para despliegue predictivo bajo los criterios actuales.')
    (FASE/'INFORME_FINAL_FASE_5.md').write_text('\n\n'.join(sections)+'\n',encoding='utf-8',newline='\n')
    (folders/'decision_despliegue.md').write_text('# Decisión individual y Fase 6\n\n'+summary+'\n\n'+selection['message']+
        '\n\nConfirmación externa independiente pendiente. No hay aprobación institucional. La logística no reemplaza automáticamente al árbol. '
        'Especificación técnica: `artefactos/'+d.name+'/especificacion_fase6.json`.\n',encoding='utf-8',newline='\n')
    (folders/'cumplimiento_objetivos.md').write_text('# Cumplimiento\n\n'+'\n\n'.join(q)+'\n',encoding='utf-8',newline='\n')
    (folders/'analisis_errores.md').write_text('# Errores pareados y su interpretación\n\n'+markdown_table(delta)+
        '\n\nSe conservan medias, medianas, DE, cuartiles, extremos y categorías de TP/FN/FP en los CSV de comparaciones. '
        'Las figuras usan OOF exterior para describir errores de desarrollo. La prueba histórica solo es diagnóstico retrospectivo. '
        'Superposición, ruido de etiquetas e información insuficiente son hipótesis, sin atribución causal.\n',encoding='utf-8',newline='\n')
    tops=imp[imp.method=='permutation_macro_f1'].sort_values(['family','mean'],ascending=[True,False])
    (folders/'evaluacion_variables.md').write_text('# Interpretación predictiva\n\n'+markdown_table(tops[['family','feature','mean','std']])+
        '\n\nPermutación sobre confirmación no usada para ajustar los modelos. Cinco repeticiones; DE no es intervalo de confianza. '
        'Las figuras, coeficientes, reglas completas y rutas están en interpretabilidad. No se atribuye causalidad ni se deduce fórmula de burnout.\n',encoding='utf-8',newline='\n')
    (folders/'evaluacion_modelos.md').write_text('# Modelos: protocolos separados\n\n'+markdown_table(compact)+
        '\n\n'+'\n\n'.join(claims)+'\n',encoding='utf-8',newline='\n')
    (folders/'evaluacion_kmeans.md').write_text('# Segmentación descriptiva\n\n'+canonical(cluster)+
        '\n\nNo se usa objetivo ni identificadores como entradas. Silhouette no cumple >0,60; '
        'la estabilidad entre inicializaciones no demuestra separación fuerte. Dictamen: apoyo descriptivo con restricciones.\n',encoding='utf-8',newline='\n')
    (folders/'limitaciones.md').write_text('# Límites y confirmación pendiente\n\n'+q[-1]+
        '\n\nPrueba y validación ya se consultaron históricamente. El CSV completo se exploró. '
        'No se declara una nueva cohorte ni superioridad estadística. Confirmación externa independiente pendiente. '
        'El origen sintético sigue sin confirmarse. No hay autorización institucional ni clínica.\n',encoding='utf-8',newline='\n')
    write_json(d/'figuras_generadas.json',{'figures':[str(p.relative_to(ROOT).as_posix()) for p in images]})
    return fullselection
