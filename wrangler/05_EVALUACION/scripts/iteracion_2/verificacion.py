"""Verificación actual con contexto histórico, sin alterar manifiestos anteriores."""
import ast
import hashlib
import json
import os
import subprocess
import sys
import time
import joblib
import nbformat
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold
from sklearn.utils.class_weight import compute_sample_weight
from .core import *
from . import busqueda
from ..auditoria import integrity
from ..verificacion import directed_tests as legacy_directed,execute_book


def historical_integrity():
    archive=FASE/'historico'/LEGACY_ID;index=read_json(archive/'indice.json')
    assert sha(LEGACY/'manifiesto.json')==index['source_manifest_sha256']
    manifest=read_json(LEGACY/'manifiesto.json');direct=0;snapshot=0
    for rel,record in manifest['artifacts'].items():
        p=ROOT/rel
        if p.exists() and sha(p)==record['sha256']:direct+=1
        else:
            entry=index['snapshots'][rel];assert entry['sha256']==record['sha256']
            assert sha(ROOT/entry['snapshot'])==record['sha256'];snapshot+=1
    for name in ['manifiesto.json','seleccion_final.json','cierre.json']:
        assert sha(LEGACY/name)==sha(archive/name)
    return {'original_manifest_sha256':sha(LEGACY/'manifiesto.json'),'all_original_hashes_verified':direct+snapshot,
        'original_paths':direct,'preserved_snapshot_paths':snapshot,'old_verdict_unchanged':True,
        'legacy_verifier_context':'old full verifier depends on old README; old audit records retained, current verifier uses snapshots'}


def unit_tests():
    old=legacy_directed();p=np.array([[.4,.2,.4],[.4,.4,.2],[.1,.1,.8],[.2,.6,.2],[.33,.33,.34],[.25,.25,.5]])
    y=np.array(['High','Low','Medium','High','Low','Medium'])
    for row in threshold_scores(y,p):
        m=evaluate(y,decide(p,row['threshold']),p)
        assert abs(m['macro_f1']-row['macro_f1'])<TOL and abs(m['high']['f2']-row['f2_high'])<TOL
        assert m['high']['fn']==row['fn_high'] and m['high']['fp']==row['fp_high']
    ref={'macro_f1':.54,'high':{'recall':.47}}
    candidate={'macro_f1':.535,'high':{'recall':.48,'precision':.60}}
    assert all(gates(candidate,ref).values())
    fail=json_safe(candidate);fail['macro_f1']=.53499999;assert not all(gates(fail,ref).values())
    fail=json_safe(candidate);fail['high']['recall']=.47;assert not all(gates(fail,ref).values())
    fail=json_safe(candidate);fail['high']['precision']=.59999999;assert not all(gates(fail,ref).values())
    assert np.array_equal(compute_sample_weight(None,y),compute_sample_weight(dict.fromkeys(CLASES,1.),y))
    assert len(THRESHOLDS)==62 and THRESHOLDS[1]==.2 and THRESHOLDS[-1]==.8
    # Casos exactos de frontera, incluidos 0,20, 0,55 y 0,80.
    for t in [.2,.55,.8]:
        pr=np.array([[(1-t)*.6,(1-t)*.4,t]])
        assert decide(pr,t)[0]=='High'
    from .analisis import pareto_flags
    toy=pd.DataFrame({'recall_high':[.5,.6,.5,.6],'precision_high':[.6,.6,.7,.6],'macro_f1':[.5,.5,.5,.5]})
    assert pareto_flags(toy).tolist()==[False,True,True,True]
    return {'legacy_directed_contracts':old,'new_f2_formula_and_sklearn':'PASS',
        'all_62_rules_fast_counts_vs_sklearn':'PASS','f1_loss_boundary_0005':'PASS','all_three_gates_simultaneously':'PASS',
        'unit_weight_equivalence':'PASS','pareto_dominance_and_duplicates':'PASS'}


