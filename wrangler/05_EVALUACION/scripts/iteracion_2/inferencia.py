"""Carga explícita e inferencia del prototipo; sin interfaz ni combinación de modelos."""
import joblib
import numpy as np
import pandas as pd
from .core import *


def cargar_modelo(familia, carpeta=None, permitir_experimental=False):
    if familia not in MODELOS:raise ValueError('Familia debe ser arbol o logistica; no hay sustitución automática.')
    d=Path(carpeta) if carpeta is not None else current()
    selected=read_json(d/'seleccion_final.json');record=selected['models'][familia]
    approved=record['internal_criteria_met']
    if not approved and not permitir_experimental:raise ValueError('Modelo experimental no aprobado para inferencia de despliegue.')
    rel=record['refitted_export'] if approved else record['evaluated_model']
    digest=record['exported_sha256'] if approved else record['evaluated_model_sha256']
    assert sha(d/rel)==digest
    return joblib.load(d/rel),record,d


def predecir(familia, entradas, carpeta=None, permitir_experimental=False):
    if not isinstance(entradas,pd.DataFrame) or entradas.empty:raise ValueError('Se requiere DataFrame no vacío.')
    model,record,d=cargar_modelo(familia,carpeta,permitir_experimental)
    if list(entradas)!=predictors('principal'):raise ValueError('Nombres y orden deben coincidir con los 14 predictores; excluir IDs y objetivo.')
    if entradas.isna().any().any():raise ValueError('No se aceptan entradas nulas.')
    x=entradas.copy();warnings=[[] for _ in range(len(x))]
    for c in prep.NUMERICAS:
        if not pd.api.types.is_numeric_dtype(x[c]) or pd.api.types.is_bool_dtype(x[c]):raise ValueError(f'{c}: tipo numérico obligatorio.')
        if not np.isfinite(x[c]).all():raise ValueError(f'{c}: valor no finito.')
        if c in ['Tool_Diversity','Perceived_AI_Dependency','Anxiety_Level_During_Exams'] and not np.all(np.equal(x[c],np.floor(x[c]))):
            raise ValueError(f'{c}: entero obligatorio.')
    bounds={'Pre_Semester_GPA':(0,4),'Post_Semester_GPA':(0,4),'Skill_Retention_Score':(0,100),
        'Perceived_AI_Dependency':(1,10),'Anxiety_Level_During_Exams':(1,10),
        'Weekly_GenAI_Hours':(0,168),'Traditional_Study_Hours':(0,168),'Tool_Diversity':(1,np.inf)}
    for c,(a,b) in bounds.items():
        if not x[c].between(a,b).all():raise ValueError(f'{c}: fuera del dominio admitido [{a},{b}].')
    if not pd.api.types.is_bool_dtype(x.Paid_Subscription):raise ValueError('Paid_Subscription debe contener booleanos, no texto.')
    enc=model.pipeline.named_steps['preprocesamiento'].named_steps['columnas'].named_transformers_['categoricas']
    for c,domain in zip(prep.CATEGORICAS,enc.categories_):
        if not x[c].map(lambda v:isinstance(v,str)).all():raise ValueError(f'{c}: categorías textuales obligatorias.')
        for i in np.flatnonzero(~x[c].isin(domain)):warnings[i].append(f'{c}: categoría desconocida; one-hot cero')
    training=read_json(d/'especificacion_fase6.json')['features']['training_observed_ranges']
    for c,limits in training.items():
        for i in np.flatnonzero(~x[c].between(limits['min'],limits['max'])):warnings[i].append(f'{c}: fuera del rango observado de entrenamiento')
    p=model.predict_proba(x);pred=model.predict(x)
    result=pd.DataFrame({'predicted_label':pred,**{'prob_'+c:p[:,j] for j,c in enumerate(CLASES)},
        'threshold_high':model.threshold,'experiment_id':d.name,'model_role':record['role'],
        'warnings':['; '.join(w) for w in warnings]},index=x.index)
    result.attrs['scope']='Prototipo académico retrospectivo; probabilidad de etiqueta, no riesgo clínico/futuro.'
    return result
