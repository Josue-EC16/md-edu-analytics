"""Búsqueda interior adaptativa congelada y evaluación sin usar prueba histórica."""
import hashlib
import json
import time
import warnings
from datetime import datetime,timezone
import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.model_selection import StratifiedKFold
from threadpoolctl import threadpool_limits
from .core import *


def complexity(model,family,params):
    clf=model.named_steps['clasificador']
    return [clf.get_depth(),clf.tree_.node_count,clf.get_n_leaves()] if family=='arbol' else [params['C']]


def fit(family,scenario,params,X,y):
    model=pipeline(family,scenario,params);start=time.perf_counter()
    with warnings.catch_warnings(record=True) as found,threadpool_limits(limits=1):
        warnings.simplefilter('always');model.fit(X,y)
    elapsed=time.perf_counter()-start
    messages=[{'category':v.category.__name__,'message':str(v.message)} for v in found]
    ct=model.named_steps['preprocesamiento'].named_steps['columnas']
    if family=='logistica':
        scale=ct.named_transformers_['numericas'].named_steps['escalado']
        assert scale.n_samples_seen_==len(X)
        iterations=model.named_steps['clasificador'].n_iter_.tolist()
    else:iterations=None
    for c,cats in zip(prep.CATEGORICAS,ct.named_transformers_['categoricas'].categories_):
        assert set(cats)==set(X[c])
    return model,{'fit_seconds':elapsed,'warnings':messages,'iterations':iterations,
        'converged':not any(issubclass(v.category,ConvergenceWarning) for v in found),
        'complexity':complexity(model,family,params),'preprocessing_train_only':True}


def old_match(family,params):
    old=read_json(LEGACY/'protocolo.json')['candidates'][family]
    return next((i for i,p in enumerate(old) if config_key(family,p)==config_key(family,params)),None)


def probabilities(d,scenario,stage,family,params,positions):
    key=config_key(family,params);folder=d/scenario/stage/'interiores'/family/key
    if (folder/'recibo.json').exists():
        check_receipt(folder);record=read_json(folder/'ajustes.json')
        assert record['positions_sha256']==rows_fingerprint(positions)
        assert canonical(record['params'])==canonical(params)
        z=np.load(folder/'probabilidades.npz');assert np.array_equal(z['positions'],positions)
        return z['p'],record
    X,y,_=dataset('train',scenario);Xs,ys=X.iloc[positions],y.iloc[positions]
    interior=list(StratifiedKFold(3,shuffle=True,random_state=42).split(Xs,ys))
    oldindex=old_match(family,params);record=None
    if oldindex is not None:
        origin=LEGACY/scenario/stage/'interiores'/family/f'{oldindex:02d}'
        check_receipt(origin);z=np.load(origin/'probabilidades.npz');original=read_json(origin/'ajustes.json')
        assert np.array_equal(z['positions'],positions)
        assert config_key(family,original['params'])==key
        for (a,b),log in zip(interior,original['folds']):
            assert hashlib.sha256(Xs.index[a].to_numpy().tobytes()).hexdigest()==log['train_row_id_sha256']
            assert hashlib.sha256(Xs.index[b].to_numpy().tobytes()).hexdigest()==log['validation_row_id_sha256']
        assert len(original['folds'])==3
        p=z['p'].copy()
        record={'reused':True,'origin':origin.relative_to(ROOT).as_posix(),
            'origin_receipt_sha256':sha(origin/'recibo.json'),'new_fits':0,'reused_fits':3,
            'fit_seconds_new':0.,'historical_fit_seconds':original['total_fit_seconds'],
            'folds':original['folds'],'converged':True,'complexity':None,
            'reuse_evidence':'same input hashes, scenario, positions, inner folds, effective pipeline parameters, seed, versions and class order; selection policy differs'}
    else:
        p=np.full((len(Xs),3),np.nan);logs=[]
        for j,(a,b) in enumerate(interior):
            assert not set(Xs.index[a])&set(Xs.index[b])
            model,log=fit(family,scenario,params,Xs.iloc[a],ys.iloc[a])
            with threadpool_limits(limits=1):p[b]=aligned_proba(model,Xs.iloc[b])
            log.update(fold=j,train_rows=len(a),validation_rows=len(b),overlap=0,
                train_row_id_sha256=hashlib.sha256(Xs.index[a].to_numpy().tobytes()).hexdigest(),
                validation_row_id_sha256=hashlib.sha256(Xs.index[b].to_numpy().tobytes()).hexdigest())
            logs.append(log)
        record={'reused':False,'new_fits':3,'reused_fits':0,'folds':logs,
            'fit_seconds_new':sum(l['fit_seconds'] for l in logs),'converged':all(l['converged'] for l in logs),
            'complexity':np.mean([l['complexity'] for l in logs],axis=0).tolist()}
    assert np.isfinite(p).all() and np.allclose(p.sum(1),1)
    folder.mkdir(parents=True,exist_ok=True);np.savez_compressed(folder/'probabilidades.npz',p=p,positions=positions)
    record.update(params=params,positions_sha256=rows_fingerprint(positions),family=family,
        scenario=scenario,stage=stage,config_key=key,probability_classes=CLASES)
    write_json(folder/'ajustes.json',record);receipt(folder)
    return p,record


