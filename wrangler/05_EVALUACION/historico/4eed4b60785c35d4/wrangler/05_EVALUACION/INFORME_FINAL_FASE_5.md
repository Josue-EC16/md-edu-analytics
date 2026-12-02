# EduAnalytics · Informe final de Fase 5

Experimento `4eed4b60785c35d4`. Python 3.10.6, scikit-learn 1.7.2.

## Objetivo y decisiones

Evaluar un prototipo académico retrospectivo. Árbol candidato principal, logística secundaria y K-Means descriptivo. Random Forest conserva su papel histórico y no se volvió a entrenar: no ganó el Macro F1 histórico, tiene mayor complejidad y queda fuera del despliegue por la arquitectura interpretable acordada. Esto no demuestra que otra búsqueda del bosque fuera incapaz de mejorar; no fue el alcance autorizado. El KPI permanece **24,974 % de etiquetas High**; mejorar la predicción no demuestra reducir ese KPI ni burnout real.

## Auditoría y procedencia de criterios

# Auditoría y reparación

| action | file | sha256 |
| --- | --- | --- |
| Restored exact historical bytes from e7d0cf0a | docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md | 042702df3105e916348244bc54d49816ffd182a281250044ef499265039f39a6 |
| Restored exact historical bytes from e7d0cf0a | docs/PROCEDENCIA_DATASET.md | 04bebea1ede015e9fbab4d3cf5f350eb541cbbeebf138fbfd4ec1991be936cf7 |
| Restored exact historical bytes from e7d0cf0a | docs/ENTORNO_PROYECTO.md | cc49112f49a6204ad78017fa76d395a55fbd3b198837885ceeb416416859ac4e |
| Restored verified published snapshot | wrangler/04_MODELADO/01_regresion_logistica.ipynb | c878e36da8e973e903467472ce47733776c5cf52bf49200724285220a9a07d75 |
| Restored verified published snapshot | wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md | 51789f6516adeb6182528a56722b7fa96d7da9fc068c9aab4f8f9a8b30f8f7e0 |
| Fixed unterminated string; outputs to be regenerated | docs/notebook_eduanalytics_md.ipynb | — |
| Corrected three deliverable links; historical hash intentionally retained | README.md | — |

| Contexto/herramienta | Código salida |
| --- | --- |
| current/tools/verificar_modelado.py | 1 |
| current/tools/verificar_proyecto.py | 1 |
| historical_isolated/tools/verificar_modelado.py | 0 |
| historical_isolated/tools/verificar_proyecto.py | 0 |

Los verificadores históricos pasan en la revisión aislada e7d0cf0a. En la raíz actual fallan por el hash del README posterior: se registra el fallo, no se altera el manifiesto histórico ni se declara compatible el flujo antiguo completo. Fase 5 verifica explícitamente datos, particiones y artefactos de aquella revisión y separa los cambios documentales actuales.

## Protocolo congelado

Cinco pliegues exteriores históricos sobre 35.000 registros, tres interiores estratificados con semilla 42, 24 configuraciones de árbol y 16 de logística, cuatro ponderaciones, argmax y 13 umbrales. Mismas combinaciones en escenarios principal de 14 y sensibilidad de 12 predictores. Preprocesamiento aprendido dentro de cada ajuste. Referencia logística C=100 sin pesos reajustada en las mismas muestras. Solo las predicciones interiores seleccionan parámetros y umbrales. Exteriores evalúan el procedimiento. Si no hay configuración interior factible, se conserva el mejor argmax por Macro F1 como diagnóstico explícito, sin aprobación automática. Ambas configuraciones finales se congelaron antes de una sola confirmación fija de 7.500 registros. La regla High usa P(High)≥umbral y después argmax Low/Medium. La prueba histórica no se reutilizó para estos ajustes ni aprobación.

## Resultados por protocolo

