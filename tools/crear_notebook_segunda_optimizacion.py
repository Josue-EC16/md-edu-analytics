"""Construye únicamente el notebook de iteración 2; ejecutarlo después desde kernel limpio."""
from pathlib import Path
import nbformat as nb

ROOT=Path(__file__).resolve().parents[1]
FASE=ROOT/'wrangler/05_EVALUACION'


def build():
    cells=[]
    def md(s):cells.append(nb.v4.new_markdown_cell(s.strip()))
    def code(s):cells.append(nb.v4.new_code_cell(s.strip()))
    md('''# EduAnalytics · Fase 5 · Segunda optimización y evaluación definitiva

**UNIFRANZ · Minería de Datos**  
**Integrantes:** Milenka Melody Chuquimia Osco; Edson Teddy Tito Chuquimia; Carlos Daniel Valverde Mendoza; Alvaro Luis Carlos del Carpio Blanco; Marcelo Josue Escobar Chipana.

Objetivo: estudiar si el árbol principal y la logística secundaria mejoran la identificación de **High** con Precision ≥0,60 y una pérdida máxima absoluta de Macro F1 de 0,005 respecto de la referencia común comparable. K-means conserva su papel descriptivo y Random Forest su evidencia histórica.

Esta iteración es exploratoria: los nuevos límites se decidieron después de observar la primera. No cambia su dictamen. Se estudian registros completos retrospectivos del CSV de Kaggle; no se acredita una población de UNIFRANZ, causalidad, diagnóstico ni detección anticipada. El KPI **24,974 %** describe las etiquetas originales y no cambia al ajustar modelos.

El notebook muestra experimentos ejecutados mediante las mismas funciones de consola. No repite búsquedas al ejecutarse. Cada tabla indica interior, exterior OOF o confirmación, evitando mezclarlos como si fueran una evaluación independiente.''')
    code('''from pathlib import Path
import sys
import numpy as np
import pandas as pd
from IPython.display import display, Markdown, Image
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'wrangler/05_EVALUACION/scripts/iteracion_2').is_dir())
sys.path.insert(0, str(ROOT/'wrangler/05_EVALUACION'))
from scripts.iteracion_2.core import *
from scripts.iteracion_2.analisis import flat
from scripts.iteracion_2.verificacion import historical_integrity
from sklearn.metrics import fbeta_score
d = current()
cfg = read_json(d/'protocolo.json')
assert versions()['Python']=='3.10.6' and versions()['scikit-learn']=='1.7.2'
def text(s): display(Markdown(s))
def table(rel): return pd.read_csv(d/rel, sep=';', float_precision='round_trip')
def figure(name): display(Image(filename=str(FASE/'figuras'/d.name/(name+'.png'))))
text(f"Experimento **{d.name}**. Entrada: `dataset/ai_student_impact_dataset (1).csv`, separador `;`. SHA-256: `{cfg['inputs']['source_sha256']}`.")
display(pd.DataFrame([versions()]))
display(pd.DataFrame(cfg['inputs']['partition_rows']))
display(pd.DataFrame([historical_integrity()]))''')
    md('''## 1. Criterios, referencia y alcance

Se conservan 35.000 registros de entrenamiento, 7.500 de validación histórica y 7.500 de prueba histórica. Solo entrenamiento interviene en las búsquedas. La referencia logística C100 sin pesos/argmax se evalúa en las mismas muestras. La selección se hace con predicciones interiores OOF; los cinco exteriores reservados evalúan el procedimiento.

La aprobación exige simultáneamente las tres restricciones en **OOF agregado y confirmación histórica**, además de factibilidad en la selección interior final. El criterio anterior de pérdida cero permanece documentado como histórico. Las metas 0,78 de Macro F1, 85 % de Recall High y silhouette >0,60 no aparecen como umbrales acreditados de Fase 1: se conservan como aspiracionales con su procedencia.''')
    code('''display(pd.DataFrame([cfg['acceptance']]))
display(pd.DataFrame({'orden':range(1,6), 'seleccion':cfg['selection']}))
X, y, trace = dataset('train')
assert X.shape==(35000,14) and not set(X)&{'Student_ID','_row_id','Burnout_Risk_Level'}
display(pd.DataFrame({'predictor_principal':predictors('principal'),
    'en_sensibilidad':[c in predictors('sensibilidad') for c in predictors('principal')]}))
display(pd.DataFrame([{'KPI_etiquetas_High_porcentaje':cfg['inputs']['kpi_high_percent'], 'target':'Burnout_Risk_Level', 'clases':CLASES}]))''')
    md('''## 2. F2 High, pesos y regla de decisión

Para High frente al resto, $F_2=5PR/(4P+R)$, con cero si el denominador es cero. Favorece Recall y se usa como desempate; no sustituye F1 macro ni las restricciones.

Se comparan argmax y 61 umbrales de 0,20 a 0,80. Si P(High) ≥t se asigna High; en otro caso se elige Low/Medium. `classes_` determina el orden de las probabilidades. En empates, argmax respeta el orden real del estimador. `predict` del modelo serializado aplica el umbral: no es una regla exclusivamente documental.''')
    code('''# Ejemplo de verificación con registros reales y predicciones interiores guardadas.
ref_params = normalize('logistica', original_params('logistica'))
ref_key = config_key('logistica', ref_params)
z = np.load(d/'principal/seleccion_final/interiores/logistica'/ref_key/'probabilidades.npz')
prob = z['p']; assert np.array_equal(z['positions'], np.arange(35000))
pred = decide(prob, None)
f2 = fbeta_score(y.to_numpy()=='High', pred=='High', beta=2, zero_division=0)
m = evaluate(y, pred, prob); P,R=m['high']['precision'],m['high']['recall']
formula=5*P*R/(4*P+R) if 4*P+R else 0.
assert abs(f2-formula)<1e-12
display(pd.DataFrame([{'F2_sklearn':f2,'F2_formula':formula,'thresholds':len(THRESHOLDS)-1,'argmax_adicional':True}]))
display(pd.DataFrame({'estrategia_peso':WEIGHT_VALUES}))
text('Los pesos unitarios explícitos son alias de None; balanced calcula pesos a partir del entrenamiento de cada ajuste.')''')
    md('''## 3. Pipelines y búsqueda anidada en dos niveles

Cada ajuste crea un pipeline completo nuevo: codificación one-hot sin orden artificial y conversión booleana, con escalado numérico solo para logística. Los parámetros de transformación se aprenden dentro del entrenamiento de cada pliegue. Extremos plausibles y etiquetas se conservan. No hay SMOTE, clustering como predictor ni selección automática de variables.

La exploración usa 80 configuraciones por familia y el refinamiento otras 40. Las cuatro semillas locales se eligen exclusivamente en los interiores; las vecindades, distancias, desempates y límite se congelaron antes de ejecutar. El máximo es 120 por familia/proceso, no el producto cartesiano completo. Los mismos escenarios de 14/12 predictores reciben el mismo presupuesto y pliegues. Las probabilidades compatibles de la primera iteración se reutilizan con huellas y asignaciones verificadas.''')
    code('''from scripts.iteracion_2.busqueda import outer_folds
outer = outer_folds()
display(pd.DataFrame([{'fold':k,'train_rows':len(a),'evaluation_rows':len(b),
    'overlap':len(set(a)&set(b))} for k,(a,b) in enumerate(outer)]))
new_a=pipeline('arbol'); new_b=pipeline('arbol')
assert new_a is not new_b and new_a.named_steps['preprocesamiento'] is not new_b.named_steps['preprocesamiento']
display(pipeline('logistica'))
display(pipeline('arbol'))
display(pd.DataFrame([cfg['search']]))
hyper = table('comparaciones/hiperparametros_evaluados.csv')
display(hyper.groupby(['scenario','stage','family','level']).size().rename('configuraciones').reset_index())
display(hyper[['scenario','stage','family','level','params','converged']].head(12))
display(pd.DataFrame([read_json(d/'tiempos.json')]))''')
    md('''## 4. Efecto controlado de ponderaciones y umbrales

Las series siguientes mantienen la estructura del árbol o C=1 de logística y cambian únicamente los pesos. Evitan atribuir a class_weight diferencias causadas por otros hiperparámetros. Los umbrales reutilizan probabilidades: no agregan entrenamientos. Las zonas verdes cumplen las tres restricciones interiores y la línea roja indica el umbral congelado.''')
    code('''weights = table('comparaciones/evaluacion_class_weight.csv')
display(weights[(weights.scenario=='principal')&(weights.family=='logistica')&weights.params.str.contains('"C":1.0,', regex=False)][
    ['weight','macro_f1','precision_high','recall_high','f2_high','fn_high','fp_high','recall_low','recall_medium']])
for f in MODELOS: figure('iter2_pesos_controlados_'+f)
control=weights[(weights.scenario=='principal')&(weights.family=='logistica')&weights.params.map(lambda p:json.loads(p).get('C')==1)]
base=control[control.params.map(lambda p:json.loads(p)['class_weight'] is None)].iloc[0]
heavy=control[control.params.map(lambda p:isinstance(json.loads(p)['class_weight'],dict) and json.loads(p)['class_weight']['High']==4)].iloc[0]
text(f"En la serie controlada C=1/argmax, pasar de None a High×4 cambia Recall High de **{base.recall_high:.2%}** a **{heavy.recall_high:.2%}**, pero Precision cae de **{base.precision_high:.2%}** a **{heavy.precision_high:.2%}** y Recall Medium de **{base.recall_medium:.2%}** a **{heavy.recall_medium:.2%}**. Ese aumento de detecciones no cumple las restricciones.")
text('Mayor peso High puede aumentar detecciones y también falsos positivos, reduciendo el desempeño de Low/Medium. Se interpreta con las métricas calculadas, sin prometer mejora automática.')''')
    code('''frozen=read_json(d/'configuraciones_congeladas.json')
for f in MODELOS:
    s=frozen['settings']['principal']['families'][f]
    text(f"**{f}:** parámetros `{canonical(s['params'])}`, umbral `{s['threshold']}`, factible interior: **{s['feasible_inner']}**.")
    figure('iter2_umbrales_'+f)
text('Los umbrales mostrados provienen de OOF interior de selección final, no de resultados exteriores o validación histórica.')''')
    md('''## 5. Pareto y sensibilidad de criterios

Una política es no dominada si otra no la iguala o mejora en Recall, Precision y Macro F1 mejorando al menos una. La frontera ayuda a describir compromisos; el orden de selección y las restricciones oficiales siguen gobernando. La sensibilidad de tolerancias y Precision es descriptiva: no puede rescatar una configuración que incumpla 0,005/0,60.''')
    code('''for f in MODELOS: figure('iter2_pareto_'+f)
for f in MODELOS: figure('iter2_sensibilidad_criterios_'+f)
sens=table('sensibilidad/sensibilidad_criterios.csv')
display(sens[(sens.scenario=='principal')&sens.official])
text('Las fronteras se construyen sobre muestras interiores comparables. No se usaron resultados exteriores para iniciar otro refinamiento.')''')
    md('''## 6. Evaluación exterior OOF y comparación entre iteraciones

Cada registro de entrenamiento recibe una predicción del modelo que no lo utilizó para ajustarse ni seleccionar su configuración. La agregación cubre exactamente 35.000 registros. Los exteriores evalúan el procedimiento; las configuraciones pueden variar entre pliegues. Estos pliegues ya se conocían de la iteración anterior: no son evidencia completamente independiente de todo el desarrollo.''')
    code('''comparison=table('comparaciones/comparacion_iteraciones.csv')
cols=['iteration','family','macro_f1','precision_high','recall_high','f2_high','accuracy','fn_high','fp_high']
display(comparison[(comparison.scenario=='principal')&(comparison.protocol=='exterior_OOF')][cols])
folds=table('comparaciones/resultados_validacion_cruzada.csv')
display(folds[folds.scenario=='principal'][['family','outer_fold','macro_f1','recall_high','precision_high','f2_high','gap_macro_f1']])
def std_ddof0(values): return float(values.std(ddof=0))
display(folds[folds.scenario=='principal'].groupby('family')[['macro_f1','recall_high','f2_high']].agg(['mean',std_ddof0]))
figure('iter2_comparacion_exterior_OOF')
outermetrics=read_json(d/'principal/metricas_exteriores.json')
for f in MODELOS:
    m=outermetrics[f]['metrics'];r=outermetrics['referencia']['metrics']
    text(f"**{f}, OOF:** Δ Recall High **{m['high']['recall']-r['high']['recall']:+.2%}**, Δ Macro F1 **{m['macro_f1']-r['macro_f1']:+.6f}**; restricciones exteriores `{outermetrics[f]['acceptance']}`. Este resultado evalúa el procedimiento y no autoriza otra búsqueda.")
text('La dispersión entre pliegues no es un intervalo de confianza; no se declara superioridad estadística por diferencias pequeñas. Las métricas agregadas OOF no tienen por qué coincidir con la media de pliegues.')''')
    md('''## 7. Confirmación histórica después de congelar configuraciones

La selección final se hizo mediante tres interiores sobre 35.000 registros. Ambas familias y escenarios quedaron congelados antes de acceder nuevamente a validación. La confirmación usa las mismas 7.500 filas históricas, sin nuevas búsquedas. Sus resultados no constituyen una validación externa. Prueba histórica sigue bloqueada para nuevos candidatos.''')
    code('''frozen_receipt=read_json(d/'recibo_congelacion.json'); start=read_json(d/'confirmacion_iniciada.json')
assert frozen_receipt['sha256']==start['frozen_sha256']==sha(d/'configuraciones_congeladas.json')
assert frozen_receipt['frozen_utc']<=start['started_utc']
text('**Fase 4: validación histórica sobre las mismas 7.500 filas, con una selección anterior diferente.**')
display(comparison[(comparison.scenario=='principal')&(comparison.protocol=='Fase4_validacion_historica')][cols])
text('**Confirmación interna: primera y segunda iteración de Fase 5.**')
display(comparison[(comparison.scenario=='principal')&(comparison.protocol=='confirmacion_interna')][cols])
confirmed=read_json(d/'resultados_confirmacion.json')
for f in ['referencia']+MODELOS:
    m=confirmed['principal'][f]['metrics']
    display(pd.DataFrame(m['by_class']).T.reindex(CLASES))
    text(f"**{f}:** Macro F1 {m['macro_f1']:.6f}; Recall High {m['high']['recall']:.2%}; Precision High {m['high']['precision']:.2%}; F2 High {m['high']['f2']:.6f}.")
    figure('iter2_confirmacion_interna_'+f)
figure('iter2_comparacion_confirmacion_interna')''')
    md('''## 8. Errores High, alertas incorrectas y complementariedad

Se distinguen High→Low, High→Medium, Low→High y Medium→High. Las distribuciones usan OOF exterior; las tablas pareadas distinguen OOF y confirmación. El intercambio de detecciones adicionales por falso positivo solo se calcula cuando aumentan los falsos positivos y no expresa utilidad económica acreditada. Superposición, ruido o información insuficiente son hipótesis, no causas demostradas.''')
    code('''paired=table('comparaciones/diferencias_pareadas.csv')
display(paired[paired.scenario=='principal'])
for _,r in paired[paired.scenario=='principal'].iterrows():
    text(f"**{r.protocol} · {r.family}:** {int(r.fn_reduced)} High omitidos menos frente a la referencia y {int(r.fp_additional)} falsos positivos adicionales. Δ F2 High **{r.delta_f2_high:+.6f}**. El cociente de intercambio es descriptivo, sin costes institucionales acreditados.")
for f in MODELOS: figure('iter2_errores_'+f)
stats=table('comparaciones/errores_estadisticas.csv')
display(stats[(stats.dataset=='iter2/exterior_OOF/arbol')&stats.variable.isin(['Weekly_GenAI_Hours','Perceived_AI_Dependency','Anxiety_Level_During_Exams','Traditional_Study_Hours','Pre_Semester_GPA'])])
display(table('comparaciones/coincidencias_resumen.csv'))
figure('iter2_coincidencias')
text('Las salidas de ambos clasificadores se conservan separadas. Coincidencias y exclusividades no se convierten en votación ni ensemble.')''')
    md('''## 9. Interpretabilidad y disponibilidad temporal

La vista del árbol muestra tres niveles y trunca el resto; las reglas completas están exportadas. Las clases en nodos siguen `clf.classes_` real. Impureza, conteos y proporciones ponderadas requieren distinguir peso de clase y número de estudiantes. La decisión definitiva puede incluir un umbral High posterior a la hoja.

Los coeficientes de logística usan numéricas estandarizadas y todas las categorías one-hot; la regularización y correlaciones limitan comparaciones aisladas. La permutación se calcula sobre confirmación, que no ajustó estos modelos, y no se utiliza para iniciar nueva selección.''')
    code('''figure('iter2_arbol')
structure=read_json(d/'interpretabilidad/arbol_estructura_y_rutas.json')
display(pd.DataFrame([{k:structure[k] for k in ['depth','nodes','leaves','root_feature','high_threshold']}]))
for route in structure['paths']:
    text(f"**Fila {route['_row_id']} · hoja {route['leaf']}:** etiqueta {route['actual']}, argmax hoja {route['leaf_argmax']}, salida final {route['final_prediction']}.")
    display(pd.DataFrame(route['steps']))
display(table('interpretabilidad/distribucion_hojas.csv').head(10))
text('Reglas completas: `'+str((d/'interpretabilidad/reglas_arbol.txt').relative_to(ROOT))+'`. Los valores de entrenamiento por clase en hojas incluyen ponderación.')
figure('iter2_importancias'); figure('iter2_coeficientes'); figure('iter2_correlaciones')
importance=table('interpretabilidad/importancia_variables.csv')
display(importance[importance.method=='permutation_macro_f1'][['family','feature','mean','std','iteration1_mean','delta_mean']])''')
    md('''## 10. Sensibilidad de variables y fiabilidad

El escenario reducido excluye únicamente `Post_Semester_GPA` y `Skill_Retention_Score`, sin redefinirlo por conveniencia. Describe dependencia de información posterior y no acredita detección anticipada. Se conservan los 14 predictores principales aunque algunas importancias sean pequeñas o negativas.

Brier, Log Loss y ECE describen fiabilidad de probabilidades. Los pesos pueden alterar calibración. No se incorporó recalibración; requeriría otro experimento interior previamente especificado. Las probabilidades no son riesgo clínico ni futuro.''')
    code('''metrics=table('comparaciones/metricas_globales.csv')
display(metrics[metrics.protocol=='confirmacion_interna'][['scenario','family','macro_f1','precision_high','recall_high','f2_high','brier_high','brier_multiclass_sum','log_loss','ece_macro']])
figure('iter2_pr_y_fiabilidad')
text('El ranking por Average Precision y la fiabilidad de probabilidades miden propiedades diferentes. Ninguna se interpreta como validación clínica.')''')
    md('''## 11. K-means conservado

Se verifica y reutiliza el segmentador histórico; no se entrena nuevamente. Sus seis variables no incluyen la etiqueta. Tres perfiles sobre el CSV completo constituyen un análisis retrospectivo descriptivo, sin conversión a predictor de los clasificadores.''')
    code('''cluster=read_json(d/'kmeans_reutilizado.json')
display(pd.DataFrame([cluster['metrics']]))
old=read_json(LEGACY/'seleccion_final.json')['kmeans']
text(f"Silhouette **{old['metrics']['silhouette_sample']:.6f}**; perfil de mayor IA **{old['profile_n']:,}** registros ({old['high_profile_percent_total']:.2f} %), **{old['profile_high_n']:,} High**, {old['high_profile_percent_all_high']:.2f} % de todos los High.")
text('Aprobado con restricciones descriptivas: separación limitada; estabilidad ARI no demuestra categorías naturales. La meta silhouette >0,60 permanece incumplida.')''')
    md('''## 12. Dictamen, exportación y cierre académico

Cada clasificador requiere las restricciones oficiales en OOF y confirmación, además de factibilidad interior final. Si se aprueba, se conserva el modelo evaluado de 35.000 y se exporta otro reajustado sobre 42.500 con idéntica configuración y regla. Este último no recibe métricas de prueba inexistentes. Si el árbol falla y la logística pasa, no cambia automáticamente la arquitectura.''')
    code('''selection=read_json(d/'seleccion_final.json');criteria=read_json(d/'criterios_cumplimiento.json')
decision=[]
for f,r in selection['models'].items():
    c=criteria[f]
    decision.append({'model':f,'role':r['role'],'outer':c['outer'],'confirmation':c['confirmation'],
        'inner_feasible':c['final_inner_feasible'],'verdict':r['verdict'],'refitted_export':r['refitted_export']})
display(pd.DataFrame(decision));text('**'+selection['message']+'**')
for f,r in selection['models'].items():
    m=confirmed['principal'][f]['metrics'];ref=confirmed['principal']['referencia']['metrics']
    text(f"**{f}: {r['verdict']}**. F1 macro {m['macro_f1']:.6f} frente al mínimo {ref['macro_f1']-DELTA:.6f}; Precision High {m['high']['precision']:.2%} frente al mínimo 60 %; Recall High {m['high']['recall']:.2%} frente a {ref['high']['recall']:.2%}. También se exige factibilidad interior final y cumplimiento exterior.")
text('No se promueve una configuración anterior después de observar esta confirmación: sería una selección adicional con validación. Los clasificadores no aprobados quedan experimentales y no se reajustan sobre 42.500 registros como si estuvieran aprobados.')
display(pd.DataFrame([read_json(d/'verificacion.json')]))
text('Fase 6 queda especificada, sin dashboard. Prototipos aprobados: exclusivamente demostración académica restringida. No hay aptitud institucional acreditada, diagnóstico, causalidad ni detección anticipada. **Confirmación externa independiente pendiente.**')
text('Las metas aspiracionales se evalúan separadamente; el KPI permanece 24,974 %. Los errores y mejoras describen etiquetas de este dataset, cuya fórmula y origen sintético no están confirmados.')''')
    md('''## Referencias y reproducción

- `tools/ejecutar_segunda_optimizacion.py`: preparación, optimización, congelación, confirmación, análisis, exportación y verificación.
- Las rutas, dependencias, comandos y carga están en el README de Fase 5.
- [F-beta en scikit-learn 1.7](https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.fbeta_score.html), [validación anidada](https://scikit-learn.org/1.7/auto_examples/model_selection/plot_nested_cross_validation_iris.html), [calibración](https://scikit-learn.org/1.7/modules/calibration.html).

Las huellas permiten recuperar resultados sin repetir búsquedas. No se autoriza diagnóstico clínico, sanciones académicas automatizadas ni intervenciones individuales basadas exclusivamente en los modelos.''')
    book=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':{'display_name':'Python 3.10.6 (EduAnalytics)',
        'language':'python','name':'python3'},'language_info':{'name':'python','version':'3.10.6'}})
    nb.validate(book);path=FASE/'06_segunda_optimizacion.ipynb'
    path.write_text(nb.writes(book)+'\n',encoding='utf-8',newline='\n')
    print(path.relative_to(ROOT))


if __name__=='__main__':build()