def actual_complexity(d,scenario,stage,family,params,positions):
    """Recuperación perezosa solo para desempates; nunca altera un checkpoint histórico."""
    key=config_key(family,params);path=d/scenario/stage/'complejidad'/f'{family}_{key}.json'
    if path.exists():return read_json(path)['complexity']
    X,y,_=dataset('train',scenario);Xs,ys=X.iloc[positions],y.iloc[positions]
    logs=[];p=np.full((len(Xs),3),np.nan)
    for a,b in StratifiedKFold(3,shuffle=True,random_state=42).split(Xs,ys):
        model,log=fit(family,scenario,params,Xs.iloc[a],ys.iloc[a]);p[b]=aligned_proba(model,Xs.iloc[b]);logs.append(log)
    saved=np.load(d/scenario/stage/'interiores'/family/key/'probabilidades.npz')['p']
    assert np.array_equal(p,saved)
    result={'complexity':np.mean([l['complexity'] for l in logs],axis=0).tolist(),
        'new_fits':3,'fit_seconds_new':sum(l['fit_seconds'] for l in logs),'reason':'exact complexity tie with historical checkpoint',
        'probabilities_reproduced':'EXACT','folds':logs}
    write_json(path,result);return result['complexity']


def pick(rows,reference,d,scenario,stage,family,positions,count=1):
    valid=[r for r in rows if r['converged'] and feasible_row(r,reference)]
    feasible=bool(valid)
    remaining=valid if valid else [r for r in rows if r['converged'] and r['threshold'] is None]
    if not remaining:raise RuntimeError('Ninguna configuración convergente; no emitir selección.')
    metrics=['recall_high','f2_high','macro_f1','precision_high'] if feasible else ['macro_f1','recall_high','f2_high','precision_high']
    selected=[]
    while remaining and len(selected)<count:
        ties=remaining
        for k in metrics:
            best=max(r[k] for r in ties);ties=[r for r in ties if r[k]>=best-TOL]
        distinct={r['config_key']:r for r in ties}
        if len(distinct)>1:
            for key,row in distinct.items():
                if row['complexity'] is None:
                    c=actual_complexity(d,scenario,stage,family,json.loads(row['params']),positions)
                    for v in rows:
                        if v['config_key']==key:v['complexity']=c
        chosen=min(ties,key=lambda r:(tuple(r['complexity'] or [json.loads(r['params']).get('max_depth',0)]),
            r['config_key'],r['threshold'] is not None,r['threshold'] or -1))
        selected.append(chosen)
        remaining=[r for r in remaining if r['config_key']!=chosen['config_key']]
    return selected,feasible


def local_configs(family,broad,seeds):
    used={config_key(family,p) for p in broad}
    pool=[p for p in all_candidates(family) if config_key(family,p) not in used]
    pool.sort(key=lambda p:(min(distance(family,p,q) for q in seeds),canonical(p)))
    assert len(pool)>=40
    return pool[:40]


