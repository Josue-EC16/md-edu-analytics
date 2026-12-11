"""Pruebas dirigidas de datos, pliegues, inferencia y documentación ejecutada."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime
import joblib
import nbformat
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.utils.class_weight import compute_class_weight
from .base import *
from .metricas import evaluate,acceptable
from .umbrales import decide,THRESHOLDS
from . import optimizacion as opt
from .auditoria import integrity


def worker(d):
    confirmed=read_json(d/'confirmacion/resultados.json')
    checked=[]
    for s in ESCENARIOS:
        X,y,t=load('validation',s)
        for family in ['referencia']+MODELOS:
            model=joblib.load(d/'confirmacion'/f'{s}_{family}.joblib')
            p=model.predict_proba(X);pred=model.predict(X)
            saved=pd.read_csv(d/'confirmacion'/f'{s}_{family}_predicciones.csv',sep=';',float_precision='round_trip')
            assert np.array_equal(p,saved[['prob_'+c for c in CLASES]])
            assert np.array_equal(pred,saved.predicted) and np.array_equal(y,saved.actual)
            assert np.array_equal(t[prep.TRAZABILIDAD],saved[prep.TRAZABILIDAD])
            assert canonical(evaluate(y,pred,p))==canonical(confirmed[s][family]['metrics'])
            checked.append(f'{s}/{family}')
    cluster=joblib.load(d/'kmeans/segmentacion_descriptiva.joblib')
    df=pd.read_csv(ROOT/'dataset/ai_student_impact_dataset (1).csv',sep=';',float_precision='round_trip')
    assign=pd.read_csv(d/'kmeans/asignaciones.csv',sep=';')
    assert np.array_equal(cluster['kmeans'].predict(cluster['scaler'].transform(df[cluster['predictors']])),assign.Cluster)
    selected=read_json(d/'modelos_finales/seleccion_final.json')
    finalchecked=[]
    for family,m in selected['models'].items():
        if m['refitted_export']:
            model=joblib.load(d/m['refitted_export']);X,_,_=load('validation')
            assert model.n_features_in_==14 and len(model.predict(X))==7500
            finalchecked.append(family)
    return {'process':'independent','evaluated_classifiers':checked,'predictions':'EXACT',
            'probabilities':'EXACT','metrics':'EXACT','kmeans_assignments':'EXACT',
            'approved_final_exports_checked':finalchecked}


def directed_tests():
    p=np.array([[.3,.3,.4],[.4,.4,.2],[.5,.2,.3]])
    assert decide(p,None).tolist()==['High','Low','Low']
    assert decide(p,.3).tolist()==['High','Low','High']
    assert decide(np.array([[.4,.2,.4]]),None)[0]=='High'
    assert decide(p,.4)[0]=='High'  # igualdad incluida
    y=np.array(CLASES)
    for t in THRESHOLDS:
        pred=decide(p,t);m=evaluate(y,pred,p);fast=opt.fast_score(y,p,t)
        assert abs(m['macro_f1']-fast['macro_f1'])<TOL
        assert m['high']['fn']==fast['fn_high'] and m['high']['fp']==fast['fp_high']
        assert abs(m['high']['precision']-fast['precision_high'])<TOL
    ref={'macro_f1':.539570,'high':{'recall':.47}}
    fail={'macro_f1':.539495,'high':{'recall':.55,'precision':.61}}
    assert not all(acceptable(fail,ref).values())  # el redondeo no convierte pérdida en aprobación
    assert not acceptable({'macro_f1':.54,'high':{'recall':.47,'precision':.6}},ref)['recall_high']
    assert all(acceptable({'macro_f1':.54,'high':{'recall':.48,'precision':.6}},ref).values())
    m=evaluate(CLASES,['Medium']*3)
    assert m['by_class']['High']['precision_undefined'] and m['high']['fn']==1
    try:load('test')
    except ValueError:pass
    else:raise AssertionError('Prueba accesible desde optimización.')
    X,y,_=load('train')
    for s in ESCENARIOS:
        cols=predictors(s)
        for family in MODELOS:
            a=pipeline(family,s);b=pipeline(family,s)
            assert a is not b and a.named_steps['preprocesamiento'] is not b.named_steps['preprocesamiento']
            assert not hasattr(a.named_steps['clasificador'],'classes_')
            pp=clone(a.named_steps['preprocesamiento']);pp.fit(X.iloc[:900][cols])
            ct=pp.named_steps['columnas']
            if family=='logistica':
                num=[c for c in prep.NUMERICAS if c in cols];scale=ct.named_transformers_['numericas'].named_steps['escalado']
                assert scale.n_samples_seen_==900
                assert np.allclose(scale.mean_,X.iloc[:900][num].mean())
            encoder=ct.named_transformers_['categoricas']
            for c,cats in zip(prep.CATEGORICAS,encoder.categories_):assert set(cats)==set(X.iloc[:900][c])
            unknown=X.iloc[900:901][cols].copy()
            unknown[prep.CATEGORICAS]='__control_unknown__'
            transformed=pp.transform(unknown);assert np.isfinite(transformed).all()
            nnum=len([c for c in prep.NUMERICAS if c in cols])
            assert np.count_nonzero(transformed[:,nnum:-1])==0
            assert transformed[0,-1] in [0,1]
    weights=compute_class_weight('balanced',classes=np.array(CLASES),y=y)
    assert np.allclose(weights,[len(y)/(3*y.eq(c).sum()) for c in CLASES])
    for w in opt.WEIGHTS[2:]:assert w['High'] in [2,4] and w['Low']==w['Medium']==1
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp);(folder/'dato').write_text('original');receipt(folder)
        (folder/'dato').write_text('cambio')
        try:check_receipt(folder)
        except AssertionError:pass
        else:raise AssertionError('Recibo aceptó cambio.')
    return {'metrics_and_fast_search':'PASS','threshold_ties_and_boundaries':'PASS','class_order':'PASS',
        'precision_undefined':'PASS','no_rounding_approval':'PASS','test_guard':'PASS',
        'fresh_preprocessors':'PASS','training_only_scaler_categories':'PASS','unknown_and_boolean':'PASS',
        'class_weight_high_and_balanced':'PASS','corrupt_artifact_rejected':'PASS'}


def verify(d=None):
    d=d or opt.current();data=integrity();outer=opt.folds(d);X,y,t=load('train')
    cfg=read_json(d/'protocolo.json');assert len(cfg['candidates']['arbol'])==24 and len(cfg['candidates']['logistica'])==16
    assert all({canonical(p['class_weight']) for p in cfg['candidates'][f]}=={canonical(w) for w in opt.WEIGHTS} for f in MODELOS)
    interior_count=0;fits=0
    from sklearn.model_selection import StratifiedKFold
    for s in ESCENARIOS:
        for stage in [f'exterior_{k}' for k in range(5)]+['seleccion_final']:
            positions=np.arange(len(X)) if stage=='seleccion_final' else outer[int(stage[-1])][0]
            splits=list(StratifiedKFold(n_splits=3,shuffle=True,random_state=42).split(X.iloc[positions],y.iloc[positions]))
            for family in MODELOS:
                for i,params in enumerate(cfg['candidates'][family]):
                    folder=d/s/stage/'interiores'/family/f'{i:02d}';check_receipt(folder)
                    r=read_json(folder/'ajustes.json');assert canonical(r['params'])==canonical(params)
                    z=np.load(folder/'probabilidades.npz');assert np.array_equal(z['positions'],positions)
                    assert z['p'].shape==(len(positions),3) and np.allclose(z['p'].sum(axis=1),1)
                    for log,(a,b) in zip(r['folds'],splits):
                        assert log['train_row_id_sha256']==hashlib.sha256(X.index[positions[a]].to_numpy().tobytes()).hexdigest()
                        assert log['validation_row_id_sha256']==hashlib.sha256(X.index[positions[b]].to_numpy().tobytes()).hexdigest()
                        assert not set(positions[a])&set(positions[b]) and log['overlap']==0
                    fits+=r['fits'];interior_count+=1
        for family in ['referencia']+MODELOS:
            f=pd.read_csv(d/s/f'{family}_predicciones_exteriores.csv',sep=';',float_precision='round_trip')
            assert np.array_equal(f._row_id,t._row_id) and np.array_equal(f.Student_ID,t.Student_ID)
            assert np.array_equal(f.actual,y)
            m=evaluate(y,f.predicted,f[['prob_'+c for c in CLASES]])
            assert canonical(m)==canonical(read_json(d/s/'metricas_exteriores.json')[family]['metrics'])
        for k,(a,b) in enumerate(outer):
            folder=d/s/f'exterior_{k}'/'evaluados';check_receipt(folder)
            for family in ['referencia']+MODELOS:
                model=joblib.load(folder/f'{family}.joblib')
                pred=model.predict(X.iloc[b][predictors(s)])
                f=pd.read_csv(folder/f'{family}_predicciones.csv',sep=';')
                assert np.array_equal(pred,f.predicted)
                if family in ['logistica','referencia']:
                    ct=model.pipeline.named_steps['preprocesamiento'].named_steps['columnas']
                    assert ct.named_transformers_['numericas'].named_steps['escalado'].n_samples_seen_==len(a)
    assert interior_count==2*6*40 and fits==1440
    frozen=read_json(d/'recibo_congelacion.json');started=read_json(d/'confirmacion_iniciada.json')
    assert frozen['sha256']==sha(d/'configuraciones_congeladas.json')==started['frozen_sha256']
    assert datetime.fromisoformat(frozen['frozen_utc'])<=datetime.fromisoformat(started['started_utc'])
    check_receipt(d/'confirmacion');check_receipt(d/'modelos_finales');check_receipt(d/'kmeans');check_receipt(d/'interpretabilidad')
    selections=read_json(d/'modelos_finales/seleccion_final.json');conf=read_json(d/'confirmacion/resultados.json')
    original=pd.read_csv(HIST/'principal/logistica/predicciones_validacion.csv',sep=';',float_precision='round_trip')
    reference=pd.read_csv(d/'confirmacion/principal_referencia_predicciones.csv',sep=';',float_precision='round_trip')
    assert np.array_equal(original._row_id,reference._row_id)
    assert np.array_equal(original.predicted,reference.predicted)
    assert abs(conf['principal']['referencia']['metrics']['macro_f1']-read_json(HIST/'principal/logistica/resultado.json')['validation']['macro_f1'])<TOL
    for family in MODELOS:
        r=conf['principal'][family]
        expected=(all(r['acceptance_outer'].values()) and all(r['acceptance_validation'].values()) and r['settings']['feasible_inner'])
        assert selections['models'][family]['internal_criteria_met']==expected
        assert bool(selections['models'][family]['refitted_export'])==expected
    cp=subprocess.run([sys.executable,'-B','-X','utf8','-m','scripts.verificacion','--worker',d.name],
                       cwd=FASE,capture_output=True,text=True,encoding='utf-8',check=True)
    results={'experiment_id':d.name,'data_integrity':data,'interior_configurations_checkpoints':interior_count,
        'inner_classifier_fits':fits,'outer_classifier_refits':30,'confirmation_refits':6,
        'new_random_forest_fits':0,'frozen_before_confirmation':'PASS','nested_membership_and_coverage':'PASS',
        'criteria_and_exports':'PASS','reference_reproduces_historical_validation':'PASS',
        'independent_reload':json.loads(cp.stdout),'directed_tests':directed_tests(),
        'historical_test_policy':'no new candidate inference on test; integrity and historical diagnosis only'}
    write_json(d/'verificacion.json',results)
    return results


def execute_book(path,cwd,cache):
    from nbclient import NotebookClient
    from jupyter_client import KernelManager
    book=nbformat.read(path,as_version=4)
    for c in book.cells:
        if c.cell_type=='code':c.outputs=[];c.execution_count=None;c.metadata.pop('execution',None)
    km=KernelManager(kernel_name='python3')
    km.kernel_spec.argv=[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'];km.kernel_spec.env={}
    env=dict(os.environ,IPYTHONDIR=str(cache/'ipython'),MPLCONFIGDIR=str(cache/'matplotlib'),
             JUPYTER_RUNTIME_DIR=str(cache/'runtime'),PYTHONDONTWRITEBYTECODE='1')
    env.pop('PYTHONPATH',None)
    client=NotebookClient(book,km=km,timeout=900,allow_errors=False,record_timing=False,
                          resources={'metadata':{'path':str(cwd)}})
    start=time.perf_counter();print('Notebook',path.name,'desde',cwd.relative_to(ROOT),flush=True)
    with client.setup_kernel(cwd=str(cwd),env=env,cleanup_kc=True):client.execute()
    for c in book.cells:
        if c.cell_type=='code':
            outputs=[]
            for o in c.outputs:
                if outputs and o.output_type=='stream' and outputs[-1].output_type=='stream' and o.name==outputs[-1].name:outputs[-1].text+=o.text
                else:outputs.append(o)
            c.outputs=outputs;c.metadata.pop('execution',None)
    nbformat.validate(book);path.write_text(nbformat.writes(book)+'\n',encoding='utf-8',newline='\n')
    return {'notebook':path.relative_to(ROOT).as_posix(),'cwd':cwd.relative_to(ROOT).as_posix(),
            'code_cells':sum(c.cell_type=='code' for c in book.cells),'errors':0,
            'seconds':time.perf_counter()-start,'sha256':sha(path),
            'stderr':[o.text for c in book.cells if c.cell_type=='code' for o in c.outputs if o.output_type=='stream' and o.name=='stderr']}


def notebooks(d=None,desde='raiz'):
    d=d or opt.current();cache=ROOT/'.cache/fase5_notebooks';cache.mkdir(parents=True,exist_ok=True)
    cwd=ROOT if desde=='raiz' else FASE
    records=[execute_book(p,cwd,cache) for p in sorted(FASE.glob('*.ipynb'))]
    assert len(records)==5
    write_json(d/f'ejecucion_notebooks_{desde}.json',records)
    return records


def manifest(d=None):
    d=d or opt.current()
    for p in FASE.glob('*.ipynb'):
        b=nbformat.read(p,as_version=4);c=[c for c in b.cells if c.cell_type=='code']
        assert [x.execution_count for x in c]==list(range(1,len(c)+1))
        assert not any(o.output_type=='error' for x in c for o in x.outputs)
    paths=list(d.rglob('*'))+list((FASE/'figuras'/d.name).glob('*.png'))
    paths+=list((FASE/'scripts').glob('*.py'))+list((FASE/'configuraciones').glob('*.json'))
    paths+=list((FASE/'informes').glob('*.md'))+list(FASE.glob('*.ipynb'))
    paths+=[FASE/'README.md',FASE/'INFORME_FINAL_FASE_5.md',ROOT/'tools/ejecutar_evaluacion.py',ROOT/'tools/crear_notebooks_evaluacion.py']
    paths+=[ROOT/'README.md',ROOT/'docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md',
            ROOT/'docs/ENTORNO_PROYECTO.md',ROOT/'docs/PROCEDENCIA_DATASET.md',
            ROOT/'docs/notebook_eduanalytics_md.ipynb',ROOT/'.gitattributes']
    info={str(p.relative_to(ROOT).as_posix()):{'sha256':sha(p),'bytes':p.stat().st_size}
          for p in sorted(set(paths)) if p.is_file() and p.name!='manifiesto.json'}
    m={'schema_version':1,'experiment_id':d.name,'artifacts':info,'protocol_sha256':sha(d/'protocolo.json'),
       'historical_manifests_unchanged':{'phase3':sha(PREP/'manifest.json'),'phase4':sha(HIST/'manifest.json')},
       'no_self_reference':True,'results_metadata_separated':'timings and dates are operational, scores and predictions reproducible',
       'external_confirmation':'pending','institutional_approved':False,'notebook_execution':'five notebooks, clean kernels'}
    write_json(d/'manifiesto.json',m)
    for rel,x in info.items():assert sha(ROOT/rel)==x['sha256']
    return m


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--worker',required=True);args=p.parse_args()
    print(json.dumps(worker(ART/args.worker),ensure_ascii=False))
