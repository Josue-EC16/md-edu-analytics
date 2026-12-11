# EduAnalytics · Fase 5: segunda optimización y cierre

Experimento `ac56acd954f89171`. Referencia histórica intacta: `4eed4b60785c35d4`. Python 3.10.6 / scikit-learn 1.7.2.

## Estado inicial, auditoría y decisiones

Se verificaron las 1.698 huellas de la primera iteración antes de preservar su documentación y código. Sus datos, particiones, modelos y dictamen no se sobrescriben. Las reparaciones anteriores se conservan; no se repiten búsquedas de Fase 4/primera iteración ni K-means. Los verificadores antiguos siguen documentados como dependientes del README histórico; la verificación actual comprueba entradas, instantáneas y experimentos con su contexto correcto, sin modificar huellas antiguas.

Esta iteración cambia el criterio **después de conocer resultados anteriores**: pérdida absoluta máxima de Macro F1 **0,005**, Precision High **≥0,60** y Recall High **estrictamente superior** a la misma referencia reajustada. Es una decisión exploratoria nueva, no una corrección del dictamen anterior. La Fase 1 verificable no fijaba las metas numéricas 0,78 / 85 % / silhouette >0,60; se mantienen como metas aspiracionales declaradas durante Fase 5, con procedencia separada. El KPI descriptivo sigue en **24,974 %** y no mide calidad predictiva ni reducción real de burnout.

## Diseño y presupuesto ejecutado

35.000 registros de entrenamiento; cinco pliegues exteriores históricos y tres interiores estratificados semilla 42. Dos escenarios: 14 predictores y sensibilidad sin GPA final/retención. 80 configuraciones amplias +40 locales por familia/proceso, 10 ponderaciones efectivas, 61 umbrales y argmax. Refinamiento dirigido solo por resultados interiores. Reutilización por equivalencia de ajuste, no por conveniencia de resultados. Referencia común: logística C100 sin pesos/argmax, mismas muestras y escenario. Ningún clasificador nuevo usa prueba histórica. RF y K-means: **cero ajustes nuevos**.

Selección: Recall High, F2 High, Macro F1, Precision High y simplicidad entre configuraciones factibles. Sin factibles, mejor argmax por Macro F1 como diagnóstico no aprobado. Aprobación exige factibilidad interior final y las tres restricciones en OOF agregado y confirmación histórica. Configuraciones congeladas antes de cargar validación. No se retoca después de confirmación. Se acordó completar el protocolo aunque excediera dos horas; tiempos de ajuste acumulados y duración de búsqueda se distinguen.

| indicador | valor |
| --- | --- |
| Evaluaciones de configuración (familia × escenario × selección) | 2880 |
| Combinaciones distintas del árbol, agregadas entre procesos | 231 |
| Combinaciones distintas de logística, agregadas entre procesos | 140 |
| Ajustes nuevos / ajustes reutilizados | 7257 / 1452 |
| Tiempo acumulado de ajuste nuevo (segundos) | 535.331 |
| Duración de búsqueda y selección final (segundos) | 989.989 |
| Políticas umbral/argmax evaluadas | 178560 |
| Advertencias de convergencia / ajustes nuevos RF / K-means | 0 / 0 / 0 |

La duración de búsqueda se midió desde el inicio real de sus procesos hasta la escritura de sus últimos resultados; incluye selección, scoring y E/S, excluye verificaciones/notebooks posteriores. No es la suma de los tiempos de ajuste. El registro operativo conserva también duraciones por etapa e intentos fallidos reparados, sin confundirlos con ajustes nuevos. Detalle en `tiempos.json` y `operacional/`.

## Resultados comparables

### Fase 4: validación histórica (7.500 muestras; selección histórica diferente)

| iteration | family | macro_f1 | precision_high | recall_high | f2_high | accuracy | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | arbol | 0.533385 | 0.622404 | 0.528030 | 0.544544 | 0.525733 | 884 | 600 |
| 0 | referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 | 0.533733 | 980 | 452 |
| 0 | random_forest | 0.534054 | 0.663762 | 0.487987 | 0.515278 | 0.531467 | 959 | 463 |
### exterior_OOF: 14 predictores

