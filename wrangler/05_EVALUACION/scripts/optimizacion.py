"""Selección conjunta en pliegues interiores; evaluación exterior y confirmación separadas."""
import hashlib
import itertools
import time
import warnings
from datetime import datetime, timezone
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import ParameterSampler, StratifiedKFold
from sklearn.exceptions import ConvergenceWarning
from threadpoolctl import threadpool_limits
from .base import *
from .metricas import evaluate, acceptable, passed
from .umbrales import THRESHOLDS, decide, ModeloConRegla

WEIGHTS = [None, 'balanced', {'Low':1,'Medium':1,'High':2}, {'Low':1,'Medium':1,'High':4}]


def configurations():
    logistic=[{'C':c,'class_weight':w} for c in [.1,1,10,100] for w in WEIGHTS]
    tree=[]
    for j,w in enumerate(WEIGHTS):
        space={'criterion':['gini','entropy'],'max_depth':[3,5,8,12,15],
               'min_samples_split':[2,10,20],'min_samples_leaf':[10,25,50,100],
               'ccp_alpha':[0.,.0001,.001]}
        chosen=list(ParameterSampler(space,n_iter=6,random_state=SEED+j))
        if j==0:chosen[0]={'criterion':'gini',**original_params('arbol')}
        assert len({canonical(p) for p in chosen})==6
        for p in chosen:tree.append({**p,'class_weight':w})
    assert {p['criterion'] for p in tree}=={'gini','entropy'}
    return {'arbol':tree,'logistica':logistic}


def protocol():
    from .auditoria import integrity
    inputs=integrity()
    return {'schema_version':1,'architecture':{'principal':'arbol','secondary':'logistica',
            'support':'kmeans','random_forest':'historical only'},'seed':42,'versions':versions(),
            'inputs':inputs,'predictors':{s:predictors(s) for s in ESCENARIOS},
            'outer_folds_sha256':sha(HIST/'pliegues.csv'),'inner_folds':3,
            'candidates':configurations(),'thresholds':THRESHOLDS,
            'acceptance':{'precision_high_min':.60,'macro_f1_loss_max':0.,'recall_high_strict_improvement':True,
                'tolerance':TOL,'comparator':'historical logistic C100/no weights, refitted on same rows',
                'approval_requires':'outer aggregate and fixed validation and full-training feasible selection'},
            'declared_targets':{'macro_f1':.78,'recall_high':.85,'silhouette_gt':.60,
                'provenance':'User declared now; not retroactively attributed to Phase 1'},
            'selection':['recall_High desc','macro_f1 desc','precision_High desc','simplicity asc'],
            'parallelism':{'fits':1,'numerical_threads':1},'budget_hours_approx':2,
            'code_sha256':{f'scripts/{n}':sha(FASE/'scripts'/n) for n in
                ['base.py','metricas.py','umbrales.py','optimizacion.py']},
            'test_policy':'no new inference or optimization on historical test',
            'calibration':'diagnostic only; raw label probability estimates, not clinical risk',
            'no_feasible_inner':'use best argmax macro F1 as diagnostic fallback; flag explicitly'}


def prepare():
    cfg=protocol();ident=hashlib.sha256(canonical(cfg).encode()).hexdigest()[:16]
    d=ART/ident
    if (d/'protocolo.json').exists():assert canonical(read_json(d/'protocolo.json'))==canonical(cfg)
    else:
        write_json(d/'protocolo.json',cfg)
        write_json(d/'criterios_aceptacion.json',{'acceptance':cfg['acceptance'],'declared_targets':cfg['declared_targets']})
    write_json(ART/'experimento_actual.json',{'experiment_id':ident,'protocol_sha256':sha(d/'protocolo.json')})
    for n in ['protocolo','criterios_aceptacion']:
        write_json(FASE/'configuraciones'/f'{n}.json',read_json(d/f'{n}.json'))
    write_json(FASE/'configuraciones/espacios_busqueda.json',cfg['candidates'])
    folds(d)
    return d


def current():
    p=read_json(ART/'experimento_actual.json');d=ART/p['experiment_id']
    assert sha(d/'protocolo.json')==p['protocol_sha256']
    assert canonical(read_json(d/'protocolo.json'))==canonical(protocol()), 'Código o entradas cambiados: crear otra identidad.'
    return d