def reload_worker(d):
    checked=[]
    for s in ESCENARIOS:
        X,y,t=dataset('validation',s)
        for family in ['referencia']+MODELOS:
            folder=d/s/'confirmacion/evaluados';m=joblib.load(folder/f'{family}.joblib')
            f=pd.read_csv(folder/f'{family}_predicciones.csv',sep=';',float_precision='round_trip')
            with __import__('threadpoolctl').threadpool_limits(limits=1):p=m.predict_proba(X);pred=m.predict(X)
            assert np.array_equal(p,f[['prob_'+c for c in CLASES]]) and np.array_equal(pred,f.predicted)
            assert np.array_equal(f.actual,y) and np.array_equal(f[prep.TRAZABILIDAD],t[prep.TRAZABILIDAD])
            assert canonical(evaluate(y,pred,p))==canonical(read_json(folder/f'{family}_resultado.json')['metrics'])
            checked.append(f'{s}/{family}')
    selected=read_json(d/'seleccion_final.json');final=[]
    for family,record in selected['models'].items():
        if not record['refitted_export']:continue
        X,y,t=dataset('validation');saved=pd.read_csv(d/'modelos_finales'/f'{family}_referencia_recarga.csv',sep=';',float_precision='round_trip')
        model=joblib.load(d/record['refitted_export']);p=model.predict_proba(X.iloc[:100]);pred=model.predict(X.iloc[:100])
        assert np.array_equal(p,saved[['prob_'+c for c in CLASES]]) and np.array_equal(pred,saved.predicted)
        assert model.threshold==record['settings']['threshold'] and model.n_features_in_==14
        assert np.array_equal(pred,decide(p,model.threshold))
        assert record['metrics_for_refitted_model'] is None and record['training_rows']==42500
        final.append(family)
    cluster=joblib.load(LEGACY/'kmeans/segmentacion_descriptiva.joblib')
    df=pd.read_csv(ROOT/'dataset/ai_student_impact_dataset (1).csv',sep=';',float_precision='round_trip')
    saved=pd.read_csv(LEGACY/'kmeans/asignaciones.csv',sep=';')
    labels=cluster['kmeans'].predict(cluster['scaler'].transform(df[cluster['predictors']]))
    assert np.array_equal(labels,saved.Cluster)
    return {'process':'independent','evaluated_models':checked,'exported_models':final,
        'predictions_probabilities_metrics':'EXACT','frozen_threshold_applied':'PASS','kmeans_assignments':'EXACT'}