def search(d,scenario,stage,positions):
    out=d/scenario/stage;final=out/'seleccion_interior.json'
    if final.exists():
        saved=read_json(final);assert sha(out/'evaluacion_umbrales.csv')==saved['scores_sha256'];return saved
    cfg=read_json(d/'protocolo.json');_,y,_=dataset('train',scenario);ys=y.iloc[positions]
    reference_params=normalize('logistica',original_params('logistica'))
    refp,_=probabilities(d,scenario,stage,'logistica',reference_params,positions)
    reference=threshold_scores(ys,refp)[0];allrows=[];settings={}
    for family in MODELOS:
        candidates=cfg['broad_candidates'][family];familyrows=[]
        def evaluate_configs(configs,level):
            for params in configs:
                p,log=probabilities(d,scenario,stage,family,params,positions)
                scores=threshold_scores(ys,p)
                for score in scores:
                    familyrows.append({**score,'scenario':scenario,'stage':stage,'family':family,
                        'level':level,'config_key':config_key(family,params),'params':canonical(params),
                        'complexity':log['complexity'],'converged':log['converged'],
                        'reused':log['reused'],'feasible':log['converged'] and feasible_row(score,reference),
                        'fit_seconds_new':log['fit_seconds_new']})
        evaluate_configs(candidates,'broad')
        seeds,_=pick(familyrows,reference,d,scenario,stage,family,positions,4)
        local=local_configs(family,candidates,[json.loads(r['params']) for r in seeds])
        sequence={'family':family,'scenario':scenario,'stage':stage,'seed_rows':seeds,'local_candidates':local,
            'source':'interior predictions only','reference':reference}
        write_json(out/f'{family}_refinamiento.json',sequence)
        evaluate_configs(local,'local')
        chosen,feasible=pick(familyrows,reference,d,scenario,stage,family,positions)
        best=chosen[0]
        settings[family]={'params':json.loads(best['params']),'threshold':best['threshold'],
            'feasible_inner':feasible,'config_key':best['config_key'],'scores':best,'configurations':120}
        assert len({r['config_key'] for r in familyrows})==120
        allrows.extend(familyrows)
        print(f'{scenario}/{stage}/{family}: 120 configuraciones; factible={feasible}; Recall={best["recall_high"]:.6f}; F1={best["macro_f1"]:.6f}',flush=True)
    frame=pd.DataFrame([{**r,'threshold':'argmax' if r['threshold'] is None else r['threshold'],
        'complexity':canonical(r['complexity'])} for r in allrows])
    write_csv(out/'evaluacion_umbrales.csv',frame)
    result={'families':settings,'reference_inner':reference,'scores_sha256':sha(out/'evaluacion_umbrales.csv'),
        'positions_sha256':rows_fingerprint(positions),'configured_candidates':240,'decision_policies':14880}
    write_json(final,result);return result


def outer_folds():
    f=pd.read_csv(LEGACY/'particiones/pliegues_exteriores.csv',sep=';');X,y,t=dataset()
    assert np.array_equal(f.train_position,np.arange(len(X))) and np.array_equal(f.label,y)
    assert np.array_equal(f[prep.TRAZABILIDAD],t[prep.TRAZABILIDAD])
    return [(np.flatnonzero(f.fold.to_numpy()!=k),np.flatnonzero(f.fold.to_numpy()==k)) for k in range(5)]


def augment_old_metrics(m):
    m=json_safe(m);p,r=m['high']['precision'],m['high']['recall']
    m['high']['f2']=5*p*r/(4*p+r) if 4*p+r else 0.
    return m