def folds(d):
    X,y,t=load('train')
    saved=pd.read_csv(HIST/'pliegues.csv',sep=';')
    assert sha(HIST/'pliegues.csv')==read_json(HIST/'pliegues_sha256.json')['sha256']
    assert np.array_equal(saved.train_position,np.arange(len(X)))
    assert np.array_equal(saved[prep.TRAZABILIDAD],t[prep.TRAZABILIDAD])
    assert np.array_equal(saved.label,y)
    outer=[]; records=[]
    for k in range(5):
        a=np.flatnonzero(saved.fold.to_numpy()!=k);b=np.flatnonzero(saved.fold.to_numpy()==k)
        outer.append((a,b))
        inner=list(StratifiedKFold(n_splits=3,shuffle=True,random_state=SEED).split(X.iloc[a],y.iloc[a]))
        for j,(tr,va) in enumerate(inner):
            assert not set(a[tr])&set(a[va]) and not set(a[tr])&set(b)
            for pos in a[va]:records.append({'outer_fold':k,'inner_fold':j,'train_position':int(pos),
                '_row_id':int(t.iloc[pos]._row_id),'Student_ID':int(t.iloc[pos].Student_ID)})
    folder=d/'particiones';folder.mkdir(parents=True,exist_ok=True)
    if not (folder/'pliegues_exteriores.csv').exists():
        (folder/'pliegues_exteriores.csv').write_bytes((HIST/'pliegues.csv').read_bytes())
        write_csv(folder/'pliegues_interiores.csv',pd.DataFrame(records))
        rows=[]
        for j,(_,va) in enumerate(StratifiedKFold(n_splits=3,shuffle=True,random_state=SEED).split(X,y)):
            for pos in va:rows.append({'inner_fold':j,'train_position':int(pos),
                                     '_row_id':int(t.iloc[pos]._row_id),'Student_ID':int(t.iloc[pos].Student_ID)})
        write_csv(folder/'pliegues_interiores_seleccion_final.csv',pd.DataFrame(rows))
        receipt(folder)
    check_receipt(folder)
    return outer


def fast_score(y, p, threshold):
    pred=decide(p,threshold)
    codes={'Low':0,'Medium':1,'High':2}
    yt=np.fromiter((codes[v] for v in np.asarray(y)),dtype=int,count=len(y))
    yp=np.fromiter((codes[v] for v in pred),dtype=int,count=len(pred))
    cm=np.bincount(yt*3+yp,minlength=9).reshape(3,3)
    diag=np.diag(cm);rows=cm.sum(axis=1);cols=cm.sum(axis=0)
    f1=np.divide(2*diag,rows+cols,out=np.zeros(3),where=(rows+cols)>0)
    return {'macro_f1':float(f1.mean()),'accuracy':float(diag.sum()/len(y)),
            'precision_high':float(diag[2]/cols[2]) if cols[2] else 0.,
            'recall_high':float(diag[2]/rows[2]),'fn_high':int(rows[2]-diag[2]),
            'fp_high':int(cols[2]-diag[2])}


def _fit(family,scenario,params,X,y):
    p=pipeline(family,scenario,params)
    start=time.perf_counter()
    with warnings.catch_warnings(),threadpool_limits(limits=1):
        warnings.simplefilter('error',ConvergenceWarning)
        p.fit(X,y)
    ct=p.named_steps['preprocesamiento'].named_steps['columnas']
    if family=='logistica':
        assert ct.named_transformers_['numericas'].named_steps['escalado'].n_samples_seen_==len(X)
        assert np.max(p.named_steps['clasificador'].n_iter_)<5000
    for name,cats in zip(prep.CATEGORICAS,ct.named_transformers_['categoricas'].categories_):
        assert set(cats)==set(X[name])
    return p,time.perf_counter()-start