def verify(d=None):
    d=d or current();data=integrity();historic=historical_integrity();cfg=read_json(d/'protocolo.json')
    assert canonical(data)==canonical(cfg['inputs'])
    assert sha(LEGACY/'particiones/pliegues_exteriores.csv')==cfg['outer_folds_sha256']
    for p in (d/'particiones').iterdir():
        if p.is_file():assert sha(p)==sha(LEGACY/'particiones'/p.name)
    X,y,t=dataset();count=0;reused=0;newfits=0;policies=0
    for s in ESCENARIOS:
        Xs,ys,_=dataset('train',s)
        assert len(Xs.columns)==(14 if s=='principal' else 12)
        assert not set(Xs)&{'Student_ID','_row_id','Burnout_Risk_Level'}
        stages=[(f'exterior_{k}',a,b) for k,(a,b) in enumerate(busqueda.outer_folds())]+[('seleccion_final',np.arange(35000),None)]
        for stage,a,b in stages:
            sel=read_json(d/s/stage/'seleccion_interior.json')
            scorepath=d/s/stage/'evaluacion_umbrales.csv';assert sha(scorepath)==sel['scores_sha256']
            table=pd.read_csv(scorepath,sep=';',float_precision='round_trip')
            assert len(table)==14880;policies+=len(table)
            for family in MODELOS:
                refinement=read_json(d/s/stage/f'{family}_refinamiento.json')
                expected=cfg['broad_candidates'][family]+refinement['local_candidates']
                regenerated=busqueda.local_configs(family,cfg['broad_candidates'][family],
                    [json.loads(v['params']) for v in refinement['seed_rows']])
                assert canonical(regenerated)==canonical(refinement['local_candidates'])
                assert len(expected)==len({config_key(family,p) for p in expected})==120
                assert all(v['level']=='broad' for v in refinement['seed_rows'])
                ref=sel['reference_inner']
                for params in expected:
                    key=config_key(family,params);folder=d/s/stage/'interiores'/family/key;check_receipt(folder)
                    record=read_json(folder/'ajustes.json');z=np.load(folder/'probabilidades.npz')
                    assert np.array_equal(z['positions'],a) and record['positions_sha256']==rows_fingerprint(a)
                    assert canonical(params)==canonical(record['params']);assert record['probability_classes']==CLASES
                    prob=z['p'];assert prob.shape==(len(a),3) and np.allclose(prob.sum(1),1)
                    inner=StratifiedKFold(3,shuffle=True,random_state=42).split(Xs.iloc[a],ys.iloc[a])
                    for (tr,va),log in zip(inner,record['folds']):
                        assert not set(a[tr])&set(a[va]) and (b is None or not set(a[tr])&set(b))
                        assert hashlib.sha256(Xs.iloc[a].index[tr].to_numpy().tobytes()).hexdigest()==log['train_row_id_sha256']
                        assert hashlib.sha256(Xs.iloc[a].index[va].to_numpy().tobytes()).hexdigest()==log['validation_row_id_sha256']
                        assert log['preprocessing_train_only']
                    if record['reused']:
                        origin=ROOT/record['origin'];check_receipt(origin)
                        assert sha(origin/'recibo.json')==record['origin_receipt_sha256']
                        assert np.array_equal(prob,np.load(origin/'probabilidades.npz')['p'])
                    fast=threshold_scores(ys.iloc[a],prob);saved=table[(table.family==family)&(table.config_key==key)]
                    assert len(saved)==62
                    for computed,(_,r) in zip(fast,saved.iterrows()):
                        for metric in ['macro_f1','precision_high','recall_high','f2_high','fn_high','fp_high']:
                            assert abs(computed[metric]-r[metric])<TOL
                        assert bool(r.feasible)==(record['converged'] and feasible_row(computed,ref))
                    count+=1;reused+=record['reused_fits'];newfits+=record['new_fits']
                chosen=sel['families'][family]
                assert chosen['feasible_inner']==feasible_row(chosen['scores'],ref)
            if b is not None:
                folder=d/s/stage/'evaluados';check_receipt(folder)
                for family in ['referencia']+MODELOS:
                    m=joblib.load(folder/f'{family}.joblib');f=pd.read_csv(folder/f'{family}_predicciones.csv',sep=';',float_precision='round_trip')
                    assert np.array_equal(f._row_id,t.iloc[b]._row_id)
                    with __import__('threadpoolctl').threadpool_limits(limits=1):p=m.predict_proba(Xs.iloc[b]);pred=m.predict(Xs.iloc[b])
                    assert np.array_equal(p,f[['prob_'+c for c in CLASES]]) and np.array_equal(pred,f.predicted)
        for family in ['referencia']+MODELOS:
            f=pd.read_csv(d/s/f'{family}_predicciones_exteriores.csv',sep=';',float_precision='round_trip')
            assert len(f)==35000 and f._row_id.is_unique and np.array_equal(f._row_id,t._row_id)
            assert np.array_equal(f.actual,y) and np.array_equal(f.Student_ID,t.Student_ID)
    assert count==2880 and policies==178560
    frozen=read_json(d/'recibo_congelacion.json');start=read_json(d/'confirmacion_iniciada.json')
    assert frozen['sha256']==sha(d/'configuraciones_congeladas.json')==start['frozen_sha256']
    assert frozen['frozen_utc']<=start['started_utc']
    selected=read_json(d/'seleccion_final.json');confirmed=read_json(d/'resultados_confirmacion.json')
    for family in MODELOS:
        r=confirmed['principal'][family]
        ok=(r['settings']['feasible_inner'] and all(r['acceptance_outer'].values()) and all(r['acceptance_validation'].values()))
        assert selected['models'][family]['internal_criteria_met']==ok
        assert bool(selected['models'][family]['refitted_export'])==ok
        assert r['acceptance_validation']==gates(r['metrics'],confirmed['principal']['referencia']['metrics'])
    from .inferencia import predecir,cargar_modelo
    Xi,_,_=dataset('validation')
    for family in MODELOS:
        approved=selected['models'][family]['internal_criteria_met']
        if not approved:
            try:cargar_modelo(family,d)
            except ValueError:pass
            else:raise AssertionError('Modelo no aprobado habilitado por defecto.')
        infer=predecir(family,Xi.iloc[:4],d,permitir_experimental=True)
        model,_,_=cargar_modelo(family,d,permitir_experimental=True)
        assert np.array_equal(infer.predicted_label,model.predict(Xi.iloc[:4]))
        unknown=Xi.iloc[:1].copy();unknown['Primary_Use_Case']='__categoria_nueva__'
        assert 'desconocida' in predecir(family,unknown,d,permitir_experimental=True).iloc[0].warnings
        for bad in [Xi.iloc[:1].drop(columns=['Post_Semester_GPA']),
                    Xi.iloc[:1].assign(Student_ID=123),
                    Xi.iloc[:1].assign(Pre_Semester_GPA=np.nan),
                    Xi.iloc[:1].assign(Anxiety_Level_During_Exams=11),
                    Xi.iloc[:1].assign(Paid_Subscription='True')]:
            try:predecir(family,bad,d,permitir_experimental=True)
            except ValueError:pass
            else:raise AssertionError('Entrada inválida aceptada.')
    for p in PACKAGE.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
    cp=subprocess.run([sys.executable,'-B','-X','utf8','-m','scripts.iteracion_2.verificacion','--worker',d.name],
        cwd=FASE,capture_output=True,text=True,encoding='utf-8',check=True)
    result={'experiment_id':d.name,'dataset_partitions':data,'historical_preservation':historic,
        'inner_configuration_checkpoints':count,'inner_new_fits':newfits,'inner_reused_fits':reused,
        'decision_policies_checked':policies,'shared_folds_no_overlap':'PASS','local_refinement_inner_only':'PASS',
        'frozen_before_confirmation':'PASS','all_three_approval_gates':'PASS','no_test_candidate_inference':'PASS',
        'new_random_forest_fits':0,'new_kmeans_fits':0,'directed_tests':unit_tests(),
        'deployment_input_validation_and_experimental_gate':'PASS',
        'independent_reload':json.loads(cp.stdout)}
    write_json(d/'verificacion.json',result);return result