| protocol | scenario | family | macro_f1 | accuracy | precision_high | recall_high | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fase4_validacion_historica | principal | dummy | 0.198151 | 0.422933 | 0.000000 | 0.000000 | 1873 | 0 |
| Fase4_validacion_historica | principal | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| Fase4_validacion_historica | principal | logistica | 0.534845 | 0.533733 | 0.663941 | 0.476775 | 980 | 452 |
| Fase4_validacion_historica | principal | random_forest | 0.534054 | 0.531467 | 0.663762 | 0.487987 | 959 | 463 |
| Fase4_validacion_historica | sensibilidad | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| Fase4_validacion_historica | sensibilidad | logistica | 0.535526 | 0.534400 | 0.666915 | 0.477843 | 978 | 447 |
| Fase4_validacion_historica | sensibilidad | random_forest | 0.536140 | 0.533067 | 0.664978 | 0.490657 | 954 | 463 |
| Fase4_prueba_historica_solo_diagnostico | principal | logistica | 0.534332 | 0.535200 | 0.666143 | 0.452750 | 1025 | 425 |
| exterior_OOF | principal | referencia | 0.539570 | 0.538171 | 0.677192 | 0.473516 | 4602 | 1973 |
| confirmacion_interna | principal | referencia | 0.534845 | 0.533733 | 0.663941 | 0.476775 | 980 | 452 |
| exterior_OOF | principal | arbol | 0.522571 | 0.515714 | 0.643278 | 0.486672 | 4487 | 2359 |
| confirmacion_interna | principal | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| exterior_OOF | principal | logistica | 0.539495 | 0.533914 | 0.610441 | 0.549823 | 3935 | 3067 |
| confirmacion_interna | principal | logistica | 0.534326 | 0.529733 | 0.614769 | 0.533369 | 874 | 626 |
| exterior_OOF | sensibilidad | referencia | 0.539963 | 0.538714 | 0.677187 | 0.473744 | 4600 | 1974 |
| confirmacion_interna | sensibilidad | referencia | 0.535558 | 0.534400 | 0.667412 | 0.477843 | 978 | 446 |
| exterior_OOF | sensibilidad | arbol | 0.524156 | 0.517286 | 0.642825 | 0.487358 | 4481 | 2367 |
| confirmacion_interna | sensibilidad | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| exterior_OOF | sensibilidad | logistica | 0.539196 | 0.533914 | 0.614458 | 0.542615 | 3998 | 2976 |
| confirmacion_interna | sensibilidad | logistica | 0.534199 | 0.529600 | 0.615006 | 0.533903 | 873 | 626 |

## Configuraciones y diagnóstico individual

### arbol: resultado y configuración

Parámetros `{"ccp_alpha":0.0,"class_weight":null,"criterion":"gini","max_depth":5,"min_samples_leaf":10,"min_samples_split":2}`; regla `argmax`. Selección interior factible: **False**. Dictamen **No aprobado**.

Frente a la referencia sobre los mismos 7.500 registros: Δ Recall High **+0.051255**, Δ Macro F1 **-0.001460**, falsos negativos reducidos **96**. High→Medium **631**; High→Low **253**; falsos positivos de High **600**.

Variables de mayor caída media de Macro F1 por permutación: **Weekly_GenAI_Hours, Year_of_Study, Institutional_Policy**. Importancia del modelo, sin interpretación causal. No se altera el criterio después de ver estas cifras.

### logistica: resultado y configuración

Parámetros `{"C":1,"class_weight":{"High":2,"Low":1,"Medium":1}}`; regla `High si P(High) >= 0.55`. Selección interior factible: **True**. Dictamen **No aprobado**.

Frente a la referencia sobre los mismos 7.500 registros: Δ Recall High **+0.056594**, Δ Macro F1 **-0.000519**, falsos negativos reducidos **106**. High→Medium **719**; High→Low **155**; falsos positivos de High **626**.

Variables de mayor caída media de Macro F1 por permutación: **Weekly_GenAI_Hours, Year_of_Study, Perceived_AI_Dependency**. Importancia del modelo, sin interpretación causal. No se altera el criterio después de ver estas cifras.

## Pesos y umbrales

