"""Contratos congelables, métricas por conteos y configuración de la iteración 2."""
from decimal import Decimal
from functools import lru_cache
import hashlib
import itertools
import shutil
import numpy as np
import pandas as pd
from sklearn.metrics import fbeta_score
from sklearn.utils.class_weight import compute_sample_weight
from ..base import *
from ..metricas import evaluate as legacy_evaluate
from ..umbrales import decide, ModeloConRegla

LEGACY_ID = '4eed4b60785c35d4'
LEGACY = ART / LEGACY_ID
PACKAGE = Path(__file__).resolve().parent
THRESHOLDS = [None] + [float(Decimal(i)/Decimal(100)) for i in range(20,81)]
WEIGHT_VALUES = [None,'balanced',1.25,1.5,1.75,2.,2.25,2.5,3.,4.]
C_VALUES = [.001,.01,.05,.1,.25,.5,.75,1.,1.5,2.,5.,10.,50.,100.]
TREE_VALUES = {'criterion':['gini','entropy'],'max_depth':[3,4,5,6,7,8,10,12,15],
    'min_samples_split':[2,5,10,20,50],'min_samples_leaf':[5,10,15,25,50,75,100],
    'ccp_alpha':[0.,.00001,.00005,.0001,.0005,.001],'max_features':[None,'sqrt']}
DELTA = .005
MIN_PRECISION = .60


def weight(w):
    return w if w is None or isinstance(w,str) else {'Low':1.,'Medium':1.,'High':float(w)}


def normalize(family, params):
    p=dict(params)
    if family=='arbol':
        p.setdefault('criterion','gini');p.setdefault('max_features',None)
    w=p.get('class_weight')
    if isinstance(w,dict):
        if set(w)==set(CLASES) and all(float(w[c])==1. for c in CLASES):p['class_weight']=None
        else:p['class_weight']={c:float(w[c]) for c in CLASES}
    if family=='logistica':p['C']=float(p['C'])
    return json_safe(p)


def json_safe(x):
    import json
    return json.loads(canonical(x))


def config_key(family,p):
    return hashlib.sha256(canonical(normalize(family,p)).encode()).hexdigest()[:20]


def weight_index(p):
    w=p.get('class_weight')
    v=w['High'] if isinstance(w,dict) else w
    return WEIGHT_VALUES.index(v)


def broad_configs():
    old=read_json(LEGACY/'protocolo.json')['candidates'];trees=[]
    def add(p):
        p=normalize('arbol',p)
        if canonical(p) not in {canonical(q) for q in trees}:trees.append(p)
    for p in old['arbol']:add(p)
    anchors=[{'criterion':'gini',**original_params('arbol'),'max_features':None},
        {'criterion':'entropy','max_depth':5,'min_samples_leaf':25,'min_samples_split':10,
         'ccp_alpha':.0001,'max_features':None}]
    for anchor in anchors:
        for w in WEIGHT_VALUES:add({**anchor,'class_weight':weight(w)})
    for j,w in enumerate(WEIGHT_VALUES):
        rng=np.random.RandomState(42+j)
        while sum(weight_index(p)==j for p in trees)<8:
            p={k:v[int(rng.randint(len(v)))] for k,v in TREE_VALUES.items()}
            p['max_depth']=int(rng.choice([3,4,4,5,5,5,6,6,7,7,8,10,12,15]))
            add({**p,'class_weight':weight(w)})
    cs=[.001,.01,.1,.5,1.,2.,10.,100.]
    logs=[normalize('logistica',{'C':c,'class_weight':weight(w)}) for c in cs for w in WEIGHT_VALUES]
    assert len(trees)==len(logs)==80
    assert all(sum(weight_index(p)==j for p in trees)==8 for j in range(10))
    for f,rows in [('arbol',trees),('logistica',logs)]:
        assert len({config_key(f,p) for p in rows})==80
        assert all(config_key(f,p) in {config_key(f,q) for q in rows} for p in old[f])
    return {'arbol':trees,'logistica':logs}


def all_candidates(family):
    if family=='logistica':
        return [normalize(family,{'C':c,'class_weight':weight(w)}) for c in C_VALUES for w in WEIGHT_VALUES]
    keys=list(TREE_VALUES)
    return [normalize(family,{**dict(zip(keys,values)),'class_weight':weight(w)})
        for values in itertools.product(*(TREE_VALUES[k] for k in keys)) for w in WEIGHT_VALUES]


def distance(family,a,b):
    ja,jb=weight_index(a),weight_index(b)
    dist=(0 if ja==jb else 1 if 1 in [ja,jb] else abs(([0]+list(range(2,10))).index(ja)-([0]+list(range(2,10))).index(jb)))
    if family=='logistica':return dist+abs(C_VALUES.index(a['C'])-C_VALUES.index(b['C']))
    for k,values in TREE_VALUES.items():
        dist+= (int(a[k]!=b[k]) if k in ['criterion','max_features'] else abs(values.index(a[k])-values.index(b[k])))
    return dist