def evaluate_stage(d,scenario,stage,train_positions,eval_positions,settings,validation=False):
    folder=d/scenario/stage/'evaluados';folder.mkdir(parents=True,exist_ok=True)
    X,y,t=dataset('train',scenario)
    Xe,ye,te=(dataset('validation',scenario) if validation else (X.iloc[eval_positions],y.iloc[eval_positions],t.iloc[eval_positions]))
    results={}
    for family in ['referencia']+MODELOS:
        path=folder/f'{family}_resultado.json'
        if path.exists():
            record=read_json(path)
            assert sha(folder/f'{family}.joblib')==record['model_sha256']
            assert sha(folder/f'{family}_predicciones.csv')==record['predictions_sha256']
            results[family]=record;continue
        setting={'params':normalize('logistica',original_params('logistica')),'threshold':None,'feasible_inner':True} if family=='referencia' else settings[family]
        actualfamily='logistica' if family=='referencia' else family
        if family=='referencia':
            origin=(LEGACY/'confirmacion'/f'{scenario}_referencia.joblib' if validation else
                LEGACY/scenario/stage/'evaluados/referencia.joblib')
            sourcefolder=origin.parent;check_receipt(sourcefolder)
            model=joblib.load(origin);log={'fit_seconds':0.,'new_fits':0,'reused':True,
                'origin':origin.relative_to(ROOT).as_posix(),'origin_sha256':sha(origin)}
        else:
            pipe,log=fit(actualfamily,scenario,setting['params'],X.iloc[train_positions],y.iloc[train_positions])
            if not log['converged']:raise RuntimeError('Modelo seleccionado sin convergencia en reajuste; no aprobar.')
            model=ModeloConRegla.from_fitted(pipe,setting['threshold']);log.update(new_fits=1,reused=False)
        with threadpool_limits(limits=1):
            start=time.perf_counter();p=model.predict_proba(Xe);pred=model.predict(Xe);elapsed=time.perf_counter()-start
            pt=model.predict_proba(X.iloc[train_positions])
        met=evaluate(ye,pred,p);train=evaluate(y.iloc[train_positions],decide(pt,setting['threshold']),pt)
        joblib.dump(model,folder/f'{family}.joblib',compress=3)
        write_csv(folder/f'{family}_predicciones.csv',predictions(te,ye,p,pred))
        record={'metrics':met,'train':train,'settings':setting,'fit':log,'inference_seconds':elapsed,
            'train_rows':len(train_positions),'evaluation_rows':len(Xe),
            'train_positions_sha256':rows_fingerprint(train_positions),
            'model_sha256':sha(folder/f'{family}.joblib'),'predictions_sha256':sha(folder/f'{family}_predicciones.csv')}
        write_json(path,record);results[family]=record
    receipt(folder);return results


def nested(d=None):
    d=d or current();X,y,t=dataset()
    for scenario in ESCENARIOS:
        for k,(a,b) in enumerate(outer_folds()):
            stage=f'exterior_{k}'
            if (d/'confirmacion_iniciada.json').exists() and not (d/scenario/stage/'evaluados/recibo.json').exists():
                raise RuntimeError('No añadir selección tras iniciar confirmación.')
            settings=search(d,scenario,stage,a)['families']
            evaluate_stage(d,scenario,stage,a,b,settings)
        summary={}
        for family in ['referencia']+MODELOS:
            parts=[];foldmetrics=[]
            for k,(_,b) in enumerate(outer_folds()):
                folder=d/scenario/f'exterior_{k}'/'evaluados';check_receipt(folder)
                f=pd.read_csv(folder/f'{family}_predicciones.csv',sep=';',float_precision='round_trip');f['outer_fold']=k
                parts.append(f);foldmetrics.append(read_json(folder/f'{family}_resultado.json'))
            frame=pd.concat(parts).set_index('_row_id',drop=False).loc[t._row_id].reset_index(drop=True)
            assert np.array_equal(frame.actual,y) and np.array_equal(frame.Student_ID,t.Student_ID)
            p=frame[['prob_'+c for c in CLASES]].to_numpy();met=evaluate(y,frame.predicted,p)
            summary[family]={'metrics':met,'folds':foldmetrics,
                'macro_f1_fold_std':float(np.std([v['metrics']['macro_f1'] for v in foldmetrics]))}
            write_csv(d/scenario/f'{family}_predicciones_exteriores.csv',frame)
        for family in MODELOS:summary[family]['acceptance']=gates(summary[family]['metrics'],summary['referencia']['metrics'])
        write_json(d/scenario/'metricas_exteriores.json',summary)
    return d


def freeze(d=None):
    d=d or current();path=d/'configuraciones_congeladas.json'
    if path.exists():
        assert sha(path)==read_json(d/'recibo_congelacion.json')['sha256'];return read_json(path)
    for s in ESCENARIOS:assert (d/s/'metricas_exteriores.json').exists(),'Completar OOF antes de congelar.'
    assert not (d/'confirmacion_iniciada.json').exists()
    settings={s:search(d,s,'seleccion_final',np.arange(35000)) for s in ESCENARIOS}
    frozen={'experiment_id':d.name,'settings':settings,'protocol_sha256':sha(d/'protocolo.json'),
        'selection_data':'original training only; 35000','validation_not_loaded':True}
    write_json(path,frozen);write_json(d/'recibo_congelacion.json',{'sha256':sha(path),
        'frozen_utc':datetime.now(timezone.utc).isoformat()})
    return frozen