| iteration | family | macro_f1 | precision_high | recall_high | f2_high | accuracy | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | referencia | 0.539570 | 0.677192 | 0.473516 | 0.503822 | 0.538171 | 4602 | 1973 |
| 1 | arbol | 0.522571 | 0.643278 | 0.486672 | 0.511581 | 0.515714 | 4487 | 2359 |
| 1 | logistica | 0.539495 | 0.610441 | 0.549823 | 0.560964 | 0.533914 | 3935 | 3067 |
| 2 | referencia | 0.539570 | 0.677192 | 0.473516 | 0.503822 | 0.538171 | 4602 | 1973 |
| 2 | arbol | 0.528195 | 0.635441 | 0.508294 | 0.529483 | 0.523857 | 4298 | 2549 |
| 2 | logistica | 0.538958 | 0.602178 | 0.562979 | 0.570405 | 0.532857 | 3820 | 3251 |
### confirmacion_interna: 14 predictores

| iteration | family | macro_f1 | precision_high | recall_high | f2_high | accuracy | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 | 0.533733 | 980 | 452 |
| 1 | arbol | 0.533385 | 0.622404 | 0.528030 | 0.544544 | 0.525733 | 884 | 600 |
| 1 | logistica | 0.534326 | 0.614769 | 0.533369 | 0.547878 | 0.529733 | 874 | 626 |
| 2 | referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 | 0.533733 | 980 | 452 |
| 2 | arbol | 0.528369 | 0.628812 | 0.517352 | 0.536367 | 0.520533 | 904 | 572 |
| 2 | logistica | 0.533938 | 0.593610 | 0.565403 | 0.570828 | 0.528133 | 814 | 725 |

La tabla OOF describe procedimientos seleccionados dentro de cada pliegue; la configuración congelada de confirmación se obtuvo con selección interior sobre todo entrenamiento. No son el mismo ajuste. La media/desviación entre cinco pliegues no es un intervalo de confianza ni prueba automática de superioridad. Las tablas pareadas por pliegue están exportadas.

## Configuraciones, interpretabilidad y dictamen

### arbol

Parámetros: `{"ccp_alpha":0.0001,"class_weight":{"High":1.25,"Low":1.0,"Medium":1.0},"criterion":"entropy","max_depth":5,"max_features":null,"min_samples_leaf":50,"min_samples_split":10}`. Umbral: `None` (None=argmax). Factibilidad interior final: **False**. Dictamen: **No aprobado**.

Puertas OOF: `{"macro_f1":false,"precision_high":true,"recall_high":true}`; confirmación: `{"macro_f1":false,"precision_high":true,"recall_high":true}`. Macro F1 mínimo de confirmación 0.529845002130; observado 0.528368974325. Precision High mínima 0,600000; observada 0.628812459442.

Variables con mayor importancia por permutación: Weekly_GenAI_Hours, Year_of_Study, Institutional_Policy, Perceived_AI_Dependency, Pre_Semester_GPA. Importancias predictivas, no causales. La logística conserva todas las categorías one-hot: un coeficiente aislado no es una comparación inequívoca con una categoría de referencia.

### logistica

Parámetros: `{"C":10.0,"class_weight":{"High":2.0,"Low":1.0,"Medium":1.0}}`. Umbral: `0.52` (None=argmax). Factibilidad interior final: **True**. Dictamen: **No aprobado**.

Puertas OOF: `{"macro_f1":true,"precision_high":true,"recall_high":true}`; confirmación: `{"macro_f1":true,"precision_high":false,"recall_high":true}`. Macro F1 mínimo de confirmación 0.529845002130; observado 0.533938497918. Precision High mínima 0,600000; observada 0.593609865471.

Variables con mayor importancia por permutación: Weekly_GenAI_Hours, Year_of_Study, Perceived_AI_Dependency, Pre_Semester_GPA, Institutional_Policy. Importancias predictivas, no causales. La logística conserva todas las categorías one-hot: un coeficiente aislado no es una comparación inequívoca con una categoría de referencia.