@lru_cache(maxsize=4)
def dataset(name='train', scenario='principal'):
    return load(name,scenario)


def rows_fingerprint(positions):
    X,_,trace=dataset()
    return hashlib.sha256(trace.iloc[positions][prep.TRAZABILIDAD].to_numpy(dtype=np.int64).tobytes()).hexdigest()


def gates(m,ref):
    return {'macro_f1':m['macro_f1']+TOL>=ref['macro_f1']-DELTA,
            'precision_high':m['high']['precision']+TOL>=MIN_PRECISION,
            'recall_high':m['high']['recall']>ref['high']['recall']+TOL}


def score_cm(cm):
    cm=np.asarray(cm,dtype=np.int64);diag=np.diag(cm);rows=cm.sum(1);cols=cm.sum(0)
    precision=np.divide(diag,cols,out=np.zeros(3),where=cols>0)
    recall=np.divide(diag,rows,out=np.zeros(3),where=rows>0)
    f1=np.divide(2*diag,rows+cols,out=np.zeros(3),where=(rows+cols)>0)
    p,r=precision[2],recall[2]
    return {'macro_f1':float(f1.mean()),'accuracy':float(diag.sum()/cm.sum()),
        'precision_high':float(p),'recall_high':float(r),'f2_high':float(5*p*r/(4*p+r)) if 4*p+r else 0.,
        'fn_high':int(rows[2]-diag[2]),'fp_high':int(cols[2]-diag[2]),
        **{f'{k}_{c.lower()}':float(values[i]) for k,values in [('precision',precision),('recall',recall),('f1',f1)]
           for i,c in enumerate(CLASES)}}


def threshold_scores(y, probabilities):
    """61 cortes exactos mediante searchsorted por cada una de las seis celdas Low/Medium."""
    p=np.asarray(probabilities);y=np.asarray(y)
    assert p.shape==(len(y),3) and np.isfinite(p).all() and np.allclose(p.sum(1),1)
    codes=np.array([CLASES.index(v) for v in y]);other=p[:,:2].argmax(1)
    cells={(a,b):np.sort(p[(codes==a)&(other==b),2]) for a in range(3) for b in range(2)}
    pred=decide(p,None);pc=np.array([CLASES.index(v) for v in pred])
    mats=[np.bincount(codes*3+pc,minlength=9).reshape(3,3)]
    matrices=np.zeros((61,3,3),dtype=np.int64)
    for (a,b),values in cells.items():
        low=np.searchsorted(values,THRESHOLDS[1:],side='left')
        matrices[:,a,b]=low;matrices[:,a,2]+=len(values)-low
    mats.extend(matrices)
    return [{'threshold':t,**score_cm(cm)} for t,cm in zip(THRESHOLDS,mats)]


def evaluate(y,pred,p=None):
    result=legacy_evaluate(y,pred,p)
    f2=float(fbeta_score(np.asarray(y)=='High',np.asarray(pred)=='High',beta=2,zero_division=0))
    ph,rh=result['high']['precision'],result['high']['recall']
    assert abs(f2-(5*ph*rh/(4*ph+rh) if 4*ph+rh else 0))<TOL
    result['high']['f2']=f2
    if p is not None:
        ece={}
        for i,c in enumerate(CLASES):
            bins=np.minimum((np.asarray(p)[:,i]*10).astype(int),9);truth=np.asarray(y)==c
            ece[c]=float(sum(np.sum(bins==j)/len(y)*abs(np.mean(truth[bins==j])-np.mean(p[bins==j,i]))
                for j in range(10) if np.any(bins==j)))
        result['ece_by_class']=ece
        result['ece_macro']=float(np.mean(list(ece.values())))
    return result


def feasible_row(row,ref):
    return (row['macro_f1']+TOL>=ref['macro_f1']-DELTA and
        row['precision_high']+TOL>=MIN_PRECISION and row['recall_high']>ref['recall_high']+TOL)


def ranked(rows, fallback=False, limit=4):
    metrics=['macro_f1','recall_high','f2_high','precision_high'] if fallback else ['recall_high','f2_high','macro_f1','precision_high']
    remaining=list(rows);ordered=[]
    while remaining and len(ordered)<limit:
        ties=remaining
        for k in metrics:
            best=max(v[k] for v in ties);ties=[v for v in ties if v[k]>=best-TOL]
        best=min(ties,key=lambda r:(tuple(r.get('complexity',[0])),r['config_key'],r['threshold'] is not None,
                                   r['threshold'] if r['threshold'] is not None else -1))
        ordered.append(best);remaining=[r for r in remaining if r is not best]
    return ordered