def inner_predictions(d,scenario,stage,family,index,params,positions):
    folder=d/scenario/stage/'interiores'/family/f'{index:02d}'
    if (folder/'recibo.json').exists():
        check_receipt(folder)
        record=read_json(folder/'ajustes.json')
        assert canonical(record['params'])==canonical(params)
        z=np.load(folder/'probabilidades.npz')
        assert np.array_equal(z['positions'],positions)
        return z['p'],record
    X,y,trace=load('train',scenario);X=X.iloc[positions];y=y.iloc[positions]
    p=np.full((len(X),3),np.nan);logs=[]
    for j,(a,b) in enumerate(StratifiedKFold(n_splits=3,shuffle=True,random_state=SEED).split(X,y)):
        assert not set(X.index[a])&set(X.index[b])
        model,seconds=_fit(family,scenario,params,X.iloc[a],y.iloc[a])
        p[b]=aligned_proba(model,X.iloc[b])
        logs.append({'fold':j,'train_rows':len(a),'validation_rows':len(b),'fit_seconds':seconds,
                     'train_row_id_sha256':hashlib.sha256(X.index[a].to_numpy().tobytes()).hexdigest(),
                     'validation_row_id_sha256':hashlib.sha256(X.index[b].to_numpy().tobytes()).hexdigest(),
                     'overlap':0,'preprocessing_train_only':True})
    assert np.isfinite(p).all()
    folder.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(folder/'probabilidades.npz',positions=positions,p=p)
    record={'family':family,'scenario':scenario,'stage':stage,'params':params,'folds':logs,
            'fits':3,'total_fit_seconds':sum(v['fit_seconds'] for v in logs)}
    write_json(folder/'ajustes.json',record);receipt(folder)
    return p,record


def search(d,scenario,stage,positions):
    out=d/scenario/stage
    if (out/'seleccion_interior.json').exists():
        selected=read_json(out/'seleccion_interior.json')
        assert sha(out/'evaluacion_umbrales.csv')==selected['scores_sha256']
        for family in MODELOS:
            for i,_ in enumerate(read_json(d/'protocolo.json')['candidates'][family]):
                check_receipt(out/'interiores'/family/f'{i:02d}')
        return selected
    cfg=read_json(d/'protocolo.json');X,y,_=load('train',scenario);y=y.iloc[positions]
    refparams=original_params('logistica')
    refindex=next(i for i,p in enumerate(cfg['candidates']['logistica']) if canonical(p)==canonical(refparams))
    refp,_=inner_predictions(d,scenario,stage,'logistica',refindex,refparams,positions)
    ref=fast_score(y,refp,None)
    rows=[];selected={}
    for family in MODELOS:
        familyrows=[]
        for i,params in enumerate(cfg['candidates'][family]):
            probs,log=inner_predictions(d,scenario,stage,family,i,params,positions)
            for threshold in THRESHOLDS:
                score=fast_score(y,probs,threshold)
                feasible=score['precision_high']+TOL>=.60 and score['macro_f1']+TOL>=ref['macro_f1']
                row={'family':family,'scenario':scenario,'stage':stage,'config_index':i,
                    'params':canonical(params),'threshold':'argmax' if threshold is None else str(threshold),
                    'feasible':feasible,**score,'fit_seconds':log['total_fit_seconds']}
                rows.append(row);familyrows.append(row)
        valid=[r for r in familyrows if r['feasible']]
        if valid:
            best=sorted(valid,key=lambda r:(-r['recall_high'],-r['macro_f1'],-r['precision_high'],
                    _complexity(family,json.loads(r['params'])),r['config_index'],r['threshold']!='argmax',r['threshold']))[0]
        else:
            best=sorted([r for r in familyrows if r['threshold']=='argmax'],
                         key=lambda r:(-r['macro_f1'],-r['recall_high'],r['config_index']))[0]
        selected[family]={'params':json.loads(best['params']),
            'threshold':None if best['threshold']=='argmax' else float(best['threshold']),
            'feasible_inner':bool(valid),'scores':best,'config_index':best['config_index']}
        print(f'{scenario}/{stage}/{family}: interno factible={bool(valid)}, R={best["recall_high"]:.4f}, P={best["precision_high"]:.4f}, F1={best["macro_f1"]:.4f}',flush=True)
    write_csv(out/'evaluacion_umbrales.csv',pd.DataFrame(rows))
    selected={'reference_inner':ref,'families':selected,'scores_sha256':sha(out/'evaluacion_umbrales.csv')}
    write_json(out/'seleccion_interior.json',selected)
    return selected


def _complexity(family,p):
    if family=='logistica':return float(p['C'])
    return (p['max_depth'], -p['min_samples_leaf'], -p.get('ccp_alpha',0))


