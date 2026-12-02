"""Estructura académica de cinco cuadernos; no entrena modelos."""
from pathlib import Path
import nbformat as nb
ROOT=Path(__file__).resolve().parents[1]
FASE=ROOT/'wrangler/05_EVALUACION'
BOOT='''from pathlib import Path
import sys
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "wrangler/03_PREPARACION_DATOS/artefactos/manifest.json").is_file())
sys.path.insert(0, str(ROOT / "wrangler/05_EVALUACION"))
from scripts import base, optimizacion as opt, evaluacion as ev
from scripts.base import read_json
from scripts.presentacion import texto, tabla, figura, resumen_metricas
import pandas as pd
import numpy as np
from IPython.display import display
d = opt.current()
print("Experimento:", d.name, "| Python:", base.versions()["Python"], "| sklearn:", base.versions()["scikit-learn"])
'''
AUTHORS='''**Universidad del equipo:** UNIFRANZ · **Carrera:** Ingeniería de Sistemas · **Materia:** Minería de Datos.

**Integrantes:** Milenka Melody Chuquimia Osco; Edson Teddy Tito Chuquimia; Carlos Daniel Valverde Mendoza; Alvaro Luis Carlos del Carpio Blanco; Marcelo Josue Escobar Chipana.

Estudiantes universitarios representados en el CSV. Clasificación retrospectiva de registros completos; sin causalidad, diagnóstico clínico ni detección anticipada acreditados. La fórmula de la etiqueta y el origen sintético no están confirmados. El KPI 24,974 % describe etiquetas originales y no desempeño predictivo.
'''

def md(s):return nb.v4.new_markdown_cell(s)
def code(s):return nb.v4.new_code_cell(s)
def save(name,cells):
    b=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':{'name':'python3','display_name':'EduAnalytics Python 3.10.6','language':'python'},'language_info':{'name':'python','version':'3.10.6'}})
    for i,c in enumerate(b.cells):c.id=f'fase5-{name[:2]}-{i:02d}'
    (FASE/name).write_text(nb.writes(b)+'\n',encoding='utf-8',newline='\n')