Todas las combinaciones efectivas, sus pesos y los 14 mecanismos de decisión se conservan en `hiperparametros_evaluados.csv`, `evaluacion_class_weight.csv` y `evaluacion_umbrales.csv`. Las curvas proceden de OOF interior: no se emplea confirmación para elegir umbral. Las probabilidades se alinean mediante classes_, se comprobaron sumas y rango. Brier, log-loss y diagramas de fiabilidad diagnostican calibración; no se declara calibración perfecta ni significado clínico.

### Resumen conjunto por ponderación (OOF interior de selección)

| family | class_weight | feasible | threshold | macro_f1 | accuracy | precision_high | recall_high | fn_high | fp_high | f1_Low | f1_Medium |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arbol | High_x2 | False | argmax | 0.502617 | 0.497286 | 0.490127 | 0.655989 | 3007 | 5965 | 0.491302 | 0.455493 |
| arbol | High_x4 | False | argmax | 0.391267 | 0.406343 | 0.344955 | 0.856881 | 1251 | 14223 | 0.447820 | 0.234092 |
| arbol | balanced | False | argmax | 0.501894 | 0.497029 | 0.527856 | 0.621096 | 3312 | 4856 | 0.540770 | 0.394221 |
| arbol | sin_ponderacion | False | argmax | 0.525161 | 0.519400 | 0.622207 | 0.506464 | 4314 | 2688 | 0.512352 | 0.504731 |
| logistica | High_x2 | True | 0.55 | 0.539280 | 0.534429 | 0.625336 | 0.531976 | 4091 | 2786 | 0.517207 | 0.525742 |
| logistica | High_x4 | True | 0.75 | 0.539045 | 0.536914 | 0.666772 | 0.483926 | 4511 | 2114 | 0.517289 | 0.539023 |
| logistica | balanced | False | argmax | 0.517551 | 0.514571 | 0.544180 | 0.630591 | 3229 | 4617 | 0.575502 | 0.392944 |
| logistica | sin_ponderacion | True | 0.4 | 0.540003 | 0.536143 | 0.641988 | 0.512870 | 4258 | 2500 | 0.517745 | 0.532052 |

Cada fila es una configuración y regla conjuntas, no máximos de columnas de modelos distintos. Sin factibilidad se muestra el mejor argmax diagnóstico. En el árbol las seis estructuras muestreadas por peso no son necesariamente idénticas: este resumen no aísla el efecto puro de ponderar. Estos resultados seleccionan; no son evaluación independiente.

### Fiabilidad de probabilidades

| dataset | class | ece_10_bins | interpretation |
| --- | --- | --- | --- |
| confirmacion_interna_principal_arbol | High | 0.011795 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_arbol | Low | 0.007442 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_arbol | Medium | 0.008873 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_logistica | High | 0.107848 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_logistica | Low | 0.037723 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_logistica | Medium | 0.070125 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_referencia | High | 0.012893 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_referencia | Low | 0.002179 | diagnostic; bin-dependent; no clinical calibration claim |
| confirmacion_interna_principal_referencia | Medium | 0.009537 | diagnostic; bin-dependent; no clinical calibration claim |

ECE depende de los diez intervalos elegidos. Sus valores, Brier y log-loss describen desviaciones de fiabilidad; no se entrenó un calibrador posterior ni se autorizó mostrar estas estimaciones como riesgo clínico. Ponderar etiquetas puede desplazar probabilidades; una recalibración futura requeriría protocolo propio dentro de entrenamiento.

## Interpretación y variabilidad

Los coeficientes se interpretan conjuntamente, con numéricas estandarizadas y one-hot completo; no son efectos causales ni contrastes contra una categoría omitida. Impureza puede favorecer variables con más cortes; permutación depende del modelo y de correlaciones. DE de cinco permutaciones y DE entre pliegues no son intervalos de confianza. Las diferencias son pareadas, pero no se declara superioridad estadística. La revisión histórica de prueba es retrospectiva; los perfiles OOF orientan el diagnóstico de la nueva iteración.

## Coincidencias y discrepancias