def nested(d=None):
    d=d or current();outer=folds(d)
    if (d/'confirmacion_iniciada.json').exists():
        for s in ESCENARIOS:
            if not (d/s/'metricas_exteriores.json').exists():raise RuntimeError('Confirmación iniciada: no añadir búsquedas.')
    for scenario in ESCENARIOS:
        X,y,t=load('train',scenario)
        for k,(a,b) in enumerate(outer):
            stage=f'exterior_{k}';out=d/scenario/stage
            if (out/'evaluados/recibo.json').exists():check_receipt(out/'evaluados');continue
            print(f'Pliegue exterior {k+1}/5 — {scenario}',flush=True)
            sel=search(d,scenario,stage,a)
            evaldir=out/'evaluados';evaldir.mkdir(parents=True,exist_ok=True)
            summary={}
            for family in ['referencia']+MODELOS:
                setting={'params':original_params('logistica'),'threshold':None} if family=='referencia' else sel['families'][family]
                pipe,seconds=_fit('logistica' if family=='referencia' else family,scenario,setting['params'],X.iloc[a],y.iloc[a])
                model=ModeloConRegla.from_fitted(pipe,setting['threshold'])
                start=time.perf_counter();p=model.predict_proba(X.iloc[b]);pred=decide(p,model.threshold);elapsed=time.perf_counter()-start
                met=evaluate(y.iloc[b],pred,p)
                trainp=model.predict_proba(X.iloc[a]);trainmet=evaluate(y.iloc[a],decide(trainp,model.threshold),trainp)
                write_csv(evaldir/f'{family}_predicciones.csv',predictions(t.iloc[b],y.iloc[b],p,pred))
                joblib.dump(model,evaldir/f'{family}.joblib',compress=3)
                summary[family]={'metrics':met,'train':trainmet,'fit_seconds':seconds,'inference_seconds':elapsed,
                                  'settings':setting,'train_rows':len(a),'validation_rows':len(b)}
            write_json(evaldir/'resultados.json',summary);receipt(evaldir)
        metrics={}
        for family in ['referencia']+MODELOS:
            frames=[];foldrows=[]
            for k,(_,b) in enumerate(outer):
                folder=d/scenario/f'exterior_{k}'/'evaluados';check_receipt(folder)
                frame=pd.read_csv(folder/f'{family}_predicciones.csv',sep=';',float_precision='round_trip');frame['outer_fold']=k
                frame.index=frame._row_id;frames.append(frame)
                foldrows.append(read_json(folder/'resultados.json')[family])
            frame=pd.concat(frames).loc[t._row_id]
            assert np.array_equal(frame.Student_ID,t.Student_ID) and np.array_equal(frame.actual,y)
            p=frame[[f'prob_{c}' for c in CLASES]].to_numpy()
            met=evaluate(y,frame.predicted,p)
            metrics[family]={'metrics':met,'folds':foldrows,
                'macro_f1_fold_std':float(np.std([r['metrics']['macro_f1'] for r in foldrows])),
                'fit_seconds':sum(r['fit_seconds'] for r in foldrows)}
            write_csv(d/scenario/f'{family}_predicciones_exteriores.csv',frame.reset_index(drop=True))
        for family in MODELOS:metrics[family]['acceptance']=acceptable(metrics[family]['metrics'],metrics['referencia']['metrics'])
        write_json(d/scenario/'metricas_exteriores.json',metrics)
    return {s:read_json(d/s/'metricas_exteriores.json') for s in ESCENARIOS}


def freeze(d=None):
    d=d or current();nested(d)
    path=d/'configuraciones_congeladas.json'
    if path.exists():
        assert sha(path)==read_json(d/'recibo_congelacion.json')['sha256'];return read_json(path)
    X,y,t=load('train');settings={}
    for scenario in ESCENARIOS:
        settings[scenario]=search(d,scenario,'seleccion_final',np.arange(len(X)))
    frozen={'experiment_id':d.name,'settings':settings,'protocol_sha256':sha(d/'protocolo.json'),
            'reference':original_params('logistica'),'validation_rows':7500,'test_policy':'blocked'}
    write_json(path,frozen)
    write_json(d/'recibo_congelacion.json',{'sha256':sha(path),'frozen_utc':datetime.now(timezone.utc).isoformat()})
    return frozen


