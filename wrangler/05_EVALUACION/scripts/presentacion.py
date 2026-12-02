"""Presentación académica a partir de los resultados calculados."""
from IPython.display import display,Markdown,Image
import pandas as pd
from .base import *

def texto(s):display(Markdown(s))

def tabla(d,relative,filtro=None):
    table=pd.read_csv(d/relative,sep=';',float_precision='round_trip')
    if filtro is not None:table=table.loc[filtro(table)]
    display(table)
    return None

def figura(d,name):
    path=FASE/'figuras'/d.name/f'{name}.png'
    assert path.is_file(),f'Generar informe/figuras antes de ejecutar notebooks: {path.name}'
    display(Image(filename=str(path)))

def resumen_metricas(m,title):
    texto(f"### {title}\nMacro F1 **{m['macro_f1']:.6f}**, Accuracy **{m['accuracy']:.2%}**. "
          f"High: Precision **{m['high']['precision']:.2%}**, Recall **{m['high']['recall']:.2%}**, "
          f"TP **{m['high']['tp']}**, FN **{m['high']['fn']}**, FP **{m['high']['fp']}**.")
    display(pd.DataFrame(m['by_class']).T.reindex(CLASES))
    if any(v['precision_undefined'] for v in m['by_class'].values()):
        texto('Precisión indefinida cuando no hay predicciones de una clase: se registra el indicador y se calcula cero con zero_division=0.')