def confirm(d=None):
    d=d or current();frozen=freeze(d)
    marker=d/'confirmacion_iniciada.json'
    if not marker.exists():write_json(marker,{'frozen_sha256':sha(d/'configuraciones_congeladas.json'),
        'started_utc':datetime.now(timezone.utc).isoformat(),'resume':'only missing models with identical frozen configuration'})
    assert read_json(marker)['frozen_sha256']==sha(d/'configuraciones_congeladas.json')
    allresults={}
    for s in ESCENARIOS:
        results=evaluate_stage(d,s,'confirmacion',np.arange(35000),None,frozen['settings'][s]['families'],True)
        outer=read_json(d/s/'metricas_exteriores.json')
        for family in MODELOS:
            r=results[family];r['acceptance_validation']=gates(r['metrics'],results['referencia']['metrics'])
            r['acceptance_outer']=outer[family]['acceptance']
            r['approved_internal']=(s=='principal' and r['settings']['feasible_inner'] and
                all(r['acceptance_outer'].values()) and all(r['acceptance_validation'].values()))
        allresults[s]=results
    write_json(d/'resultados_confirmacion.json',allresults);return allresults


def export(d=None):
    d=d or current();results=confirm(d);folder=d/'modelos_finales';folder.mkdir(exist_ok=True)
    if (folder/'seleccion_final.json').exists():check_receipt(folder);return read_json(folder/'seleccion_final.json')
    models={}
    for family in MODELOS:
        r=results['principal'][family];ok=r['approved_internal'];targets={
            'macro_f1_078':r['metrics']['macro_f1']+TOL>=.78,'recall_high_085':r['metrics']['high']['recall']+TOL>=.85}
        entry={'role':'principal' if family=='arbol' else 'secundario','internal_criteria_met':ok,
            'verdict':('Aprobado para demostración académica' if all(targets.values()) else 'Aprobado con restricciones') if ok else 'No aprobado',
            'settings':r['settings'],'targets':targets,'institutional_use':False,'refitted_export':None,
            'evaluated_model':f'principal/confirmacion/evaluados/{family}.joblib',
            'evaluated_model_sha256':r['model_sha256'],'external_confirmation':'pending'}
        if ok:
            X,y,_=dataset();Xv,yv,_=dataset('validation');pipe,log=fit(family,'principal',r['settings']['params'],pd.concat([X,Xv]),pd.concat([y,yv]))
            assert log['converged']
            model=ModeloConRegla.from_fitted(pipe,r['settings']['threshold']);path=folder/f'{family}_prototipo.joblib'
            joblib.dump(model,path,compress=3)
            sample=Xv.iloc[:100];probs=model.predict_proba(sample)
            write_csv(folder/f'{family}_referencia_recarga.csv',predictions(dataset('validation')[2].iloc[:100],yv.iloc[:100],probs,model.predict(sample)))
            entry.update(refitted_export=path.relative_to(d).as_posix(),exported_sha256=sha(path),training_rows=42500,
                fit=log,metrics_for_refitted_model=None,
                scope='Prototipo académico con evaluación interna y confirmación externa pendiente')
        models[family]=entry
    selection={'experiment_id':d.name,'previous_experiment':LEGACY_ID,'models':models,
        'kmeans':read_json(LEGACY/'seleccion_final.json')['kmeans'],
        'frozen_sha256':sha(d/'configuraciones_congeladas.json'),'official_criteria':read_json(d/'criterios_aceptacion.json'),
        'message':'Aprobación individual restringida; confirmación externa pendiente.' if any(v['internal_criteria_met'] for v in models.values()) else 'Sin mejora aceptable bajo los criterios establecidos.',
        'no_ensemble':True,'no_automatic_logistic_substitution':True,'historical_test_reused_for_candidates':False}
    write_json(folder/'seleccion_final.json',selection);receipt(folder);write_json(d/'seleccion_final.json',selection)
    return selection