def confirm(d=None):
    d=d or current();frozen=freeze(d)
    if (d/'confirmacion/recibo.json').exists():check_receipt(d/'confirmacion');return read_json(d/'confirmacion/resultados.json')
    if (d/'confirmacion_iniciada.json').exists():raise RuntimeError('Confirmación interrumpida: conservar evidencia y revisar; no repetir selección.')
    assert sha(d/'configuraciones_congeladas.json')==read_json(d/'recibo_congelacion.json')['sha256']
    write_json(d/'confirmacion_iniciada.json',{'frozen_sha256':sha(d/'configuraciones_congeladas.json'),
               'started_utc':datetime.now(timezone.utc).isoformat()})
    out=d/'confirmacion';out.mkdir(exist_ok=True);results={}
    for scenario in ESCENARIOS:
        X,y,t=load('train',scenario);Xv,yv,tv=load('validation',scenario);results[scenario]={}
        for family in ['referencia']+MODELOS:
            setting={'params':original_params('logistica'),'threshold':None,'feasible_inner':True} if family=='referencia' else frozen['settings'][scenario]['families'][family]
            pipe,seconds=_fit('logistica' if family=='referencia' else family,scenario,setting['params'],X,y)
            model=ModeloConRegla.from_fitted(pipe,setting['threshold'])
            start=time.perf_counter();p=model.predict_proba(Xv);pred=decide(p,model.threshold);elapsed=time.perf_counter()-start
            met=evaluate(yv,pred,p);trainp=model.predict_proba(X);trainmet=evaluate(y,decide(trainp,model.threshold),trainp)
            name=f'{scenario}_{family}'
            joblib.dump(model,out/f'{name}.joblib',compress=3)
            write_csv(out/f'{name}_predicciones.csv',predictions(tv,yv,p,pred))
            result={'metrics':met,'train':trainmet,'fit_seconds':seconds,'inference_seconds':elapsed,'settings':setting,
                    'model_sha256':sha(out/f'{name}.joblib')}
            results[scenario][family]=result
        reference=results[scenario]['referencia']['metrics'];outer=read_json(d/scenario/'metricas_exteriores.json')
        for family in MODELOS:
            r=results[scenario][family]
            r['acceptance_validation']=acceptable(r['metrics'],reference)
            r['acceptance_outer']=outer[family]['acceptance']
            r['approved_internal']=(scenario=='principal' and all(r['acceptance_validation'].values())
                and all(r['acceptance_outer'].values()) and r['settings']['feasible_inner'])
            r['targets']={'macro_f1_078':r['metrics']['macro_f1']+TOL>=.78,
                          'recall_high_085':r['metrics']['high']['recall']+TOL>=.85}
    write_json(out/'resultados.json',results);receipt(out)
    return results


def export(d=None):
    d=d or current();results=confirm(d);out=d/'modelos_finales';out.mkdir(exist_ok=True)
    if (out/'recibo.json').exists():check_receipt(out);return read_json(out/'seleccion_final.json')
    records={}
    for family in MODELOS:
        r=results['principal'][family];ok=r['approved_internal']
        verdict='No aprobado'
        if ok:verdict='Aprobado para demostración académica' if all(r['targets'].values()) else 'Aprobado con restricciones'
        record={'role':'principal' if family=='arbol' else 'secundario','verdict':verdict,
                'internal_criteria_met':ok,'declared_targets':r['targets'],
                'external_confirmation':'pending','institutional_use':False,'settings':r['settings'],
                'evaluated_model':f'confirmacion/principal_{family}.joblib',
                'evaluated_model_sha256':r['model_sha256'],'refitted_export':None}
        if ok:
            X,y,_=load('train');Xv,yv,_=load('validation')
            pipe,seconds=_fit(family,'principal',r['settings']['params'],pd.concat([X,Xv]),pd.concat([y,yv]))
            model=ModeloConRegla.from_fitted(pipe,r['settings']['threshold'])
            joblib.dump(model,out/f'{family}_prototipo.joblib',compress=3)
            record.update(refitted_export=f'modelos_finales/{family}_prototipo.joblib',
                          exported_sha256=sha(out/f'{family}_prototipo.joblib'),training_rows=42500,
                          fit_seconds=seconds,scope='Prototipo académico con evaluación interna y confirmación externa pendiente',
                          metrics_for_refitted_model=None)
        records[family]=record
    if not any(r['internal_criteria_met'] for r in records.values()):
        message='Sin mejora aceptable bajo los criterios establecidos.'
    else:message='Aprobación individual interna; confirmación externa independiente pendiente.'
    selection={'experiment_id':d.name,'models':records,'message':message,
               'frozen_sha256':sha(d/'configuraciones_congeladas.json'),
               'validation_receipt_sha256':sha(d/'confirmacion/recibo.json'),'historical_test_reused':False}
    write_json(out/'seleccion_final.json',selection);receipt(out)
    return selection