def protocol():
    prior=read_json(LEGACY/'protocolo.json')
    assert versions()['Python']=='3.10.6' and versions()['scikit-learn']=='1.7.2'
    assert versions()==prior['versions'],'Entorno distinto al de los checkpoints reutilizables.'
    for rel,digest in prior['code_sha256'].items():assert sha(FASE/rel)==digest
    return {'schema_version':2,'iteration':2,'previous_experiment':LEGACY_ID,
        'previous_manifest_sha256':sha(LEGACY/'manifiesto.json'),'inputs':prior['inputs'],
        'versions':versions(),'seed':42,'predictors':prior['predictors'],
        'outer_folds_sha256':prior['outer_folds_sha256'],'inner_folds':3,
        'acceptance':{'macro_f1_loss_max':DELTA,'precision_high_min':MIN_PRECISION,
            'recall_high_strict_improvement':True,'tolerance':TOL,
            'requires':['full-training feasible inner selection','aggregate outer OOF','fixed historical validation']},
        'selection':['recall_high','f2_high','macro_f1','precision_high','complexity'],
        'fallback':'best argmax macro F1, recall, F2, precision, complexity; never approved',
        'thresholds':THRESHOLDS,'weights':WEIGHT_VALUES,'weight_one_alias':'None; identical sample weights',
        'broad_candidates':broad_configs(),'tree_values':TREE_VALUES,'logistic_C_values':C_VALUES,
        'search':{'broad':80,'local':40,'maximum_per_family_selection':120,
            'local_seeds':4,'local_rule':'minimum adjacent-grid distance to four interior-ranked distinct seeds; canonical ties',
            'budget_hours_guide':2,'hard_time_stop':False,'complete_frozen_protocol_if_over_two_hours':True,
            'parallel_fits':1,'numerical_threads':1},
        'reference':{'family':'logistica','params':original_params('logistica'),'threshold':None},
        'aspirational_targets':prior['declared_targets'],
        'exploratory_change':'New tolerance after seeing iteration 1; old verdict unchanged',
        'test_policy':'no new candidate inference on historical test',
        'calibration':'diagnostic only; ten equal-width bins; no recalibration experiment',
        'training_code_sha256':{p.name:sha(p) for p in [PACKAGE/'core.py',PACKAGE/'busqueda.py']},
        'legacy_training_sha256':prior['code_sha256']}


def preserve():
    archive=FASE/'historico'/LEGACY_ID
    old=read_json(LEGACY/'manifiesto.json');mapping={}
    for rel,record in old['artifacts'].items():
        src=ROOT/rel
        assert sha(src)==record['sha256'],f'Primera iteración alterada antes de preservar: {rel}'
        if src.is_relative_to(LEGACY):continue
        dst=archive/rel
        if dst.exists():assert sha(dst)==record['sha256']
        else:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
        mapping[rel]={'snapshot':dst.relative_to(ROOT).as_posix(),'sha256':record['sha256']}
    for name in ['manifiesto.json','seleccion_final.json','cierre.json']:
        dst=archive/name
        if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(LEGACY/name,dst)
        assert sha(dst)==sha(LEGACY/name)
    write_json(archive/'indice.json',{'experiment_id':LEGACY_ID,'source_manifest_sha256':sha(LEGACY/'manifiesto.json'),
        'snapshots':mapping,'unchanged_artifacts_folder':LEGACY.relative_to(ROOT).as_posix()})
    return archive


def prepare():
    pointer=ART/'experimento_iteracion_2.json'
    if pointer.exists():return current()
    from ..auditoria import integrity
    assert canonical(integrity())==canonical(read_json(LEGACY/'protocolo.json')['inputs'])
    preserve();cfg=protocol();ident=hashlib.sha256(canonical(cfg).encode()).hexdigest()[:16]
    assert ident!=LEGACY_ID;d=ART/ident
    write_json(d/'protocolo.json',cfg)
    write_json(d/'criterios_aceptacion.json',cfg['acceptance'])
    write_json(d/'espacios_busqueda.json',{k:cfg[k] for k in ['broad_candidates','tree_values','logistic_C_values','search','weights','thresholds']})
    for name,src in [('protocolo_iteracion_2','protocolo'),('criterios_iteracion_2','criterios_aceptacion'),('espacios_busqueda_iteracion_2','espacios_busqueda')]:
        write_json(FASE/'configuraciones'/f'{name}.json',read_json(d/f'{src}.json'))
    (d/'particiones').mkdir(parents=True,exist_ok=True)
    for p in (LEGACY/'particiones').iterdir():
        if p.is_file():shutil.copyfile(p,d/'particiones'/p.name)
    check_receipt(d/'particiones')
    write_json(pointer,{'experiment_id':ident,'protocol_sha256':sha(d/'protocolo.json')})
    return d


def current():
    pointer=read_json(ART/'experimento_iteracion_2.json');d=ART/pointer['experiment_id']
    assert sha(d/'protocolo.json')==pointer['protocol_sha256']
    assert canonical(read_json(d/'protocolo.json'))==canonical(protocol()),'Cambió el protocolo/código: requiere nueva identidad experimental.'
    return d