Árbol evaluado: profundidad **5**, **63 nodos**, **32 hojas**, raíz `numericas__Weekly_GenAI_Hours`. Las reglas CART, distribución por hoja (incluyendo pesos), tres rutas distintas y la regla High adicional se exportan. La vista gráfica trunca niveles por legibilidad. Las reglas operan sobre características transformadas; no son reglas clínicas ni evidencia de la fórmula original de la etiqueta.

**Sin mejora aceptable bajo los criterios establecidos.** Cada familia se evalúa individualmente. La logística no reemplaza automáticamente al árbol. Aprobación académica restringida no acredita metas aspiracionales ni aptitud institucional. Ver `criterios_cumplimiento.json` y `decision_despliegue.json`.

La configuración logística de la primera iteración cumpliría numéricamente los límites relajados al reevaluar sus métricas conocidas. Eso es una comparación retrospectiva, no una aprobación retroactiva. El procedimiento congelado de esta iteración eligió otra configuración mediante interiores. No se estableció una regla para volver a la anterior si fallaba confirmación; hacerlo ahora usaría esa validación para seleccionar y requeriría un experimento adicional, fuera de esta última iteración planificada.

## Ponderaciones y umbrales

Comparación controlada logística C=1, argmax, predicciones interiores de selección final:

| weight | macro_f1 | precision_high | recall_high | f2_high | fn_high | fp_high | recall_low | recall_medium |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | 0.538697 | 0.676144 | 0.473401 | 0.503602 | 4603 | 1982 | 0.495200 | 0.607662 |
| "balanced" | 0.517551 | 0.544180 | 0.630591 | 0.611181 | 3229 | 4617 | 0.674725 | 0.322073 |
| {"High":1.25,"Low":1.0,"Medium":1.0} | 0.539251 | 0.621256 | 0.536323 | 0.551400 | 4053 | 2858 | 0.495025 | 0.563408 |
| {"High":1.5,"Low":1.0,"Medium":1.0} | 0.534492 | 0.574357 | 0.592953 | 0.589138 | 3558 | 3841 | 0.494851 | 0.514763 |
| {"High":1.75,"Low":1.0,"Medium":1.0} | 0.525939 | 0.533772 | 0.640087 | 0.615566 | 3146 | 4887 | 0.494414 | 0.466725 |
| {"High":2.0,"Low":1.0,"Medium":1.0} | 0.514916 | 0.499335 | 0.686992 | 0.638966 | 2736 | 6021 | 0.494502 | 0.414634 |
| {"High":2.25,"Low":1.0,"Medium":1.0} | 0.500800 | 0.469923 | 0.727491 | 0.655621 | 2382 | 7173 | 0.494240 | 0.361462 |
| {"High":2.5,"Low":1.0,"Medium":1.0} | 0.486620 | 0.445576 | 0.761011 | 0.666627 | 2089 | 8277 | 0.494153 | 0.314236 |
| {"High":3.0,"Low":1.0,"Medium":1.0} | 0.455120 | 0.406259 | 0.816840 | 0.679495 | 1601 | 10435 | 0.493891 | 0.225120 |
| {"High":4.0,"Low":1.0,"Medium":1.0} | 0.386433 | 0.351504 | 0.888914 | 0.680755 | 971 | 14335 | 0.482458 | 0.085197 |

Las series controladas del árbol conservan idéntica estructura al variar pesos; se exportan todas las configuraciones. Mayor peso High no garantiza factibilidad y puede degradar Low/Medium. Las curvas de 61 umbrales muestran zonas factibles. Los umbrales reutilizan probabilidades, sin entrenamiento adicional. F2 favorece Recall pero no reemplaza las tres restricciones. Ningún umbral se escoge con resultados exteriores o confirmación.

## Frontera de Pareto y sensibilidad

La frontera interior considera Recall, Precision y Macro F1; F2 es complementaria. No selecciona retrospectivamente con exteriores. Las seis tolerancias y cuatro mínimos de Precision permiten describir costes de restricciones, pero **solo 0,005 y 0,60** gobiernan la aprobación. Se exportan las políticas dominadas/no dominadas y las matrices de sensibilidad.