| protocol | type | category | n |
| --- | --- | --- | --- |
| exterior_OOF | agreement | ambos_correctos | 14990 |
| exterior_OOF | agreement | ambos_incorrectos | 13253 |
| exterior_OOF | agreement | solo_logistica_correcta | 3697 |
| exterior_OOF | agreement | solo_arbol_correcto | 3060 |
| exterior_OOF | high_agreement | No_High | 26259 |
| exterior_OOF | high_agreement | High_ambos | 4027 |
| exterior_OOF | high_agreement | High_omitido_ambos | 3708 |
| exterior_OOF | high_agreement | High_solo_logistica | 779 |
| exterior_OOF | high_agreement | High_solo_arbol | 227 |
| confirmacion_interna | agreement | ambos_correctos | 3305 |
| confirmacion_interna | agreement | ambos_incorrectos | 2889 |
| confirmacion_interna | agreement | solo_logistica_correcta | 668 |
| confirmacion_interna | agreement | solo_arbol_correcto | 638 |
| confirmacion_interna | high_agreement | No_High | 5627 |
| confirmacion_interna | high_agreement | High_ambos | 915 |
| confirmacion_interna | high_agreement | High_omitido_ambos | 800 |
| confirmacion_interna | high_agreement | High_solo_logistica | 84 |
| confirmacion_interna | high_agreement | High_solo_arbol | 74 |

El análisis no combina los clasificadores. La prioridad de árbol solo es aplicable si está aprobado.

## K-Means

| k | silhouette_sample | inertia | davies_bouldin | calinski_harabasz | iterations |
| --- | --- | --- | --- | --- | --- |
| 2 | 0.241196 | 238212.255091 | 1.704840 | 12968.556356 | 8 |
| 3 | 0.163155 | 205988.095364 | 1.832892 | 11409.278902 | 13 |
| 4 | 0.145529 | 188343.864403 | 1.793274 | 9879.810638 | 17 |
| 5 | 0.141557 | 173972.697357 | 1.724705 | 9054.261074 | 26 |
| 6 | 0.137416 | 163853.724318 | 1.646657 | 8308.082296 | 65 |

Se mantienen tres perfiles por interpretación académica. Silhouette **0.163155**, meta >0,60 cumplida: **False**. ARI de inicializaciones: [0.976717, 0.981335, 0.978778]. Una inicialización estable no demuestra separación fuerte ni tres tipos naturales de estudiante. El ajuste descriptivo utiliza 50.000 registros; la etiqueta se cruza después y no entra en las distancias. Los porcentajes dentro del perfil, sobre todos los registros y sobre todos los High se muestran separados. Dictamen: **Aprobado con restricciones** para descripción, con objetivo técnico incumplido.

## Cumplimiento del objetivo y preguntas de negocio

1. **Diferenciación de clases:** las métricas por clase muestran discriminación parcial y errores relevantes. No se demuestra una clasificación suficientemente fiable para decisiones institucionales.

2–3. **Identificación de High y falsos negativos:** las diferencias pareadas siguientes cuantifican mejoras y pérdidas sobre las mismas muestras, sin mezclar prueba histórica con OOF o confirmación.

| protocol | family | n | delta_macro_f1 | delta_recall_high | delta_precision_high | fn_reduced | wins_over_reference | losses_to_reference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exterior_OOF | arbol | 35000 | -0.017000 | 0.013156 | -0.033914 | 115 | 2796 | 3582 |
| exterior_OOF | logistica | 35000 | -0.000075 | 0.076307 | -0.066752 | 667 | 752 | 901 |
| confirmacion_interna | arbol | 7500 | -0.001460 | 0.051255 | -0.041536 | 96 | 605 | 665 |
| confirmacion_interna | logistica | 7500 | -0.000519 | 0.056594 | -0.049171 | 106 | 121 | 151 |

4–5. **Precision y Macro F1:** ambos requisitos se verifican sin redondear en exteriores y confirmación. Una pérdida pequeña sigue siendo incumplimiento bajo el criterio acordado de pérdida cero.

6–7. **Variables y reglas:** ver importancias por permutación e impureza y coeficientes exportados. El árbol evaluado tiene profundidad 5, 63 nodos y 32 hojas. Las reglas CART completas y las tres rutas de ejemplo están exportadas; cuando existe umbral High la decisión final incluye esa regla adicional.

