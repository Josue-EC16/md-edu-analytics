from pathlib import Path
import hashlib
import importlib.util
import importlib.metadata as metadata
import json
import platform
import time
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

FASE = Path(__file__).resolve().parents[1]
ROOT = FASE.parents[1]
PREP = ROOT / 'wrangler/03_PREPARACION_DATOS/artefactos'
HIST = ROOT / 'wrangler/04_MODELADO/artefactos/3db94eb69df3c875'
ART = FASE / 'artefactos'
spec = importlib.util.spec_from_file_location('preparacion_verificada', PREP/'preprocesamiento.py')
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)
CLASES = ['Low', 'Medium', 'High']
MODELOS = ['arbol', 'logistica']
ESCENARIOS = ['principal', 'sensibilidad']
EXCLUIR = ['Post_Semester_GPA', 'Skill_Retention_Score']
SEED = 42
TOL = 1e-12


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False,
                      default=lambda x: x.item() if isinstance(x, np.generic) else str(x))


def write_json(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(json.loads(canonical(obj)), ensure_ascii=False, indent=2)+'\n',
                    encoding='utf-8', newline='\n')


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def write_csv(path, df):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, sep=';', index=False, encoding='utf-8', lineterminator='\n', float_format='%.17g')


def versions():
    return {'Python': platform.python_version(), **{n: metadata.version(n) for n in
            ['scikit-learn', 'numpy', 'pandas', 'scipy', 'joblib', 'matplotlib', 'seaborn',
             'nbclient', 'nbformat', 'ipykernel', 'threadpoolctl']}}


def predictors(scenario):
    if scenario not in ESCENARIOS: raise ValueError(scenario)
    return [c for c in prep.PREDICTORES if scenario == 'principal' or c not in EXCLUIR]


def load(name, scenario='principal'):
    if name == 'test':
        raise ValueError('Prueba histórica bloqueada para optimización/confirmación de Fase 5.')
    X, y, trace = prep.cargar_particion(name, PREP)
    X = X[predictors(scenario)]
    assert X.index.equals(y.index) and X.index.equals(trace.index)
    assert not set(X) & {prep.OBJETIVO, 'Student_ID', '_row_id'}
    return X, y, trace


def pipeline(family, scenario='principal', params=None):
    pp = prep.crear_preprocesador(family)
    if scenario == 'sensibilidad':
        pp.set_params(columnas__transformers=[(n, t, [c for c in cols if c in predictors(scenario)])
                      for n, t, cols in pp.named_steps['columnas'].transformers])
    classifier = (LogisticRegression(solver='lbfgs', penalty='l2', C=100, max_iter=5000,
                                    random_state=SEED, tol=1e-4) if family == 'logistica' else
                  DecisionTreeClassifier(random_state=SEED))
    p = Pipeline([('preprocesamiento', pp), ('clasificador', classifier)])
    if params: p.set_params(**{'clasificador__'+k: v for k, v in params.items()})
    return p


def original_params(family):
    return {k.removeprefix('clasificador__'): v for k, v in
            read_json(HIST/'principal'/family/'resultado.json')['best_params'].items()}


def aligned_proba(estimator, X):
    p = estimator.predict_proba(X)
    order = list(estimator.classes_)
    assert set(order) == set(CLASES)
    p = p[:, [order.index(c) for c in CLASES]]
    assert p.shape == (len(X), 3) and np.isfinite(p).all()
    assert (p >= 0).all() and (p <= 1).all() and np.allclose(p.sum(axis=1), 1, atol=TOL)
    return p


def receipt(folder):
    folder = Path(folder)
    write_json(folder/'recibo.json', {'files': {p.name: sha(p) for p in sorted(folder.iterdir())
                    if p.is_file() and p.name != 'recibo.json'}})


def check_receipt(folder):
    folder = Path(folder)
    files = read_json(folder/'recibo.json')['files']
    assert files
    for rel, h in files.items():
        assert Path(rel).name == rel and sha(folder/rel) == h, f'Artefacto alterado: {folder/rel}'


def predictions(trace, y, proba, pred):
    out = trace.reset_index(drop=True).copy()
    assert len(out) == len(y) == len(proba) == len(pred)
    out['actual'] = np.asarray(y); out['predicted'] = pred
    for i, c in enumerate(CLASES): out['prob_'+c] = proba[:, i]
    return out