Sensibilidad de variables, confirmación interna:

| scenario | family | macro_f1 | precision_high | recall_high | f2_high |
| --- | --- | --- | --- | --- | --- |
| principal | referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 |
| principal | arbol | 0.528369 | 0.628812 | 0.517352 | 0.536367 |
| principal | logistica | 0.533938 | 0.593610 | 0.565403 | 0.570828 |
| sensibilidad | referencia | 0.535558 | 0.667412 | 0.477843 | 0.506623 |
| sensibilidad | arbol | 0.528608 | 0.629798 | 0.516818 | 0.536051 |
| sensibilidad | logistica | 0.534757 | 0.591620 | 0.565403 | 0.570459 |

El escenario de 12 predictores no cambia el escenario principal ni acredita detección anticipada. No se eliminan variables por importancia baja o negativa. Las correlaciones y cambios de importancias describen redundancias posibles, no causas.

## Falsos negativos, falsos positivos y coincidencias

| protocol | family | fn_reduced | fp_additional | additional_detections_per_extra_fp | delta_macro_f1 | delta_recall_high | delta_f2_high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| exterior_OOF | arbol | 304 | 576 | 0.527778 | -0.011375 | 0.034779 | 0.025661 |
| exterior_OOF | logistica | 782 | 1278 | 0.611894 | -0.000613 | 0.089463 | 0.066583 |
| confirmacion_interna | arbol | 76 | 120 | 0.633333 | -0.006476 | 0.040577 | 0.031105 |
| confirmacion_interna | logistica | 166 | 273 | 0.608059 | -0.000907 | 0.088628 | 0.065566 |

El cociente de detecciones adicionales por falso positivo solo se calcula con incremento positivo; no es utilidad económica. Los CSV conservan High→Low, High→Medium, Low→High y Medium→High, probabilidades, identificadores, medias, medianas y dispersión. La superposición de clases, información insuficiente y ruido de etiquetas siguen siendo hipótesis, no causas demostradas.

| protocol | category | n |
| --- | --- | --- |
| exterior_OOF | ambos_correctos | 15669 |
| exterior_OOF | ambos_incorrectos | 13684 |
| exterior_OOF | solo_arbol_correcto | 2666 |
| exterior_OOF | solo_logistica_correcta | 2981 |
| exterior_OOF | High_ambos | 4259 |
| exterior_OOF | High_solo_arbol | 184 |
| exterior_OOF | High_solo_logistica | 662 |
| exterior_OOF | High_omitido_ambos | 3636 |
| exterior_OOF | predicciones_coinciden | 28545 |
| exterior_OOF | predicciones_difieren | 6455 |
| confirmacion_interna | ambos_correctos | 3264 |
| confirmacion_interna | ambos_incorrectos | 2899 |
| confirmacion_interna | solo_arbol_correcto | 640 |
| confirmacion_interna | solo_logistica_correcta | 697 |
| confirmacion_interna | High_ambos | 922 |
| confirmacion_interna | High_solo_arbol | 47 |
| confirmacion_interna | High_solo_logistica | 137 |
| confirmacion_interna | High_omitido_ambos | 767 |
| confirmacion_interna | predicciones_coinciden | 5957 |
| confirmacion_interna | predicciones_difieren | 1543 |

Se conserva cada salida por separado, sin ensemble. La coincidencia histórica de validación (915 High detectados por ambos, 74 solo árbol, 84 solo logística y 800 omitidos por ambos) permanece identificada como primera iteración, no como resultado nuevo.

## Fiabilidad de probabilidades

Se calcularon Brier High, Brier multiclase (suma), Log Loss, ECE por clase y macro con diez intervalos fijos, además de diagramas de fiabilidad. No se recalibró. La ponderación y el umbral alteran la decisión; las probabilidades crudas son estimaciones respecto de etiquetas, no riesgo clínico ni futuro validado. Los errores de calibración deben mostrarse junto a las probabilidades en una eventual demostración.