8. **Complementariedad:** aciertos y High exclusivos de cada modelo se cuantifican en coincidencias_resumen.csv. Se conservan ambas salidas; no hay votación, stacking ni sustitución automática.

9. **K-Means:** perfil de mayor uso de IA: 9765 registros (19.53 %); 5849 High (46.84 % de todos los High). Describe asociaciones retrospectivas.

10. **Metas técnicas:** F1 macro ≥0,78, Recall High ≥0,85 y silhouette >0,60 son metas declaradas ahora. Los criterios históricos verificables no contenían esos números. Su cumplimiento se registra separado; no se modificó la Fase 1.

11–12. **Criterios internos y despliegue:** el dictamen individual determina qué puede mostrarse. Los modelos no aprobados se conservan como experimentales, sin autorización de despliegue predictivo. La logística no sustituye al árbol cuando este falla.

13. **Límites:** fórmula de la etiqueta y origen sintético no confirmados; sin validación institucional, sin inferencia causal o clínica. GPA final y retención son retrospectivos. Los errores no prueban ruido de etiquetas ni una causa concreta.

## Matriz de decisión

| Modelo | Función | Macro F1 confirmación | Recall High | Precision High | Mejora interna | Dictamen |
| --- | --- | --- | --- | --- | --- | --- |
| arbol | principal | 0.533385 | 0.528030 | 0.622404 | False | No aprobado |
| logistica | secundario | 0.534326 | 0.533369 | 0.614769 | False | No aprobado |
| kmeans | apoyo descriptivo | — | — | — | No aplica | Aprobado con restricciones |

**Sin mejora aceptable bajo los criterios establecidos.**

Cada dictamen separa utilidad académica, mejora interna, metas técnicas y aptitud institucional. Los clasificadores solo se exportan reajustados con 42.500 registros si cumplen todos los criterios. Se conservan siempre los artefactos exactos evaluados con 35.000 registros. No se asignan métricas de prueba a un modelo reajustado que no recibió dicha evaluación.

## Ejecución y reproducibilidad

| inner_fits | outer_refits | confirmation_fits | approved_final_refits | classifier_fits_total | classifier_fit_seconds_total | kmeans_analysis_seconds | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1440 | 30 | 6 | 0 | 1476 | 133.160880 | 9.617202 | Measured fitting time; excludes interpretation, I/O, notebook rendering and verification; no repeated searches in notebooks. |

Ver `verificacion.json` y `ejecucion_notebooks_*.json` para controles efectivamente ejecutados. Las búsquedas se reanudan mediante recibos y probabilidades interiores; los notebooks no repiten entrenamientos ya verificados. Las horas de cómputo de ajuste no incluyen lectura, figuras ni renderizado.

## Preparación de Fase 6

Ver `especificacion_fase6.json`: entradas, orden, clases, reglas, probabilidades y modelos con su estado. No se construyó dashboard. Un futuro dashboard mostrará cada salida separadamente y deberá identificar los modelos no aprobados como experimentales. **Confirmación externa independiente pendiente.** La validación fija ya se usó en Fase 4 y el CSV completo fue explorado: la confirmación es interna. No se autorizan decisiones clínicas, sanciones automatizadas ni intervenciones individuales basadas solo en modelos.

## Referencias

[CRISP-DM: siguientes pasos](https://www.ibm.com/docs/en/spss-modeler/18.6.0?topic=evaluation-determining-next-steps), [validación anidada](https://scikit-learn.org/1.7/auto_examples/model_selection/plot_nested_cross_validation_iris.html), [métricas](https://scikit-learn.org/1.7/modules/model_evaluation.html), [clustering](https://scikit-learn.org/1.7/modules/clustering.html).

## Estado formal de la fase

Fase 5 completa: protocolo ejecutado, cinco notebooks con salidas, verificaciones e inferencia independiente realizadas. El cierre no equivale a aprobar modelos. Ver `cierre.json`, `copia_limpia.json` y `verificacion.json` para evidencia y alcance de cada prueba. Fase 6 queda especificada, con clasificadores no habilitados para despliegue predictivo bajo los criterios actuales.