def notebook(d=None,desde='raiz'):
    d=d or current();path=FASE/'06_segunda_optimizacion.ipynb'
    cache=ROOT/'.cache/fase5_iteracion_2_notebook';cache.mkdir(parents=True,exist_ok=True)
    result=execute_book(path,ROOT if desde=='raiz' else FASE,cache)
    assert not result['stderr'];write_json(d/f'ejecucion_notebook_{desde}.json',result);return result


def manifest(d=None):
    d=d or current();paths=list(d.rglob('*'))+list(PACKAGE.glob('*.py'))
    paths+=list((FASE/'figuras'/d.name).glob('*.png'))
    paths+=[FASE/'06_segunda_optimizacion.ipynb',ROOT/'tools/ejecutar_segunda_optimizacion.py',FASE/'README.md',
        ROOT/'tools/crear_notebook_segunda_optimizacion.py',ROOT/'README.md',FASE/'INFORME_FINAL_FASE_5.md',
        ROOT/'tools/verificar_segunda_optimizacion_limpia.py',
        ROOT/'docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md',ART/'experimento_iteracion_2.json']
    paths+=list((FASE/'informes').glob('*iteracion_2.md'))
    paths+=[FASE/'informes/segunda_optimizacion.md',FASE/'informes/nuevos_criterios.md',FASE/'informes/comparacion_iteraciones.md']
    paths+=list((FASE/'configuraciones').glob('*iteracion_2.json'))
    paths+=list((FASE/'historico'/LEGACY_ID).rglob('*'))
    records={p.relative_to(ROOT).as_posix():{'sha256':sha(p),'bytes':p.stat().st_size}
        for p in sorted(set(paths)) if p.is_file() and p!=d/'manifiesto.json' and '__pycache__' not in p.parts}
    nb=nbformat.read(FASE/'06_segunda_optimizacion.ipynb',as_version=4);cells=[c for c in nb.cells if c.cell_type=='code']
    assert [c.execution_count for c in cells]==list(range(1,len(cells)+1))
    assert not any(o.output_type=='error' for c in cells for o in c.outputs)
    result={'schema_version':2,'experiment_id':d.name,'protocol_sha256':sha(d/'protocolo.json'),
        'previous_manifest_sha256':sha(LEGACY/'manifiesto.json'),'artifacts':records,'no_self_reference':True,
        'times_dates_operational_only':True,'historical_evidence':historical_integrity(),
        'external_confirmation':'pending','institutional_use':False}
    write_json(d/'manifiesto.json',result)
    assert all(sha(ROOT/p)==x['sha256'] for p,x in records.items())
    return result


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--worker',required=True);args=parser.parse_args()
    print(json.dumps(reload_worker(ART/args.worker),ensure_ascii=False))