| family | brier_high | brier_multiclass_sum | log_loss | ece_macro |
| --- | --- | --- | --- | --- |
| referencia | 0.138521 | 0.559248 | 0.917148 | 0.008203 |
| arbol | 0.143720 | 0.572351 | 0.941244 | 0.023890 |
| logistica | 0.153099 | 0.582889 | 0.953842 | 0.071900 |

## K-means reutilizado

Tres clusters sobre seis variables del CSV completo, 50.000 registros. Silhouette **0,163155**, ARI **0,977–0,981**. El perfil de mayor IA tiene **9.765 registros (19,53 %)** y **5.849 High (46,84 % de todos los High; 59,90 % dentro del perfil)**. Dictamen conservado: **Aprobado con restricciones descriptivas**. Separación limitada; estabilidad no prueba categorías naturales. Sin nueva optimización ni uso como predictor supervisado.

## Cumplimiento de negocio y Fase 6

Los resultados cuantifican discriminación parcial de tres etiquetas, detecciones adicionales, errores y compromisos, no una reducción real de burnout. Variables y rutas apoyan explicación académica. Las metas aspiracionales se evalúan separadamente de factibilidad interna. Solo los clasificadores aprobados pueden formar parte del prototipo predictivo académico, conservando los papeles principal/secundario. Los no aprobados permanecen experimentales; K-means aporta perfiles descriptivos.

Los modelos aprobados se reajustan sobre 42.500 registros con configuración/umbral congelados. Se conservan los modelos exactos de 35.000 evaluados y no se atribuyen sus métricas al pipeline reajustado. `especificacion_fase6.json` contiene entradas, tipos, orden, validaciones, salidas, umbrales, rutas, versiones y restricciones. No se implementó dashboard.

**Confirmación externa independiente pendiente.** El CSV completo fue explorado; validación fija, prueba y exteriores anteriores son conocidos. Esta es la última iteración planificada, interna y exploratoria, no una cohorte nueva. Fórmula de generación de etiquetas y origen sintético sin confirmar. No se demuestra causalidad, diagnóstico, detección anticipada ni representatividad institucional. UNIFRANZ es la institución del equipo. No se autorizan decisiones clínicas, sanciones automatizadas ni intervenciones individuales basadas exclusivamente en los modelos.

## Reproducción y estado de cierre

**Fase 5, segunda iteración completa, ejecutada y verificada.** El nuevo notebook pasó desde raíz, carpeta de fase y copia limpia; las pruebas y recarga independiente constan en sus evidencias. No quedaron configuraciones pendientes del presupuesto congelado. El cierre académico no equivale a aprobar clasificadores ni a completar Fase 6.

Consultar README, manifiesto, verificación y notebook ejecutado de iteración 2. El cierre formal requiere que las pruebas y ejecución del notebook estén registradas, no solo crear archivos. El manifiesto separa resultados reproducibles de fechas/tiempos operativos. Los experimentos anteriores se verifican mediante sus archivos originales o instantáneas, sin modificar sus huellas.

Incidencias efectivamente detectadas y reparadas (sin repetir búsquedas ni cambiar configuraciones): `[{"issue":"make_scorer implicit pos_label=1 incompatible with textual labels in wrapper","resolution":"direct multiclass pipeline scorer, Macro F1 unchanged","resolved":true,"searches_repeated":0,"stage":"interpretation"},{"issue":"exact lookup of 0.60 failed after CSV float parsing in heatmap axes","resolution":"round-trip parsing and numerical-tolerance axis lookup; criteria unchanged","resolved":true,"searches_repeated":0,"stage":"figures"},{"issue":"a pandas mask evaluated C for tree rows before filtering the family","resolution":"safe parameter lookup with get(C); clean kernel rerun passed from both directories","resolved":true,"searches_repeated":0,"stage":"notebook narrative"}]`.

Referencias: [validación anidada](https://scikit-learn.org/1.7/auto_examples/model_selection/plot_nested_cross_validation_iris.html), [F-beta](https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.fbeta_score.html), [métricas](https://scikit-learn.org/1.7/modules/model_evaluation.html), [calibración](https://scikit-learn.org/1.7/modules/calibration.html).