def main():
    save('01_auditoria_y_criterios.ipynb',[
        md('# EduAnalytics · Fase 5: auditoría y criterios\n\n'+AUTHORS),
        md('## Objetivo y metodología\n\nEvaluar si los resultados cumplen el objetivo de identificar patrones de IA y hábitos asociados con etiquetas elevadas de burnout. '
           'La Fase 5 revisa resultados, proceso y siguientes pasos. La optimización se documenta como una nueva iteración de Modelado seguida de evaluación. '
           'Árbol principal por diseño, logística secundaria con dictamen propio y K-Means de apoyo. Random Forest solo histórico; no hay ensembles ni reemplazo automático.'),
        code(BOOT+'from scripts.auditoria import integrity\naudit = read_json(base.FASE / "configuraciones/auditoria_inicial.json")\n'
             'display(pd.DataFrame(audit["repairs"]))\ndisplay(integrity())'),
        md('## Entradas, calidad y continuidad\n\nUna fila representa un registro de estudiante. Se preservan 50.000 registros ×16 columnas, valores originales, '
           'Student_ID único y pertenencia/orden de las tres particiones. La carga separa X, y y trazabilidad. Las verificaciones de bytes de prueba son controles de integridad; no entrenamiento.'),
        code('m = read_json(base.PREP / "manifest.json")\nprint("CSV relativo:",m["input"]["path"],"SHA-256:",m["input"]["sha256"])\n'
             'display(pd.DataFrame([{ "partición": n, "registros": v["rows"], **v["class_counts"]} for n,v in m["partitions"].items()]))\n'
             'X, y, trace = base.load("train")\nprint("X",X.shape,"y",y.shape)\n'
             'print("KPI = 12487 / 50000 ×100 =",m["input"]["high_kpi_percent_exact"],"%")'),
        md('## Procedencia de los criterios\n\nLa Fase 1 verificable no fijaba metas numéricas. Por aclaración del responsable, F1 macro ≥0,78, Recall High ≥85 % '
           'y silhouette >0,60 se registran como **metas declaradas ahora**, sin modificar retroactivamente Fase 1. '
           'Se distinguirán su cumplimiento, la mejora interna y la utilidad académica.'),
        code('cfg = read_json(d / "protocolo.json")\ndisplay(cfg["declared_targets"])\ndisplay(cfg["acceptance"])\n'
             'display(pd.DataFrame({"Modelo":["Árbol","Logística","K-Means","Random Forest"],"Función":["Candidato principal","Secundario independiente","Descriptivo","Histórico; cero ajustes nuevos"]}))'),
        md('## Criterios de aprobación\n\nRecall High estrictamente mayor que la referencia comparable, Precision High ≥0,60 y Macro F1 sin pérdida. '
           'Tolerancia 1e-12; usar valores completos. Se exige cumplimiento exterior y confirmación fija, además de configuración interior factible. '
           'Empates de selección: Recall, Macro F1, Precision y simplicidad. Si no hay candidato factible, el mejor argmax por Macro F1 queda como diagnóstico. '
           'Las metas 0,78/85 % son un nivel separado. No se fuerza la aprobación del árbol por su papel principal.'),
        code('legacy = read_json(base.FASE / "configuraciones/verificadores_heredados.json")\n'
             'display(pd.DataFrame([{ "contexto/herramienta": k, "código_salida": v["exit_code"]} for k,v in legacy.items()]))\n'
             'texto("Los verificadores heredados pasan en la revisión aislada e7d0cf0a. En la raíz actual fallan por el README posterior al manifiesto: se conserva y declara esa divergencia, sin falsificar huellas. Fase 5 usa comprobaciones explícitas de datos y artefactos históricos.")'),
        md('## Límites y referencias\n\nPrueba ya se consultó, validación ya se utilizó y Fase 2 exploró todo el CSV. No existe una nueva cohorte externa. '
           'La comparación será interna y exploratoria condicionada al desarrollo previo. '
           '[CRISP-DM](https://www.ibm.com/docs/en/spss-modeler/18.6.0?topic=evaluation-determining-next-steps).')])
    save('02_evaluacion_historica_errores.ipynb',[
        md('# EduAnalytics · Evaluación histórica y errores\n\n'+AUTHORS),
        md('## Objetivo\n\nComprobar resultados históricos y caracterizar High omitidos y falsos positivos. La prueba histórica se usa solo como diagnóstico retrospectivo. '
           'El protocolo nuevo se congeló antes de estos análisis y no se modificará con ellos. Las predicciones exteriores de entrenamiento permiten estudiar errores del procedimiento nuevo.'),
        code(BOOT+'historico = ev.historical(d)\ndisplay(pd.DataFrame([{ "modelo/protocolo":k, **ev._flat(v["metrics"])} for k,v in historico.items()]))'),
        md('## Matrices históricas y referencia\n\nFilas reales, columnas predichas en orden Low–Medium–High. La normalización divide por el soporte real. '
           'Accuracy aislada puede ocultar Recall nulo: Dummy siempre predice Medium. El ganador histórico fue logística por Macro F1 de validación, '
           'no por mayor Recall High. Se conservan resultados y artefactos del bosque sin nuevos ajustes.'),
        code('for nombre in ["principal_dummy","principal_arbol","principal_logistica","principal_random_forest","prueba_logistica"]:\n'
             '    resumen_metricas(historico[nombre]["metrics"],nombre)\n    figura(d,"historico_"+nombre)'),
        md('## High detectados y omitidos: evidencia fuera de pliegue\n\nSe separan TP High, High→Medium, High→Low, Low→High y Medium→High. '
           'Los archivos conservan identificadores únicamente como trazabilidad; no son predictores. Medias, medianas, DE, cuartiles y categorías '
           'describen asociaciones; no prueban causas de error.'),
        code('tabla(d,"comparaciones/perfiles_errores_numericos.csv",filtro=lambda x: x.dataset.str.startswith("exterior_OOF_principal") & x.variable.isin(["Weekly_GenAI_Hours","Perceived_AI_Dependency","Anxiety_Level_During_Exams","Traditional_Study_Hours","Pre_Semester_GPA","prob_High"]))\n'
             'tabla(d,"comparaciones/perfiles_errores_categoricos.csv",filtro=lambda x: x.dataset.str.startswith("exterior_OOF_principal") & x.variable.eq("Primary_Use_Case"))'),
        code('for familia in base.MODELOS:\n    figura(d,"errores_probabilidades_"+familia)\n    figura(d,"boxplots_high_"+familia)\n    figura(d,"uso_principal_high_"+familia)'),
        md('## Interpretación de posibles limitaciones\n\nDistribuciones compartidas entre High detectados y omitidos son compatibles con superposición; '
           'el CSV tiene tres clases desiguales pero no una clase High extremadamente rara. Los resultados modestos y brechas de ajuste '
           'no demuestran por sí solos ruido de etiquetas, información insuficiente o una fórmula de generación. Son hipótesis, no causas probadas. '
           'Un cambio de umbral puede mover falsos negativos a falsos positivos; se mide ese intercambio y no se ajusta sobre prueba.'),
        code('tabla(d,"comparaciones/diferencias_pareadas.csv")\n'
             'texto("Cada diferencia compara exactamente las mismas muestras. Exteriores, confirmación y prueba histórica tienen etiquetas de protocolo separadas. Una diferencia pequeña no demuestra superioridad estadística.")')])
    save('03_optimizacion_y_validacion.ipynb',[
        md('# EduAnalytics · Optimización y validación interna\n\n'+AUTHORS),
        md('## Algoritmos, hipótesis y alcance\n\nCART produce reglas de cortes e interacciones y puede sobreajustar; se controlan profundidad, hojas, división y poda. '
           'Logística multinomial L2 ofrece una frontera regularizada conjunta: variar C y pesos cambia el compromiso. '
           'La hipótesis es que ponderación y regla High puedan mejorar Recall sin perder Macro F1 ni bajar Precision de 60 %. '
           'No se añade ningún modelo ni se modifica la etiqueta. Esta es una iteración de Modelado dentro del proceso de evaluación.'),
        code(BOOT+'from scripts.umbrales import THRESHOLDS,decide\n'
             'cfg = read_json(d / "protocolo.json")\nfor familia in base.MODELOS:\n    display(base.pipeline(familia))\n    display(pd.DataFrame(cfg["candidates"][familia]))\nprint("Reglas: argmax y umbrales",THRESHOLDS)'),
        md('## Pliegues y ausencia de fuga\n\nCinco exteriores históricos y tres interiores compartidos. Las posiciones de sklearn no son _row_id. '
           'Escalado, categorías y balanced se aprenden en cada ajuste. Ningún registro exterior selecciona parámetros o umbral. '
           'La referencia C100 sin pesos se reajusta en las mismas muestras; no se utiliza el pipeline histórico entrenado con 42.500. '
           'Las 24 configuraciones de árbol representan cuatro estrategias de pesos y ambas impurezas, incluida la histórica. Logística evalúa 16 combinaciones.'),
        code('outer = opt.folds(d)\nX,y,tr = base.load("train")\n'
             'display(pd.read_csv(d / "particiones/pliegues_exteriores.csv",sep=";").head())\n'
             'display(pd.DataFrame([{ "pliegue":k,"ajuste":len(a),"evaluación":len(b),"cruces":len(set(a)&set(b)) } for k,(a,b) in enumerate(outer)]))\n'
             'print("Predictores:",cfg["predictors"])'),
        md('## Búsquedas y selección interior\n\nSe ajusta cada configuración tres veces en cada entrenamiento exterior; sus probabilidades OOF permiten '
           'comparar 14 reglas sin otros entrenamientos. Las restricciones interiores utilizan también referencia OOF interior. '
           'La selección sin candidato factible se marca diagnóstica, no aprobada. Las ejecuciones siguientes verifican cachés; no repiten las búsquedas.'),
        code('resultados = opt.nested(d)\ncongeladas = opt.freeze(d)\n'
             'tabla(d,"comparaciones/resultados_validacion_cruzada.csv")\n'
             'tabla(d,"comparaciones/hiperparametros_evaluados.csv",filtro=lambda x: x.stage.eq("seleccion_final"))\n'
             'display(congeladas["settings"]["principal"])'),
        md('## Pesos y umbrales: resultados interiores\n\nHigh×2 y High×4 no garantizan mejora. La regla prioritaria asigna High cuando P(High)≥t; '
           'en caso contrario elige entre Low y Medium. Sigue siendo clasificación multiclase. Las curvas proceden de selección interior, no de confirmación.'),
        code('tabla(d,"comparaciones/resumen_class_weight.csv",filtro=lambda x: x.scenario.eq("principal"))\n'
             'texto("Cada fila resume una configuración conjunta y su regla, elegida entre factibles dentro de una estrategia de pesos; si no existe, se muestra un argmax diagnóstico. Son resultados interiores de selección, no evaluación independiente.")\n'
             'for familia in base.MODELOS:\n    figura(d,"umbrales_interiores_"+familia)\nfigura(d,"precision_recall_exterior")'),
        md('## Evaluación exterior y confirmación única\n\nLos exteriores evalúan el procedimiento completo y se agregan sobre 35.000 registros. '
           'La DE entre pliegues no es intervalo de confianza. Se selecciona después con tres pliegues sobre todo entrenamiento y se congelan '
           'ambas familias. La validación fija de 7.500 se consultó una vez, sin volver a buscar si falló. Es confirmación interna, no cohorte externa.'),
        code('confirmacion = opt.confirm(d)\ndisplay(read_json(d / "recibo_congelacion.json"))\n'
             'display(read_json(d / "confirmacion_iniciada.json"))\n'
             'for familia in ["referencia"]+base.MODELOS:\n'
             '    resumen_metricas(resultados["principal"][familia]["metrics"],"OOF exterior "+familia)\n'
             '    resumen_metricas(confirmacion["principal"][familia]["metrics"],"Confirmación "+familia)\n'
             '    figura(d,"confirmacion_interna_"+familia)\nfigura(d,"comparacion_protocolos")'),
        md('## Sensibilidad y discrepancias entre clasificadores\n\nRetirar GPA final y retención explora dependencia de variables posteriores; '
           'no acredita detección anticipada ni elimina circularidad. El escenario reducido no participa en la selección principal. '
           'Aciertos exclusivos son información complementaria, sin ensemble ni sustitución automática.'),
        code('tabla(d,"comparaciones/comparacion_modelos.csv",filtro=lambda x: x.protocol.isin(["exterior_OOF","confirmacion_interna"]))\n'
             'tabla(d,"comparaciones/coincidencias_resumen.csv")\nfigura(d,"coincidencias_modelos")'),
        md('## Interpretabilidad y probabilidades\n\nLa permutación se aplica en validación, no usada para ajustar estos modelos de 35.000 registros. '
           'Describe el modelo y puede repartir relevancia entre variables correlacionadas. Impureza favorece a veces variables con más cortes. '
           'Con one-hot completo, coeficientes no equivalen a efectos causales ni contrastes inequívocos contra una referencia. '
           'Las probabilidades se revisan por clase con Brier, log-loss y fiabilidad; son estimaciones sin calibración clínica.'),
        code('for familia in base.MODELOS:\n    figura(d,"permutacion_"+familia)\n'
             'figura(d,"impureza_arbol")\nfigura(d,"arbol_estructura")\n'
             'display(read_json(d / "interpretabilidad/arbol_estructura_y_rutas.json"))\n'
             'tabla(d,"interpretabilidad/coeficientes_logistica.csv")\n'
             'figura(d,"coeficientes_logistica")\nfigura(d,"calibracion_confirmacion")'),
        md('## Conclusión calculada\n\nLa ausencia de aprobación es un resultado válido. No se cambian criterios por una pérdida pequeña ni '
           'se asignan al futuro modelo reajustado métricas que corresponden a los modelos evaluados antes del reajuste.'),
        code('seleccion = opt.export(d)\ndisplay(seleccion)\ntexto("**"+seleccion["message"]+"**")')])
    save('04_evaluacion_kmeans.ipynb',[
        md('# EduAnalytics · Evaluación de K-Means\n\n'+AUTHORS),
        md('## Función y protocolo\n\nSegmentar perfiles retrospectivos, sin objetivo supervisado. Se recuperan las seis variables y StandardScaler '
           'del notebook histórico, k=3, 20 inicios, semilla 42. Se comprueban k=2…6 con búsqueda acotada para contextualizar k=3; '
           'no se reemplazan perfiles por concentración de High. Etiqueta e identificadores quedan fuera del ajuste. Se usa todo el CSV descriptivamente, '
           'sin convertir clusters en predictores ni afirmar independencia de prueba.'),
        code(BOOT+'cluster = ev.kmeans(d)\ndisplay(cluster)\ntabla(d,"kmeans/evaluacion_clusters.csv")\nfigura(d,"kmeans_indices")'),
        md('## Calidad, estabilidad y centroides\n\nSilhouette cercano a cero indica solapamiento; Davies–Bouldin menor es mejor y Calinski–Harabasz mayor es mejor. '
           'Inercia disminuye al aumentar k, sin establecer por sí sola un óptimo. ARI compara inicializaciones sobre los mismos datos, '
           'no Accuracy ni estabilidad de nuevas muestras. Los centroides originales y estandarizados describen promedios, no estados clínicos.'),
        code('tabla(d,"kmeans/estabilidad.csv")\ntabla(d,"kmeans/centroides.csv")\n'
             'figura(d,"kmeans_centroides")\nfigura(d,"kmeans_silhouette")'),
        md('## Relación posterior con las etiquetas\n\nDistinguir tamaño del perfil, tasa High dentro del perfil y concentración sobre todos los High. '
           'Estos cruces describen asociación y no predicción. Todos los perfiles pueden contener Low, Medium y High.'),
        code('tabla(d,"kmeans/perfiles_clusters.csv")\ntabla(d,"kmeans/distribucion_riesgo.csv")\n'
             'figura(d,"kmeans_perfiles")\nfigura(d,"kmeans_riesgo")\n'
             'texto(f"El perfil destacado reúne **{cluster[\'profile_n\']} registros ({cluster[\'high_profile_percent_total\']:.2f} %)** y **{cluster[\'profile_high_n\']} High ({cluster[\'high_profile_percent_all_high\']:.2f} % de todos los High)**. Su utilidad es descriptiva; no demuestra eficacia de intervenciones ni reducción del KPI.")'),
        md('## Dictamen independiente\n\nLa meta silhouette >0,60 es una meta declarada en esta fase. Si no se cumple, se informa; '
           'los perfiles pueden conservar utilidad académica con restricciones por solapamiento. No hay autorización de uso clínico ni institucional.'),
        code('texto(f"**{cluster[\'verdict\']}**. Silhouette: **{cluster[\'metrics\'][\'silhouette_sample\']:.6f}**; meta >0,60 cumplida: **{cluster[\'target_silhouette_gt060_met\']}**. "+cluster["reason"])')])
    save('05_dictamen_y_cierre.ipynb',[
        md('# EduAnalytics · Dictamen y cierre de Fase 5\n\n'+AUTHORS),
        md('## Criterios y decisión individual\n\nSe separan cuatro niveles: utilidad académica, mejora predictiva interna, metas técnicas declaradas y aptitud institucional. '
           'Árbol principal y logística secundaria no implican aprobación automática. K-Means no compite con métricas de clasificación. '
           'El incumplimiento conduce a conservar evidencia experimental y proponer siguiente iteración o nuevos datos, sin forzar despliegue.'),
        code(BOOT+'tabla(d,"comparaciones/matriz_decision.csv")\ndisplay(read_json(d / "criterios_cumplimiento.json"))\n'
             'seleccion = read_json(d / "seleccion_final.json")\ndisplay(seleccion["models"])\ntexto("**"+seleccion["message"]+"**")'),
        md('## Cumplimiento del objetivo\n\nLa clasificación y los perfiles aportan evidencia sobre patrones del dataset. '
           'La eficacia de apoyos académicos, el bienestar real y la generalización requieren otro tipo de evidencia. '
           'El KPI original sigue en 24,974 %; menos falsos negativos no equivale a reducirlo.'),
        code('display(read_json(d / "tiempos.json"))\n'
             'texto((base.FASE / "informes/cumplimiento_objetivos.md").read_text(encoding="utf-8"))'),
        md('## Preparación de Fase 6\n\nNo se implementó una aplicación. Solo modelos aprobados podrían aparecer como salidas predictivas del prototipo; '
           'los experimentales deben identificarse claramente y la logística no sustituye automáticamente a un árbol no aprobado. '
           'Las salidas de las tres técnicas permanecen separadas. Confirmación externa independiente pendiente.'),
        code('display(read_json(d / "especificacion_fase6.json"))\n'
             'from scripts.verificacion import verify\nverificaciones = verify(d)\ndisplay(verificaciones)'),
        md('## Cierre formal\n\nEl cierre exige experimentos, resultados, pruebas y notebooks ejecutados, no solo archivos creados. '
           'La ausencia de mejora aceptable no invalida el proceso de evaluación; limita lo que puede desplegarse. '
           'Consultar informe final, manifiesto y recibos para reproducir sin repetir búsquedas. Los verificadores heredados '
           'se distinguen de la auditoría actual y sus fallos no se ocultan.'),
        code('texto("Las pruebas anteriores fueron ejecutadas en esta sesión. Los recibos de ejecución de los cinco cuadernos se guardan al terminar cada recorrido; el manifiesto se cierra después para evitar autorreferencias.")')])


if __name__=='__main__':main()
