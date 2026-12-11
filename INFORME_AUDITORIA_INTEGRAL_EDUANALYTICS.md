# Auditoría integral de EduAnalytics

**Fecha de consulta y verificación local:** 2 de diciembre de 2026. **Revisión Git:** `fa714b73` en `main`, con cambios locales preexistentes de las Fases 5 y 6. **Dictamen general:** Conforme con observaciones para la entrega académica local.

## 1. Resumen ejecutivo

Las seis fases cuentan con entregables. La aplicación local sirve los doce módulos y muestra un KPI observado reproducible de **24,974 %**. Los dos pipelines integrados corresponden a la primera iteración de evaluación. Su recarga reproduce etiquetas y estimaciones guardadas de los 7.500 registros de confirmación. Ambos clasificadores mantienen su carácter experimental. K-means conserva su aprobación descriptiva con restricciones.

Se identificaron **18 hallazgos accionables y 4 observaciones informativas**. Las principales prioridades son actualizar el estado del proyecto en el documento general, delimitar las afirmaciones sobre detección temprana e intervención de tres entregables complementarios y separar la reproducción histórica de la verificación de la versión actual. Se reprodujeron dos defectos acotados de validación de entradas en la API. Las 31 pruebas existentes pasaron y la navegación en Chromium volvió a pasar.

El propósito analítico y académico está respaldado para el CSV auditado. Los criterios predictivos combinados siguen incumplidos. La confirmación externa y la prueba del contenedor permanecen pendientes. El funcionamiento en localhost se reprodujo en esta auditoría y el usuario también lo había confirmado.

## 2. Alcance y metodología

- Inventario recursivo desde la raíz, incluidos archivos rastreados y cambios locales preexistentes. Se excluyeron metadatos de Git, entornos virtuales, cachés, archivos intermedios ignorados, dependencias Swagger de terceros como ítems de análisis y resultados temporales de la auditoría. La entrega local de Swagger se probó por HTTP. El informe queda fuera del recuento de fuentes.
- Lectura de documentación, títulos, celdas, código y salidas de los notebooks. Validación con `nbformat`, análisis de sintaxis Python, contadores, rutas, errores guardados y referencias. Verificación de JSON, cabeceras y anchos de CSV, CRC de NPZ, lectura de imágenes y SHA-256 de todos los archivos inventariados. Para los binarios de modelos se verificaron huellas y se deserializaron los artefactos de uso necesarios.
- Recálculo independiente de conteos, muestras, estadísticos, métricas por clase y matrices a partir de etiquetas, predicciones y estimaciones almacenadas. Contraste de manifiestos, recibos, regla de selección, preprocesamiento y trazabilidad por `Student_ID` y `_row_id`. Revisión del código de ajuste, sin ejecutar los entrenamientos.
- Ejecución en memoria de los notebooks de Fases 1, 2 y 6 con un kernel nuevo cada uno. Pasaron 4, 20 y 4 celdas de código, respectivamente. No se guardaron esas salidas en los notebooks fuente. Las demás ejecuciones completas se excluyeron para preservar resultados, evitar ajustes y no regenerar artefactos. Se usó evidencia guardada y comprobaciones focalizadas con los pipelines existentes.
- Pruebas con Python 3.10.6, scikit-learn 1.7.2, Pandas 2.3.3, NumPy 2.2.6, Joblib 1.6.0, FastAPI 0.162.5, Uvicorn 0.54.0, Pydantic 2.14.4, Plotly 7.2.0, Playwright 1.65.3 y Pytest 9.2.0. `pip check` pasó. Se ejecutó `python -B -X utf8 -m pytest -q -p no:cacheprovider` en el entorno existente, con 31 pruebas aprobadas y un aviso de deprecación de TestClient. No se reconstruyó el entorno desde cero durante esta auditoría.
- Pruebas HTTP y Chromium sobre instancias temporales del servicio y la demo estática. Se leyeron las capturas de 1366 y 390 px. Se consultó el historial local y la ficha proporcionada de Kaggle. La consulta de metadatos oficiales no devolvió un cuerpo verificable en esta sesión, por lo que la licencia y la versión se atribuyen a la evidencia archivada. [Ficha de Kaggle](https://www.kaggle.com/datasets/ranaghulamnabi/ai-usage-and-student-academic-performance-analysis) · [Verificación de procedencia](docs/PROCEDENCIA_DATASET.md)
- Se excluyeron pruebas externas de alojamiento, validación institucional, reconstrucción de los entrenamientos, recalibración y reejecución de búsquedas. Docker no se pudo probar porque el daemon local no respondió. Las comprobaciones automatizadas de enlaces se circunscribieron a destinos locales y anclas documentales. No se realizó una auditoría independiente de accesibilidad WCAG, carga sostenida o seguridad para Internet.

## 3. Inventario documental

Las fases se asignan por el propósito de cada archivo y su relación con el flujo actual. **Vigente** identifica fuentes operativas o documentos de referencia actuales. **Complementario** identifica análisis fuera de la cadena principal. **Histórico** identifica resultados, protocolos y materiales conservados por su relación con una revisión, un experimento o una entrega. Los anexos A y B enumeran cada archivo, los grupos de dependencias y los enlaces sin destino.

La comparación byte a byte detectó **26 parejas idénticas** entre Markdown y notebooks. Veinticinco corresponden a copias de publicación o cortes históricos. El informe consolidado de Fase 5 y `informes/segunda_optimizacion.md` forman la única pareja de ese conjunto compuesta por dos archivos actuales. La presencia de la misma evidencia en un archivo operativo y una instantánea es legítima.

## 4. Resultados generales

| Revisión | Resultado |
|---|---:|
| Markdown revisados | 50 |
| Notebooks revisados | 35 |
| Otros archivos relevantes revisados | 10.843 |
| Total de archivos revisados | 10.928 |
| Tablas de predicciones verificadas y métricas agregadas cotejadas | 92 y 32 |
| Notebooks con celdas de código sin ejecutar, errores guardados, sintaxis inválida, contadores fuera de secuencia o rutas absolutas de equipo identificadas | 0 |
| Enlaces locales rotos en documentos actuales o complementarios | 4 ocurrencias, 2 hallazgos |
| Destinos no disponibles dentro de instantáneas parciales | 28 ocurrencias |
| Falsas alarmas de inspección estática de enlaces | 6 rutas montadas, accesibles en ejecución |
| Contradicciones | 4 |
| Omisiones | 6 |
| Otras inconsistencias accionables | 8 |
| Inconsistencias y omisiones, sin contar efectos repetidos | 18 |
| Hallazgos de severidad Crítica / Alta / Media / Baja / Informativa | 0 / 3 / 11 / 4 / 4 |

Las severidades se asignan por impacto sobre el análisis vigente. Las cuatro ocurrencias de enlaces rotos se contabilizan por ubicación, mientras que los hallazgos se agrupan por causa. De las 38 rutas inicialmente señaladas, seis eran recursos montados y 28 se encontraban en carpetas de archivo incompletas por diseño.

## 5. Auditoría de las fases CRISP-DM

| Fase | Entrada y procedimiento | Evidencia, decisión y continuidad |
|---|---|---|
| 1. Negocio | Contexto, problema, población, objetivos y alcance → objetivo de minería multiclase y KPI por etiquetas. | Prevalece la sección 4 del documento general, reproducida por Fase 1. La meta futura de reducción requiere intervención y medición comparable. C11 documenta criterios de finalización propios. Pasa a Fase 2 con preguntas sobre procedencia, circularidad y temporalidad. |
| 2. Datos | CSV original → EDA, calidad, distribución, asociaciones y comparación por etiquetas. | 50.000 × 16, procedencia y límites documentados. Cuatro controles básicos reproducidos: integridad, completitud, unicidad y categorías. La distinción entre valores extremos plausibles y errores se conserva al pasar a preparación. La exposición descriptiva al CSV completo condiciona la interpretación posterior de prueba. |
| 3. Preparación | CSV intacto → exclusión de identificador y objetivo de X, particiones estratificadas, catálogo y pipeline. | Ocho artefactos coinciden con sus huellas. Las transformaciones están encapsuladas. La predicción retrospectiva incluye GPA final y retención. Las huellas de cinco referencias de documentación y entorno corresponden a otra revisión, lo que bloquea el comando estrictamente histórico en la raíz actual. |
| 4. Modelado | Datos preparados → línea base y tres clasificadores con búsqueda, pliegues comunes y escenario de sensibilidad. | Se seleccionó la logística por Macro F1 en validación, se congeló la decisión y se registró la prueba interna de 7.500 filas. Random Forest es un comparador histórico. K-means se desarrolló por un flujo complementario, sin participar en esa selección. La magnitud de los falsos negativos motivó la siguiente fase. |
| 5. Evaluación | Predicciones de Fase 4 → diagnóstico retrospectivo y dos iteraciones controladas sobre entrenamiento, OOF exterior y confirmación fija. | Las familias se comparan con la misma referencia reajustada. El protocolo anidado vuelve a Modelado para revisar pesos, umbrales e hiperparámetros. Las dos iteraciones mantienen ambos clasificadores como experimentales. Se conserva la segmentación descriptiva. |
| 6. Despliegue | Datos, métricas y pipelines congelados → FastAPI, frontend, informes, simulador y demostración estática local. | Modelo y métrica compatibles con su protocolo. Los 12 módulos responden y los recorridos principales pasaron. Las incidencias de validación, interpretación de filtros y trazabilidad de pruebas se detallan en la matriz. Docker, publicación y confirmación externa siguen pendientes. |

**Identidad y alcance.** El título completo de referencia es “EduAnalytics: Análisis de patrones de uso de IA generativa y riesgo de burnout estudiantil”. UNIFRANZ corresponde a la institución del equipo de Minería de Datos, Grupo 5. Los cinco integrantes coinciden entre las fuentes principales y la aplicación, con una variación de tilde en Álvaro. El docente carece de fuente acreditada en el material revisado. La población operativa son los estudiantes universitarios representados por las filas del CSV. La única referencia vigente encontrada a secundaria delimita expresamente la no extrapolación. El alcance defendible es identificar patrones y perfiles retrospectivos y formular propuestas para evaluación futura. [Fase 1](wrangler/01_ENTENDIMIENTO_NEGOCIO/01_entendimiento_negocio.ipynb) · [Documento general](docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md)

**Criterios y procedencia documental.** El apartado `C11` de Fase 1 y el historial Git accesible no acreditan originalmente los números 0,78, 85 % y >0,60. El entregable grupal `C3` propone superar al Dummy en Macro F1. Su expresión «significativamente» no viene acompañada de una prueba de significación. Las metas numéricas figuran en el registro de Fase 5 como aspiraciones declaradas posteriormente por el responsable y se auditan por separado. No se localizó un Project Charter independiente que acredite esas cifras como originales. La decisión exploratoria de tolerar −0,005 de Macro F1 después de la primera iteración no modifica su dictamen. [Criterios de Fase 1](wrangler/01_ENTENDIMIENTO_NEGOCIO/01_entendimiento_negocio.ipynb) · [Cumplimiento de la primera iteración](wrangler/05_EVALUACION/informes/cumplimiento_objetivos.md) · [Nuevos criterios](wrangler/05_EVALUACION/informes/nuevos_criterios.md)

## 6. Auditoría documental y de notebooks

Se validaron los **35 notebooks**, incluidos los complementarios, grupales y archivados. Todos contienen contadores de ejecución secuenciales en las celdas de código no vacías y carecen de errores de salida guardados. Los problemas históricos de sintaxis del notebook maestro y de contador de Fase 4 no se reprodujeron. El informe de Fase 4 está presente en el árbol actual y en la instantánea de publicación. Los documentos generales y de procedencia existen en la copia examinada. Su estado de Git no permite asumir que la versión remota ya los contiene.

Las diferencias encontradas se concentran en la vigencia de conclusiones, referencias relativas y alcance de la evidencia. El notebook de Fase 3 contiene celdas que exportan particiones y manifiesto. Los notebooks y comandos de modelado históricos pueden escribir artefactos o ejecutar ajustes. Se revisaron sus dependencias y autenticidad de entradas y salidas, y se verificaron los capítulos de resultados sin repetir esos procedimientos. Los anexos registran qué archivos se revisaron en ejecución y cuáles se revisaron estáticamente. [Notebook maestro](docs/notebook_eduanalytics_md.ipynb) · [Artefactos de Fase 3](wrangler/03_PREPARACION_DATOS/artefactos/manifest.json) · [Reparaciones históricas](wrangler/05_EVALUACION/informes/auditoria_fase_4.md)

## 7. Datos, KPI y modelos

### Dataset y procedencia

El CSV local de punto y coma, `dataset/ai_student_impact_dataset (1).csv`, y la copia de `ENTREGABLES` tienen la misma huella SHA-256 `585c433cf9b447df6812c76dbb6732d2bb663689a7b595a9a4b5d777fea991d5`. El documento de procedencia registra la comparación semántica histórica con la versión 1 del original de Kaggle, separado por comas y publicado por `ranaghulamnabi` con el nombre mostrado `Coding expert G.N` y licencia declarada CC0. Su registro del 9 de octubre de 2026 acredita esa consulta histórica. Persisten sin acreditación independiente el método de recolección, temporalidad, autoría científica, naturaleza sintética o real y fórmula de `Burnout_Risk_Level`. [CSV](<dataset/ai_student_impact_dataset (1).csv>) · [Procedencia](docs/PROCEDENCIA_DATASET.md)

| Etiqueta original | Traducción | n | Porcentaje exacto |
|---|---|---:|---:|
| Low | Bajo | 16.369 | 32,738 % |
| Medium | Medio | 21.144 | 42,288 % |
| High | Alto | 12.487 | **24,974 %** |
| Total | | 50.000 | 100,000 % |

Hay cero nulos y cero filas duplicadas completas. Los 50.000 identificadores son únicos. El KPI observado es `100 × 12.487 / 50.000`. La interfaz expone por separado el denominador del filtro y el KPI global, y devuelve KPI nulo para un subconjunto vacío. Las predicciones tienen su propio protocolo y denominador.

La suma de horas semanales para High es 189.987,50. Su media es **15,21482341635300712741250901** h/semana. A dos decimales da **15,21**, tanto con redondeo habitual al más cercano como con `ROUND_HALF_UP`. Low da **4,64** y Medium **7,35**. El valor histórico de 15,22 quedó documentado como discrepancia ya corregida. En la versión actual de la tabla general coinciden **18 de 18 medias** recalculadas, incluidas 3,36 para dependencia de Medium y 3,40 para GPA final de Low. 24,97 % es una presentación redondeada de 24,974 %. [Documento general, sección 18](docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md) · [Fase 2](wrangler/02_COMPRENSION_DATOS/02_comprension_datos_eda.ipynb)

| Variable | Lectura y significado | Dominio observado |
|---|---|---|
| `Student_ID` | Entero, identificador para trazabilidad | 100001–150000 |
| `Major_Category` | Texto, área académica | Arts, Business, Humanities, Medical, STEM |
| `Year_of_Study` | Texto, año o nivel académico | Freshman, Sophomore, Junior, Senior, Graduate |
| `Pre_Semester_GPA` | Decimal, GPA inicial | 1,183–3,998 |
| `Weekly_GenAI_Hours` | Decimal, horas semanales de IA | 0–40 |
| `Primary_Use_Case` | Texto, finalidad principal de uso | Copywriting/Drafting, Debugging/Troubleshooting, Direct_Answer_Generation, Ideation, Summarizing_Reading |
| `Prompt_Engineering_Skill` | Texto, habilidad de prompts | Beginner, Intermediate, Advanced |
| `Tool_Diversity` | Entero, cantidad de herramientas | 1–5 |
| `Paid_Subscription` | Booleano, suscripción pagada | False, True |
| `Traditional_Study_Hours` | Decimal, horas semanales de estudio tradicional | 1–35,86 |
| `Perceived_AI_Dependency` | Entero ordinal, dependencia percibida | 1–10 |
| `Institutional_Policy` | Texto, política institucional | Actively_Encouraged, Allowed_With_Citation, Strict_Ban |
| `Anxiety_Level_During_Exams` | Entero ordinal, ansiedad en exámenes | 1–10 |
| `Post_Semester_GPA` | Decimal, GPA final | 1–4 |
| `Skill_Retention_Score` | Decimal, puntuación de retención | 10,78–100 |
| `Burnout_Risk_Level` | Texto, objetivo categórico | Low, Medium, High |

Los controles IQR × 1,5 reproducen 2.583 casos extremos en horas de IA, 161 en estudio tradicional, 190 en dependencia, 328 en GPA inicial, 346 en GPA final, 216 en retención y cero en ansiedad y diversidad de herramientas. Son conteos por variable y pueden solaparse. Los extremos plausibles se conservaron. El análisis descriptivo excluye el identificador de las correlaciones sustantivas. Se contrastaron medias, categorías y el cálculo Pearson para GPA inicial–final (`r ≈ 0,927`) y Spearman para las relaciones de horas, dependencia y ansiedad según su escala. [Diccionario](docs/DICCIONARIO_DATOS.md) · [EDA](wrangler/02_COMPRENSION_DATOS/02_comprension_datos_eda.ipynb)

### Particiones y flujo de preparación

| Partición | Registros | Low | Medium | High |
|---|---:|---:|---:|---:|
| Entrenamiento | 35.000 | 11.458 | 14.801 | 8.741 |
| Validación fija | 7.500 | 2.455 | 3.172 | 1.873 |
| Prueba histórica | 7.500 | 2.456 | 3.171 | 1.873 |

Las tres particiones mantienen orden y huellas, reconstruyen exactamente el original y no comparten identificadores. El manifiesto registra estratificación por el objetivo y semilla 42 para ambas divisiones. El pliegue exterior es el registrado en Fase 4, 5 × 7.000 posiciones, con los mismos registros y asignaciones en las dos iteraciones de Fase 5. La selección interior utiliza tres pliegues estratificados. El escenario de 12 variables quita solo el GPA final y la puntuación de retención. Ambos escenarios excluyen `Student_ID`, `_row_id` y el objetivo. La codificación one-hot ignora categorías desconocidas, los booleanos se convierten de forma uniforme y el escalado numérico corresponde a logística. El ajuste dentro de cada pliegue está respaldado por el código de pipelines y los recibos históricos. La posible circularidad de la etiqueta sigue como incertidumbre científica. [Manifiesto](wrangler/03_PREPARACION_DATOS/artefactos/manifest.json) · [Preparación](wrangler/03_PREPARACION_DATOS/03_preparacion_datos.ipynb)

### Revisión de huellas y métricas

Se verificaron **114** entradas de manifiesto del experimento `3db94eb69df3c875`, **1.698** de `4eed4b60785c35d4` y **9.031** de `ac56acd954f89171`. Todas coinciden al usar la instantánea correspondiente para cuatro entradas de la primera iteración y una de la segunda. Esta comprobación distingue integridad histórica de vigencia documental. Se verificaron 92 tablas de predicciones y se cotejaron 32 conjuntos de métricas agregadas, incluidas matrices y métricas por clase.

En un proceso nuevo, la recarga directa del Joblib de Fase 4 reprodujo exactamente las etiquetas y probabilidades de sus 7.500 registros de prueba histórica, sin ajuste. Se respetó el orden nativo de clases High, Low, Medium al alinear las columnas. El worker histórico de recarga había quedado bloqueado por su misma dependencia de la huella del README. La recarga dirigida de I2 reprodujo exactamente predicciones, probabilidades y métricas de los seis pipelines evaluados en confirmación, incluidos ambos escenarios.

La matriz de confusión se usa con filas de etiqueta real y columnas de estimación, ambas en orden Low, Medium, High. Accuracy es la diagonal sobre el total. Balanced Accuracy es el promedio de recalls por clase. Macro F1 es el promedio aritmético del F1 de las tres clases. Para High se calcularon Precision `TP/(TP+FP)`, Recall `TP/(TP+FN)` y F2 `5TP/(5TP+4FN+FP)`, equivalente a `5PR/(4P+R)`. En Dummy se usa la política documentada de cero al no haber predicciones High. El ARI compara particiones ajustando por coincidencias al azar y silhouette describe cohesión y separación.

**Fase 4, validación fija de 7.500 registros, escenario principal**

| Modelo | Macro F1 | Accuracy | Precision H | Recall H | F2 H | FN H | FP H |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dummy | 0,198151 | 42,29 % | 0,00 % | 0,00 % | 0,000000 | 1.873 | 0 |
| Árbol | 0,533385 | 52,57 % | 62,24 % | 52,80 % | 0,544544 | 884 | 600 |
| Logística | 0,534845 | 53,37 % | 66,39 % | 47,68 % | 0,505262 | 980 | 452 |
| Random Forest | 0,534054 | 53,15 % | 66,38 % | 48,80 % | 0,515278 | 959 | 463 |

**Fase 4, prueba histórica interna de 7.500 registros.** La logística ganadora (L2/L-BFGS, `C=100`, sin ponderación, argmax) fue reajustada sobre 42.500 registros. Obtuvo Macro F1 **0,534332**, Accuracy **53,52 %**, Precision High **66,61 %**, Recall High **45,27 %**, F2 High **0,483742**, 848 High acertados, 1.025 FN y 425 FP. La prueba fue reservada en ese protocolo y su resultado ya era conocido para Fase 5. El CSV completo había sido explorado en Fase 2. [Informe de Fase 4](wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md)

**Fase 5, predicciones OOF exteriores de 35.000 registros, escenario principal**

| Iteración/modelo | Macro F1 | Precision H | Recall H | F2 H | FN H | FP H |
|---|---:|---:|---:|---:|---:|---:|
| Referencia logística común | 0,539570 | 67,72 % | 47,35 % | 0,503822 | 4.602 | 1.973 |
| I1 · Árbol | 0,522571 | 64,33 % | 48,67 % | 0,511581 | 4.487 | 2.359 |
| I1 · Logística | 0,539495 | 61,04 % | 54,98 % | 0,560964 | 3.935 | 3.067 |
| I2 · Árbol | 0,528195 | 63,54 % | 50,83 % | 0,529483 | 4.298 | 2.549 |
| I2 · Logística | 0,538958 | 60,22 % | 56,30 % | 0,570405 | 3.820 | 3.251 |

**Fase 5, confirmación interna histórica de 7.500 registros, escenario principal**

| Iteración/modelo | Macro F1 | Accuracy | Balanced Accuracy | Precision H | Recall H | F2 H | FN H | FP H |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Referencia logística común | 0,534845 | 53,37 % | 52,21 % | 66,39 % | 47,68 % | 0,505262 | 980 | 452 |
| I1 · Árbol | 0,533385 | 52,57 % | 53,09 % | 62,24 % | 52,80 % | 0,544544 | 884 | 600 |
| I1 · Logística | 0,534326 | 52,97 % | 52,67 % | 61,48 % | 53,34 % | 0,547878 | 874 | 626 |
| I2 · Árbol | 0,528369 | 52,05 % | 52,35 % | 62,88 % | 51,74 % | 0,536367 | 904 | 572 |
| I2 · Logística | 0,533938 | 52,81 % | 52,98 % | 59,36 % | 56,54 % | 0,570828 | 814 | 725 |

La nueva logística detectó 166 High más y generó 273 FP adicionales respecto de la referencia en confirmación. Su Precision High quedó por debajo del 60 %. El árbol de I2 perdió 0,006476 de Macro F1 en confirmación, por encima de la tolerancia de 0,005, y su selección interior final tampoco fue factible. El árbol de I1 y la logística de I1 cumplen Precision High ≥60 % y mejoran Recall frente a su referencia en confirmación, con pérdidas de F1 que los excluyen por el criterio de pérdida cero. F2 de la primera iteración se presenta como recálculo descriptivo. No se usó para seleccionar en esa iteración. En el escenario de 12 variables no cambia el dictamen ni se acredita anticipación. La logística I2 en confirmación alcanza Macro F1 0,534757 y Precision High 59,16 % en ese escenario.

### Identidad de los artefactos integrados

| Componente | Artefacto y configuración comprobada | Verificación |
|---|---|---|
| Árbol experimental | `4eed4b60785c35d4/confirmacion/principal_arbol.joblib`. Gini, profundidad 5, hoja mínima 10, división mínima 2, `ccp_alpha=0`, sin ponderación, semilla 42 y argmax. | Coinciden probabilidades y predicciones de 7.500 registros y las métricas de API. 63 nodos y 32 hojas. |
| Logística experimental | `4eed4b60785c35d4/confirmacion/principal_logistica.joblib`. L-BFGS/L2, `C=1`, pesos High×2, Low×1, Medium×1. High si `P(High) ≥ 0,55`. En los demás casos elige entre Low y Medium. | Coinciden probabilidades y predicciones de 7.500 registros y las métricas de API. La salida preserva la regla evaluada. |
| K-means descriptivo | Escalador y K-means de `4eed4b60785c35d4/kmeans/`. 3 perfiles, 6 variables, semilla 42, 20 inicializaciones. | 50.000 asignaciones reproducidas sin ajuste. Silhouette 0,163155436 sobre 10.000 muestras. ARI histórico 0,976717–0,981335. |

Para contrastar, I2 congeló como candidato diagnóstico un árbol entropy, profundidad 5, hoja mínima 50, división mínima 10, `ccp_alpha=0,0001`, High×1,25 y argmax. La logística I2 usa `C=10`, High×2 y umbral 0,52. El catálogo no confunde esos modelos con los de I1. Las matrices de confirmación de los artefactos desplegados son **árbol** `[[1448, 911, 96], [1162, 1506, 504], [253, 631, 989]]` y **logística** `[[1185, 1170, 100], [857, 1789, 526], [155, 719, 999]]`. Se verificó su orientación y correspondencia con la API. Las tablas de importancia, coeficientes, reglas y métricas de fiabilidad se ubican en el experimento de origen. Sus magnitudes se interpretan como propiedades de los modelos y del conjunto de evaluación. [Fase 5 consolidada](wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md) · [Catálogo](app/repository.py) · [Dictamen de I2](wrangler/05_EVALUACION/informes/decision_despliegue_iteracion_2.md)

El perfil con mayor uso de IA incluye 9.765 filas (**19,53 %** del CSV), 5.849 High (**46,84 %** de todos los High) y **59,90 %** de High dentro del perfil. La proporción interna es ≈2,40 veces el KPI observado. Los indicadores tienen denominadores distintos. La media de silhouette coincide con las filas de la muestra archivada. Con dos grupos, la tabla histórica muestra un silhouette mayor (0,241196). Se conservaron tres para la interpretación descriptiva, según el protocolo de evaluación. Los ARI se verificaron contra metadatos y tabla de estabilidad, sin repetir las inicializaciones. La separación débil es compatible con alta estabilidad de asignaciones entre esas semillas. El agrupamiento se construyó sin usar la etiqueta y se cruzó con ella después. [Evaluación de K-means](wrangler/05_EVALUACION/informes/evaluacion_kmeans.md)

## 8. Auditoría de la aplicación

| Módulo | Comprobación sobre la versión local | Observación |
|---|---|---|
| Dashboard | Conteos, KPI, medias por grupos y 8,43 h/semana globales frente al CSV. | El titular de 15,21 h semanales en High coincide con el cálculo. |
| Exploración | Diccionario de 16 variables, dispersión, correlación y calidad. Gráficos muestrales etiquetados. | El método Spearman no aparece en el panel del heatmap. |
| Análisis segmentado | Filtros combinados, nulos de resultados vacíos, denominador propio y KPI global conservado. | Seleccionar solo High produce 100 % en el subconjunto. |
| Árbol | Modelo de origen, matriz, ruta de árbol e importancias contrastados. | Visualización por niveles, reglas y nodos expandibles. |
| Logística | Pipeline, coeficientes y estimaciones por clase con umbral 0,55. | El alcance experimental y los límites de las estimaciones se preservan. |
| Simulador | Ejemplos sin ID, manual, CSV, descarga. | Dos entradas inválidas requieren corrección de la API. |
| K-means | Tres perfiles, centroides, conteos y tres denominadores. | Los textos de ARI reproducen la evidencia a la precisión mostrada. |
| Evaluación | Matrices y métricas de los modelos integrados, protocolos separados y Random Forest histórico. | La vista de historial omite métricas disponibles. |
| Recomendaciones | Reglas agregadas reproducibles y trazables. Activación del perfil con 9.765 registros y 59,90 % High. | El umbral de 30 es una regla de presentación, sin significado clínico. |
| Exportación | CSV y HTML probado en navegador. CSV, JSON y HTML en las pruebas parametrizadas de la API. | Reportes agregados y sin identificador de estudiante. |
| Metodología | Seis fases en orden, KPI, distribución, particiones y mención de dos regresos a Modelado. | Evidencia visual y navegación por fase parciales. |
| Acerca | Logotipo, equipo, institución, curso, grupo, fuente y limitaciones. | Docente omitido sin evidencia acreditada. Título corto en interfaz. |

Chromium recorrió las doce rutas, comprobó el dashboard en **1920, 1366, 1024, 768 y 390 px**, y ejecutó los recorridos de exploración, filtros, recomendaciones, ejemplos, manual, CSV, exportación y demo estática bajo un subdirectorio. Registró cero errores de consola y cero solicitudes externas. La comprobación offline bloqueó recursos que no pertenecían a los servidores locales de prueba. El recorrido multiancho se refiere al dashboard. La comprobación de navegación y sus flujos no evalúa todos los módulos en cada resolución. `/docs`, `/openapi.json`, Plotly y Swagger respondieron localmente. Las capturas históricas describen la corrida de entrega. La evidencia de auditoría se generó de forma aislada. [Manual de usuario](wrangler/06_DESPLIEGUE/MANUAL_USUARIO.md) · [Evidencia de navegador de la entrega](wrangler/06_DESPLIEGUE/artefactos/navegador.json)

El backend responde con FastAPI sin autenticación, sirve recursos locales y usa fuentes por catálogo. Los endpoints de exportación y simulación se probaron con datos sintéticos de formulario o ejemplos del CSV autorizados por el propio flujo. Se corroboraron restricciones de CSV, protección de fórmulas y validez de categorías en las pruebas disponibles. La receta Docker y el generador estático existen. El daemon Docker no respondió, por lo que esta auditoría no certifica build, arranque ni operación de un contenedor. No se observó evidencia local de publicación efectiva. [Manual técnico](wrangler/06_DESPLIEGUE/MANUAL_TECNICO.md) · [Alojamiento](deployment/README.md)

## 9. Matriz de trazabilidad

| Elemento | Fuente que debe prevalecer | Archivos o medios relacionados | Evidencia y estado |
|---|---|---|---|
| Identidad y objetivo general | Sección 4 del documento general, con alcance de Fase 1 `C3` | README, maestro, Acerca, informe final | Equipo y objetivo trazables. Variantes de título y tilde pendientes. |
| Problema, objetivos específicos y público | Fase 1 `C2–C6` y secciones de negocio del documento general | Metodología web, README | Propósito retrospectivo claro. Materiales grupales sobresalen del alcance en algunas conclusiones. |
| Dataset, licencia y población | CSV, manifiesto de Fase 3 y `docs/PROCEDENCIA_DATASET.md` | EDA, backend, copia grupal | Datos locales y equivalencia de copias verificados. Licencia y versión respaldadas históricamente. |
| KPI global y subconjuntos | Conteo directo desde CSV y agrupaciones ejecutadas sobre el filtro | Fase 1, Fase 2, dashboard, exportación | Verificados. Etiquetas, resúmenes de predicción y métricas tienen denominadores propios. |
| Diccionario | `docs/DICCIONARIO_DATOS.md` para significados y traducciones, CSV para dominio observado | Fase 2, esquema de API, simulador | 16 variables. Escalas e instrumentos quedan limitados a lo acreditado. |
| Resultados EDA | Fase 2 y el CSV de entrada | Documento general, maestro, dashboard | Conteos, medias, rangos y IQR reproducidos. |
| Preparación y particiones | Manifiesto y lector/pipelines de Fase 3 | CSV preparados, split, código de modelado | Integridad y disjunción verificadas. Verificador documental histórico falla en la raíz vigente. |
| Modelos e hiperparámetros | Manifiestos, protocolos congelados y artefactos de Fase 4 y 5 | README de fases, tablas de búsqueda, pipelines | Identidad y configuraciones verificadas en los experimentos correspondientes. |
| Métricas y matrices | Tablas de predicciones, etiquetas y archivos de resultados de cada protocolo | Informes, notebooks, API y frontend | Recálculo y coincidencia. Vista histórica parcial. |
| Aceptación y evaluación | `criterios_aceptacion.json`, `criterios_cumplimiento.json` y `seleccion_final.json` por iteración | Fase 5, metas aspiracionales, catálogo de despliegue | Dos clasificadores no aprobados. Metas aspiracionales posteriores documentadas. |
| Modelos desplegados | Manifiesto de I1, catálogo `app/repository.py` y ficha de Fase 6 | API, simulador, artefactos Joblib | Pipelines exactos, umbral 0,55 y métricas reproducidos. |
| Segmentación | Asignaciones, scaler, K-means y métricas verificadas de I1 | Notebook complementario, informes y API | Descriptiva, tres perfiles, separación limitada. |
| Arquitectura y pruebas | Código real de `app/`, `deployment/` y `tests/` y evidencias de ejecución | README, manuales, mantenimiento y JSON de Fase 6 | Servicio local comprobado. Cobertura de vinculación de evidencias y Docker pendientes. |
| Conclusiones y límites | Dictámenes por experimento, informe final de Fase 6 y sección de procedencia | Aplicación, README, antecedentes históricos | Alcance académico cumplido. Validez externa, detección anticipada, causalidad, diagnóstico y reducción de KPI sin demostrar. |

## 10. Matriz de hallazgos

| ID | Severidad | Categoría | Fase | Archivo y ubicación | Hallazgo | Evidencia y referencia | Corrección propuesta | Prioridad | Estado |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | Alta | Contradicción | 1/4/5/6 | docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md §§20, 22 y 30, ll. 552, 607–609 y 752 | Presenta construcción de clasificadores y segmentación como futura y termina con Fase 6 «sin dashboard». | README §Aplicación académica local, catálogo, doce rutas y prueba de Chromium. El «sin dashboard» sí es válido en el dictamen de Fase 5 al corte histórico. | Separar líneas originalmente propuestas del estado actual y enlazar Fase 6 y ambos dictámenes. | Alta | Abierto, sin cambios |
| A02 | Alta | Contradicción | 1/4 | ENTREGABLES/edu_analitycs_Regresion_Logistica.ipynb C4, C16, C24; edu_analitycs_arbol_decision_clasificacion.ipynb C4, C26; h3_03_evaluacion1_grupal_proyecto_crisp.ipynb C16, C31, C34 | Atribuye alerta temprana, factores protectores y amplificación del estrés. El árbol sugiere canalización automática a partir de 12 horas y el grupal plantea alarma similar. La logística llama independiente a la prueba interna. | Fase 1 §3 establece retrospectividad. Se usaron GPA final y retención. Las particiones provienen de un mismo CSV ya explorado. Evaluación y Fase 6 rechazan intervenciones individuales y no acreditan causalidad ni un umbral de horas operativo. | Rotular el propósito histórico desde el README. En versiones de presentación futura, reinterpretar coeficientes y divisiones como resultados del modelo, y acotar la independencia a la reserva interna. | Alta | Abierto, sin cambios |
| A03 | Alta | Error técnico | 3/6 | tools/verificar_proyecto.py ll. 92–93; README.md l. 174; docs/ENTORNO_PROYECTO.md ll. 46–48 | El comando conservado exige las huellas de todas las referencias del manifiesto histórico. | Ejecución sin flags: AssertionError Referencia desactualizada: README.md. Cinco referencias actuales difieren de las de Fase 3. Los ocho artefactos de preparación sí coinciden con sus huellas. La auditoría histórica ya distinguía el contexto aislado en e7d0cf0a. | Etiquetar el comando como histórico y dar una ruta inequívoca para comprobar entradas y entorno vigentes. Conservar manifiestos y copias de cada contexto. | Alta | Abierto, sin cambios |
| A04 | Media | Contradicción | 1/4/5 | docs/notebook_eduanalytics_md.ipynb C1, C48, C54 y C57 | Presenta la logística C=100 como «ganador oficial del proyecto» y la pérdida cero sin subrayar que es de la primera iteración; llama «validación independiente» a una evaluación interna en C48. | C54 se basa en el experimento de Fase 4 y su métrica es correcta. El catálogo de Fase 6 usa C=1, umbral 0,55, y Fase 5 I2 usa tolerancia 0,005. C59 sí aclara el límite externo. | Calificar cada declaración con fase, corte, protocolo y tipo de muestra. Enlazar las dos decisiones de Fase 5 y el catálogo de Fase 6. | Media | Abierto, sin cambios |
| A05 | Baja | Enlace | 2/4 | edu_analitycs_clusterizacion_kmeans.ipynb C24, l. 26 | El enlace relativo a h4_1_kmeans_ejemplo.ipynb carece de destino en HEAD. | Comprobación por ruta y git log: hay historial del nombre de ejemplo, pero el archivo no está presente en la raíz actual. | Enlazar la revisión histórica del ejemplo o la referencia vigente adecuada. | Baja | Abierto, sin cambios |
| A06 | Baja | Enlace | 2 | docs/notebook_eduanalytics_md.ipynb C6, l. 9; tools/presentacion_eduanalytics_h2.html l. 242; tools/reportes_analisis_dataset_principal.html l. 41 | Tres referencias a docs/PROCEDENCIA_DATASET.md se resuelven desde una ubicación distinta de la raíz. | El documento de procedencia existe. Sus rutas correctas son PROCEDENCIA_DATASET.md desde docs y ../docs/PROCEDENCIA_DATASET.md desde tools. | Ajustar las tres rutas y hacer una revisión de enlaces desde GitHub vista local o un servidor adecuado. | Baja | Abierto, sin cambios |
| A07 | Media | Error técnico | 6 | app/main.py ll. 163–192, especialmente l. 172 | El parseo de la cabecera se hace antes del bloque que captura csv.Error. | Un archivo CSV de cabecera con comillas sin cerrar, en UTF-8 y con declaración académica, produjo HTTP 500 y mensaje genérico. Un error de parseo en las filas sí entra al manejo 422. | Capturar errores de cabecera de la misma forma y probar el caso con TestClient. | Media | Abierto, sin cambios |
| A08 | Media | Error técnico | 6 | app/main.py l. 44 y POST /api/v1/simulation | Literal[True] acepta también un número JSON 1 en esta versión de Pydantic. | TestClient obtuvo HTTP 200 con acknowledged: 1. La documentación exige confirmar el uso académico y la interfaz envía true. | Validar el tipo booleano estricto y la confirmación afirmativa. Añadir casos de prueba para ausencia, false, 1 y true. | Media | Abierto, sin cambios |
| A09 | Media | Omisión | 5/6 | app/frontend/app.js ll. 255–264; app/services.py función history | La historia separa protocolos y explica F2. La tabla omite F2 y Accuracy, incluso donde están disponibles. | La API devuelve 12 filas I2 con F2 y 12 de I1 sin ese campo. El recálculo de I1 se puede contrastar con predicciones conservadas. Las tarjetas actuales muestran F2. | Mostrar columnas de Accuracy y F2 por protocolo cuando existan. Identificar los valores recalculados y los no registrados originalmente. | Media | Abierto, sin cambios |
| A10 | Media | Omisión | 6 | app/main.py ll. 83–92; app/frontend/app.js ll. 297–306 | La línea de vida contiene las seis fases, evidencia visual concentrada en Fases 1–3, dos enlaces al panel de evaluación y un enlace general al repositorio. El retorno Modelado–Evaluación aparece solo en texto. | Contraste de las tarjetas renderizadas con Fases 4–6, pruebas históricas y plan de mantenimiento. Cada fase tiene pregunta y decisión, con evidencia de profundidad desigual. | Enlazar fuentes canónicas por fase y hacer visible la iteración, un resultado representativo y el traspaso al siguiente paso. Aprovechar el diseño actual. | Media | Abierto, sin cambios |
| A11 | Media | Omisión | 6 | tools/verificar_despliegue.py ll. 64–74 y 83–94; artefactos/navegador.json | El verificador acepta una captura con status pass almacenado y registra huellas actuales de recursos, sin vincular la captura con el código que la produjo. | El JSON de navegador no incluye revisión ni huellas. app/main.py y config.js no están en la lista de recursos. El navegador se volvió a comprobar en esta auditoría con resultado satisfactorio. | Vincular evidencia de navegador y código, capturar fecha y alcance, comprobar vigencia y actualizar solo el nuevo registro de pruebas. | Media | Abierto, sin cambios |
| A12 | Informativa | Vigencia | 2/6 | tools/reportes_analisis_dataset_principal.html ll. 7–9; docs/ENTORNO_PROYECTO.md §Materiales HTML | El reporte didáctico anterior obtiene Chart.js, Tailwind y fuentes desde servicios externos. | La dependencia está declarada en entorno y el navegador del producto cerró con cero solicitudes externas. El reporte antiguo se sirve por un flujo separado. | Conservar la distinción entre reporte complementario conectado y aplicación offline al compartir los materiales. | Seguimiento | Observación documentada |
| A13 | Informativa | Cobertura | 6 | deployment/Dockerfile y deployment/README.md; INFORME_PRUEBAS.md l. 9 | La receta de contenedor existe y la prueba está documentada como pendiente. | docker version no consiguió conexión con el daemon en la sesión. El servicio FastAPI y la demo estática sí se verificaron de forma local. | Ejecutar build, arranque y smoke tests en un entorno con daemon autorizado antes de declarar validación del contenedor. | Seguimiento | Observación documentada |
| A14 | Baja | Omisión | 1/6 | app/main.py ficha project, README.md §Presentación | Acerca utiliza un título corto de proyecto. El README escribe Alvaro y el frontend Álvaro. El grupo aparece en Acerca y en el encabezado del dashboard. | El título completo se encuentra en el documento general y la Fase 1. Los cinco integrantes corresponden al mismo equipo. | Usar la ficha institucional oficial, conservar título corto solo como etiqueta de pantalla y verificar la grafía preferida con el equipo. | Baja | Abierto, sin cambios |
| A15 | Baja | Redundancia | 5 | wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md e informes/segunda_optimizacion.md | Dos vistas actuales de I2 tienen contenido byte a byte idéntico. | Comparación SHA-256 en el inventario. Las otras parejas corresponden a instantáneas o publicación. | Designar una referencia canónica para futuras ediciones y conservar las copias bajo su función histórica. | Baja | Abierto, sin cambios |
| A16 | Informativa | Archivo histórico | 4/5/6 | Instantáneas publicacion y historico detalladas en el anexo B | Las copias conservan enlaces a archivos del árbol completo o del contexto original. | 28 ocurrencias no resueltas dentro de los paquetes parciales. Se distinguen de los cuatro enlaces de documentos actuales y de los seis assets montados. | Identificar los paquetes como instantáneas parciales allí donde se enlacen. Conservar sus contenidos y hashes. | Seguimiento | Observación documentada |
| A17 | Informativa | Fuente de criterio | 1/5 | Fase 1 C11; informes/cumplimiento_objetivos.md; entregable grupal C3 | Las metas 0,78, 85 % y >0,60 están documentadas como declaradas después. No se localiza Charter original independiente y el criterio grupal usa «significativamente» sin prueba estadística. | Referencias de Fase 1 y lectura del historial. La ventaja sobre Dummy es descriptiva y la regla de aprobación de cada iteración está documentada aparte. | Adjuntar acta si existe, preservar la separación y calificar «significativamente» cuando se cite como resultado. | Seguimiento | Observación documentada |
| A18 | Media | Omisión | 2/6 | app/services.py ll. 95–102; app/frontend/app.js ll. 133–139 | La vista de calor de correlaciones no nombra el método que calcula el backend. | json_corr usa Spearman. Fase 2 y su informe distinguen coeficientes según escala, incluidos análisis con Pearson. | Etiquetar método, muestra y unidad de análisis en el gráfico y las exportaciones que lo incluyan. | Media | Abierto, sin cambios |
| A19 | Media | Error técnico | 6 | app/main.py ll. 219–223; deployment/Dockerfile l. 9 | El endpoint de salud devuelve HTTP 200 en modo degraded y el HEALTHCHECK Docker comprueba solo que urlopen no falle. | Con fallo controlado de carga de ambos modelos en memoria, TestClient obtuvo 200 con status=degraded y ambos modelos false. La comprobación del contenedor sigue pendiente. | Diferenciar liveness de disponibilidad de modelos o validar el campo status en el comando. Definir cuándo se espera modo degradado en el plan. | Media | Abierto, sin cambios |
| A20 | Media | Contradicción | 3/6 | docs/ENTORNO_PROYECTO.md §§Python y dependencias, Selección del kernel, Verificación ejecutable | La descripción inicial atribuye 66 pines al lock vigente y refiere al cuaderno maestro como si estuviera en raíz. La nota posterior actualiza la ruta pero se detiene en Fase 5. | El lock actual tiene 90 pines y el lock histórico de Fase 3 66. El notebook vigente está en docs. README y manual técnico registran app y dependencias de Fase 6. | Separar contexto histórico del entorno vigente y remitir a un único procedimiento de instalación, notebooks y pruebas. | Media | Abierto, sin cambios |
| A21 | Media | Error metodológico | 2/6 | app/main.py función recommend; app/services.py ll. 224–238 | La recomendación dinámica de proporción elevada se activa cuando el propio filtro selecciona Burnout_Risk_Level=High. | POST /recommendations devolvió la regla segment con n=12.487, KPI del subconjunto 100 % y KPI global 24,974 %. La diferencia era consecuencia necesaria del filtro. | Conservar la visualización del filtro y contextualizar o inhibir la inferencia comparativa de la regla cuando la selección condiciona por el objetivo. Añadir un caso de prueba para filtros de hábitos sin seleccionar la etiqueta. | Media | Abierto, sin cambios |
| A22 | Media | Omisión | 6 | app/main.py ll. 104–131; app/frontend/app.js ll. 280–295 | Para dashboard y análisis filtrado, el CSV exportado contiene las tres filas de etiqueta y omite medias, medianas, contexto de filtros y línea base. JSON y HTML contienen más datos. | export_payload selecciona data['classes'] para CSV. La prueba del filtro vacío devolvió solo label,count,percent con sus tres etiquetas. El manual no especifica el contrato por formato. | Documentar el contenido de cada formato y dar opción de exportar estadísticas filtradas con su contexto si se requiere un CSV reutilizable. | Media | Abierto, sin cambios |

### Impacto y alcance de cada hallazgo

| ID | Impacto | Archivos relacionados |
| --- | --- | --- |
| A01 | El principal documento general puede producir una presentación incorrecta del estado de las fases. | README.md, docs/notebook_eduanalytics_md.ipynb, INFORME_FINAL_PROYECTO.md |
| A02 | Riesgo de recomendar una intervención individual sin validez temporal, clínica o institucional. | README.md §Documentación complementaria, Fase 1 C3, diccionario, dictámenes de Fase 5 |
| A03 | El flujo documentado de verificación falla en una copia actual correcta y puede confundirse con corrupción del dataset. | Artefactos Fase 3, auditoria_fase_4.md, archivos históricos de requisitos |
| A04 | Puede confundirse el ganador histórico de la Fase 4 con un modelo aprobado o con el artefacto actual. | INFORME_FASE4_MODELADO.md, INFORME_FINAL_FASE_5.md, app/repository.py |
| A05 | Dificulta recuperar el material didáctico de origen sin afectar los perfiles. | Fase 5, evaluacion_kmeans.md |
| A06 | La referencia científica es válida y actualmente inaccesible a través de estos tres enlaces. | docs/PROCEDENCIA_DATASET.md, docs/ENTORNO_PROYECTO.md |
| A07 | El visitante recibe un fallo interno ante un error que puede corregir en su archivo. | tests/test_deployment.py, MANUAL_TECNICO.md, simulador CSV |
| A08 | El contrato de un cliente directo admite un valor diferente del mostrado en el esquema. | tests/test_deployment.py y MANUAL_USUARIO.md |
| A09 | Dificulta evaluar el intercambio entre F1, precisión y cobertura a través de las iteraciones. | comparacion_iteraciones.md, API de historial, demo estática |
| A10 | El relato transmite el proceso pero ofrece un acceso parcial a sus evidencias y a las decisiones iterativas. | Fases 4 y 5, INFORME_PRUEBAS.md, PLAN_MANTENIMIENTO.md |
| A11 | Un cambio futuro podría conservar una prueba vieja como aparentemente vigente. | tools/probar_navegador_despliegue.py, INFORME_PRUEBAS.md, verificacion.json |
| A12 | Evita atribuir a la aplicación una dependencia de un informe complementario. | tools/presentacion_eduanalytics_h2.html, deployment/README.md |
| A13 | Límite de evidencia del empaquetado. El dictamen de localhost es independiente. | PLAN_DESPLIEGUE.md y MANUAL_TECNICO.md |
| A14 | Menor coherencia de identidad en entrega académica. | Fase 1 C1, docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md, app/frontend/app.js |
| A15 | La duplicación literal facilita divergencias en actualizaciones futuras. | README de Fase 5 y README principal |
| A16 | Preserva la evidencia y evita usar el paquete como documentación navegable vigente. | Manifiestos de experimentos y guías de verificación |
| A17 | Diferencia entre antecedentes de proyecto, aspiraciones y reglas aplicadas. | README §§Evaluación, informe consolidado Fase 5 |
| A18 | Un lector puede comparar como equivalentes dos coeficientes calculados con métodos distintos. | Fase 2 C22, MANUAL_USUARIO.md |
| A19 | La comprobación del contenedor podría mostrar disponibilidad completa con simulación deshabilitada. | PLAN_MANTENIMIENTO.md, tools/verificar_despliegue.py y pruebas de salud |
| A20 | Se reduce la reproducibilidad para un nuevo lector que siga solo el documento de entorno. | requirements.txt, requirements-lock.txt, documentos Fase 6 |
| A21 | La recomendación puede presentar una selección tautológica como un hallazgo de concentración. | app/frontend/app.js módulos segmentos y recomendaciones, MANUAL_USUARIO.md |
| A22 | El CSV aislado pierde información necesaria para reproducir un análisis filtrado, aunque la generación de reportes funciona. | MANUAL_USUARIO.md, tests/test_deployment.py y exportación |

## 11. Información faltante

| Información | Ubicación natural | Situación |
|---|---|---|
| Muestreo, población de origen, fechas, condición sintética y procedimiento de asignación de la etiqueta | Procedencia y diccionario | La ficha archivada respalda la referencia a Kaggle, el nombre del publicador y el archivo. Los demás aspectos no se acreditaron. |
| Acta o versión formal del Charter que relacione criterios históricos y aspiraciones posteriores | Fase 1 o documento de gobierno, enlazado desde Fase 5 | No localizada en el historial inspeccionado. La clasificación provisional se fundamenta en documentos existentes. |
| Referencia institucional del nombre del docente | README y Acerca, si aparece una fuente autorizada | Pendiente. No se publicó un nombre inferido. |
| Cohorte externa etiquetada y definida de forma compatible | Plan de mantenimiento y un nuevo protocolo de evaluación | Pendiente. Sus resultados serían necesarios para reconsiderar aptitud institucional. |
| Captura ligada al código exacto, prueba del contenedor y medición de carga/accesibilidad más profunda | Fase 6, informe de pruebas y verificador | Hay evidencia local de la app y la demo. El contenedor requiere daemon disponible. |

## 12. Plan de corrección propuesto

1. **Prioridad alta — alcance y vigencia.** Actualizar el documento general, señalizar los tres entregables pedagógicos y aclarar el alcance de expresiones de detección, intervención, independencia y causalidad. Usar el diccionario, Fase 1 y los dictámenes como fuentes. Preservar las versiones históricas y los resultados numéricos.
2. **Prioridad alta — verificación reproducible.** Conservar manifiestos históricos. Documentar el comando histórico en su revisión y verificar la entrega vigente mediante entradas y artefactos anclados a sus hashes y a evidencia de navegador correspondiente al código. Revisar las referencias del README y del entorno. Volver a comprobar un arranque limpio sin reentrenar.
3. **Prioridad media — API.** Trasladar la lectura de cabecera CSV a la validación controlada y exigir un booleano estricto para la confirmación de simulación. Probar entradas malformadas y el flujo legítimo. Separar disponibilidad y modo degradado, y distinguir filtros de hábitos de filtros por etiqueta al generar recomendaciones.
4. **Prioridad media — presentación.** Mostrar método de correlación y métricas históricas con protocolo y procedencia. Enriquecer la navegación metodológica y documentar el contenido de cada formato de exportación. Confirmar el contenido en la aplicación y en la demo estática.
5. **Prioridad baja — enlaces y orden documental.** Arreglar enlaces actuales, etiquetar informes antiguos según su vigencia y consolidar futuras actualizaciones en una única fuente de Fase 5. Conservar los bytes de instantáneas referenciadas.
6. **Verificaciones posteriores.** Recalcular KPI y 18 medias, contrastar 7.500 predicciones por clasificador, repetir pruebas automatizadas y recorridos offline, probar Docker en un entorno autorizado y registrar el resultado. Resolver la confirmación externa mediante una nueva cohorte, en otro protocolo.

## 13. Cumplimiento del objetivo general

EduAnalytics identifica dentro del CSV diferencias de intensidad de uso de IA, hábitos de estudio y variables académicas asociadas con las categorías observadas. La segmentación aproxima perfiles descriptivos que pueden informar preguntas y propuestas educativas agregadas. Se cumplió el propósito analítico y académico. Los clasificadores discriminan parcialmente, con falsos negativos relevantes y criterios de aceptación conjunta incumplidos. Las metas de Macro F1 ≥0,78, Recall High ≥85 % y silhouette >0,60 tampoco se cumplen. No hay evidencia de detección anticipada, efecto causal, diagnóstico, reducción de burnout ni representatividad institucional. **Confirmación externa independiente pendiente.**

## 14. Dictamen por fase

| Fase | Coherencia documental | Coherencia técnica | Hallazgos prioritarios | Dictamen |
|---|---|---|---|---|
| 1 | Población y objetivo trazables, vigencia desigual de los complementos | KPI y cálculos reproducidos | A01, A02, A04, A17 | Conforme con observaciones |
| 2 | EDA y diccionario en concordancia, rutas complementarias incompletas | Dimensiones, clases, IQR, rangos y medias reproducidos | A05, A06, A12 | Conforme con observaciones |
| 3 | Referencias históricas no compatibles con el comando desde la raíz actual | Particiones, manifiesto de artefactos y preprocesamiento consistentes | A03 | Conforme con observaciones |
| 4 | Informe y selección congelada disponibles. Límites de materiales grupales | Métricas y huellas verificadas | A02, A04 | Conforme con observaciones |
| 5 | Dos cortes y dictámenes distinguibles. Duplicación actual de informe | OOF, confirmación, sensibilidad y modelos coherentes | A04, A09, A15, A16 | Conforme con observaciones |
| 6 | Manuales y pruebas presentes. Trazabilidad de UI y pruebas ampliable | Localhost, modelos y demo comprobados. Defectos acotados de validación y contexto | A07–A14, A18–A22 | Conforme con observaciones |

## 15. Dictamen general

**Conforme con observaciones.** Las observaciones no invalidan el KPI, las particiones o los resultados del flujo principal. Sí impiden presentar todo el material complementario como una conclusión científica homogénea o dar por aprobado el uso predictivo institucional. La fase de despliegue está demostrada en localhost y la preparación para alojamiento está documentada. Publicación, ejecución en contenedor y evidencia externa quedan fuera de lo verificado. La comparación SHA-256 de cierre no detectó modificaciones a los 10.928 archivos inspeccionados. El estado Git previo se conservó y el único archivo nuevo fuera del área temporal es este informe. Las correcciones propuestas permanecen pendientes de aprobación.

---

## Anexo A. Inventario exhaustivo

### A.1 Markdown y notebooks, registro individual

Los números de celda comienzan en 1 y cuentan Markdown y código. Las líneas de celda comienzan en 1. La revisión estructural y de enlaces se aplicó también a cada copia histórica. Los resultados guardados no se reescribieron.

| Ruta | Tipo | Fase | Propósito | Vigencia | Relaciones y dependencias | Contenido de resultados | Revisión |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `deployment/README.md` | Markdown | 6 | Contenedor y demo estática | Vigente | Dockerfile, generador, catálogo y manual técnico | Procedimiento | Texto, referencias y contraste revisados. |
| `docs/DICCIONARIO_DATOS.md` | Markdown | 2 | Diccionario, escalas y categorías | Vigente | CSV, Fase 2, esquema del backend | Dominios y límites | Texto, referencias y contraste revisados. |
| `docs/ENTORNO_PROYECTO.md` | Markdown | 1–6 | Instalación, kernels y verificación | Vigente | requirements, lock, herramientas y notebooks | Procedimiento | Texto, referencias y contraste revisados. |
| `docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md` | Markdown | 1–6 | Negocio, datos, metodología y estadísticas | Vigente | Fase 1, EDA, CSV y fases posteriores | Indicadores y conclusiones | Texto, referencias y contraste revisados. |
| `docs/notebook_eduanalytics_md.ipynb` | Notebook | 1–5 | Integración de negocio, EDA, preparación, selección y evaluación | Complementario | CSV, documento general y experimentos de Fases 4–5 | Resultados y conclusiones | 22 celdas de código y 26 salidas guardadas. Revisión estática OK. |
| `docs/PROCEDENCIA_DATASET.md` | Markdown | 2 | Ficha, licencia, equivalencia y límites | Vigente | Kaggle v1, CSV y Fases 1–3 | Huellas y controles | Texto, referencias y contraste revisados. |
| `docs/VERIFICACION_FASES_1_2_3.md` | Markdown | 1–3 | Verificación de la revisión de Fases 1–3 | Histórico · evidencia de protocolo | JSON homónimo, e7d0cf0a y manifiesto de Fase 3 | Pruebas históricas | Texto, referencias y contraste revisados. |
| `edu_analitycs_clusterizacion_kmeans.ipynb` | Notebook | 4–5 | Segmentación exploratoria y perfiles | Complementario | CSV, experimento K-means de Fase 5 | Resultados y conclusiones | 11 celdas de código y 37 salidas guardadas. Revisión estática OK. |
| `ENTREGABLES/edu_analitycs_arbol_decision_clasificacion.ipynb` | Notebook | 1–4 | Material grupal de modelado e interpretación | Histórico · material pedagógico complementario | Copia del CSV, fases 1–4 y métricas internas | Resultados y conclusiones | 13 celdas de código y 26 salidas guardadas. Revisión estática OK. |
| `ENTREGABLES/edu_analitycs_Regresion_Logistica.ipynb` | Notebook | 1–4 | Material grupal de modelado e interpretación | Histórico · material pedagógico complementario | Copia del CSV, fases 1–4 y métricas internas | Resultados y conclusiones | 12 celdas de código y 22 salidas guardadas. Revisión estática OK. |
| `ENTREGABLES/h3_03_evaluacion1_grupal_proyecto_crisp.ipynb` | Notebook | 1–4 | Material grupal de síntesis de negocio a modelado | Histórico · material pedagógico complementario | Copia del CSV, fases 1–4 y métricas internas | Resultados y conclusiones | 12 celdas de código y 27 salidas guardadas. Revisión estática OK. |
| `README.md` | Markdown | 1–6 | Presentación, estado, ejecución y materiales | Vigente | Flujo de las seis fases y manual de Fase 6 | Resumen | Texto, referencias y contraste revisados. |
| `wrangler/01_ENTENDIMIENTO_NEGOCIO/01_entendimiento_negocio.ipynb` | Notebook | 1 | Problema, población, alcance y KPI | Vigente | Documento general, procedencia y CSV | Conteos y decisiones | 4 celdas de código y 4 salidas guardadas. Revisión estática OK. Kernel nuevo OK. |
| `wrangler/02_COMPRENSION_DATOS/02_comprension_datos_eda.ipynb` | Notebook | 2 | Control de calidad, EDA y límites | Vigente | CSV, Fase 1, diccionario y procedencia | Estadísticas y conclusiones | 20 celdas de código y 84 salidas guardadas. Revisión estática OK. Kernel nuevo OK. |
| `wrangler/03_PREPARACION_DATOS/03_preparacion_datos.ipynb` | Notebook | 3 | Particiones y catálogo de preparación | Vigente | Fases 1–2, CSV, preprocesamiento y manifiesto | Controles y trazabilidad | 14 celdas de código y 37 salidas guardadas. Revisión estática OK. |
| `wrangler/03_PREPARACION_DATOS/artefactos/INSTRUCCIONES_FASE4.md` | Markdown | 3 | Traspaso y uso de datos preparados | Vigente | Manifiesto, particiones y preprocesamiento | Procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/04_MODELADO/00_diseno_experimental_y_linea_base.ipynb` | Notebook | 4 | Protocolo y Dummy | Histórico · evidencia de protocolo | Fase 3, pliegues y artefactos F4 | Métricas | 5 celdas de código y 33 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/01_regresion_logistica.ipynb` | Notebook | 4 | Configuración, CV y explicación multinomial | Histórico · evidencia de protocolo | Fase 3, paquete F4, CSV CV y selección | Métricas y coeficientes | 3 celdas de código y 27 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/02_arbol_decision.ipynb` | Notebook | 4 | CV, reglas e importancias CART | Histórico · evidencia de protocolo | Fase 3, paquete F4 y artefactos del árbol | Métricas y reglas | 3 celdas de código y 31 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/03_random_forest.ipynb` | Notebook | 4 | Bosque histórico y comparación | Histórico · evidencia de protocolo | Fase 3 y artefactos RF de F4 | Métricas e importancias | 3 celdas de código y 29 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/04_analisis_sensibilidad.ipynb` | Notebook | 4 | Comparación de 14 y 12 variables | Histórico · evidencia de protocolo | Escenarios y artefactos F4 | Métricas | 3 celdas de código y 83 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/05_comparacion_y_seleccion.ipynb` | Notebook | 4 | Comparación fija y elección histórica | Histórico · evidencia de protocolo | Protocolo F4 y recibo de selección | Métricas y decisión | 2 celdas de código y 19 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/06_modelo_final_y_prueba.ipynb` | Notebook | 4 | Prueba histórica del único ganador | Histórico · evidencia de protocolo | Pipeline y predicciones finales F4 | Métricas y diagnóstico | 3 celdas de código y 11 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/00_diseno_experimental_y_linea_base.ipynb` | Notebook | 4 | Protocolo y Dummy | Histórico · copia del corte original | Fase 3, pliegues y artefactos F4 · Contraparte `wrangler/04_MODELADO/00_diseno_experimental_y_linea_base.ipynb` | Métricas | 5 celdas de código y 33 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/01_regresion_logistica.ipynb` | Notebook | 4 | Configuración, CV y explicación multinomial | Histórico · copia del corte original | Fase 3, paquete F4, CSV CV y selección · Contraparte `wrangler/04_MODELADO/01_regresion_logistica.ipynb` | Métricas y coeficientes | 3 celdas de código y 27 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/02_arbol_decision.ipynb` | Notebook | 4 | CV, reglas e importancias CART | Histórico · copia del corte original | Fase 3, paquete F4 y artefactos del árbol · Contraparte `wrangler/04_MODELADO/02_arbol_decision.ipynb` | Métricas y reglas | 3 celdas de código y 31 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/03_random_forest.ipynb` | Notebook | 4 | Bosque histórico y comparación | Histórico · copia del corte original | Fase 3 y artefactos RF de F4 · Contraparte `wrangler/04_MODELADO/03_random_forest.ipynb` | Métricas e importancias | 3 celdas de código y 29 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/04_analisis_sensibilidad.ipynb` | Notebook | 4 | Comparación de 14 y 12 variables | Histórico · copia del corte original | Escenarios y artefactos F4 · Contraparte `wrangler/04_MODELADO/04_analisis_sensibilidad.ipynb` | Métricas | 3 celdas de código y 83 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/05_comparacion_y_seleccion.ipynb` | Notebook | 4 | Comparación fija y elección histórica | Histórico · copia del corte original | Protocolo F4 y recibo de selección · Contraparte `wrangler/04_MODELADO/05_comparacion_y_seleccion.ipynb` | Métricas y decisión | 2 celdas de código y 19 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/06_modelo_final_y_prueba.ipynb` | Notebook | 4 | Prueba histórica del único ganador | Histórico · copia del corte original | Pipeline y predicciones finales F4 · Contraparte `wrangler/04_MODELADO/06_modelo_final_y_prueba.ipynb` | Métricas y diagnóstico | 3 celdas de código y 11 salidas guardadas. Revisión estática OK. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md` | Markdown | 4 | Experimento F4 y traspaso a evaluación | Histórico · copia del corte original | Figuras, protocolo, métricas de CV, validación y prueba F4 · Contraparte `wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md` | Resultados y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/README_FASE4.md` | Markdown | 4 | Entorno y comandos de Modelado | Histórico · copia del corte original | Fase 3, paquete F4 y experimento 3db94eb69df3c875 · Contraparte `wrangler/04_MODELADO/README_FASE4.md` | Procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md` | Markdown | 4 | Experimento F4 y traspaso a evaluación | Histórico · evidencia de protocolo | Figuras, protocolo, métricas de CV, validación y prueba F4 | Resultados y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/04_MODELADO/README_FASE4.md` | Markdown | 4 | Entorno y comandos de Modelado | Histórico · evidencia de protocolo | Fase 3, paquete F4 y experimento 3db94eb69df3c875 | Procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/01_auditoria_y_criterios.ipynb` | Notebook | 5 | Auditoría de antecedentes y criterios I1 | Histórico I1 · referencia trazable | Fase 4, fase de negocio y criterios I1 | Pruebas y decisiones | 4 celdas de código y 11 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/02_evaluacion_historica_errores.ipynb` | Notebook | 5 | Análisis de errores históricos | Histórico I1 · referencia trazable | Predicciones F4 y tablas diagnósticas | Métricas y errores | 5 celdas de código y 28 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/03_optimizacion_y_validacion.ipynb` | Notebook | 5 | Optimización y evaluación interna I1 | Histórico I1 · referencia trazable | Fase 3, pliegues, criterios y predicciones I1 | Métricas y selección | 8 celdas de código y 48 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/04_evaluacion_kmeans.ipynb` | Notebook | 5 | Segmentación, estabilidad y perfiles | Histórico I1 · referencia trazable | CSV y resultados K-means de I1 | Resultados y perfiles | 4 celdas de código y 14 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/05_dictamen_y_cierre.ipynb` | Notebook | 5 | Dictamen de aprobación por modelo I1 | Histórico I1 · referencia trazable | Protocolo, métricas y cierre I1 | Decisiones y límites | 4 celdas de código y 10 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/06_segunda_optimizacion.ipynb` | Notebook | 5 | Protocolo, resultados y dictamen I2 | Vigente | Recibos, comparaciones, Pareto y selección I2 | Métricas y decisiones | 14 celdas de código y 94 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/docs/ENTORNO_PROYECTO.md` | Markdown | 1–5, corte I1 | Instalación, kernels y verificación | Histórico · copia del corte original | requirements, lock, herramientas y notebooks · Contraparte `docs/ENTORNO_PROYECTO.md` | Procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md` | Markdown | 1–5, corte I1 | Negocio, datos, metodología y estadísticas | Histórico · copia del corte original | Fase 1, EDA, CSV y fases posteriores · Contraparte `docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md` | Indicadores y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/docs/notebook_eduanalytics_md.ipynb` | Notebook | 1–5, corte I1 | Integración de negocio, EDA, preparación, selección y evaluación | Histórico · copia del corte original | CSV, documento general y experimentos de Fases 4–5 · Contraparte `docs/notebook_eduanalytics_md.ipynb` | Resultados y conclusiones | 22 celdas de código y 26 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/docs/PROCEDENCIA_DATASET.md` | Markdown | 1–5, corte I1 | Ficha, licencia, equivalencia y límites | Histórico · copia del corte original | Kaggle v1, CSV y Fases 1–3 · Contraparte `docs/PROCEDENCIA_DATASET.md` | Huellas y controles | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | Markdown | 1–5, corte I1 | Presentación, estado, ejecución y materiales | Histórico · copia del corte original | Flujo de las seis fases y manual de Fase 6 · Contraparte `README.md` | Resumen | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/01_auditoria_y_criterios.ipynb` | Notebook | 5 | Auditoría de antecedentes y criterios I1 | Histórico · copia del corte original | Fase 4, fase de negocio y criterios I1 · Contraparte `wrangler/05_EVALUACION/01_auditoria_y_criterios.ipynb` | Pruebas y decisiones | 4 celdas de código y 11 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/02_evaluacion_historica_errores.ipynb` | Notebook | 5 | Análisis de errores históricos | Histórico · copia del corte original | Predicciones F4 y tablas diagnósticas · Contraparte `wrangler/05_EVALUACION/02_evaluacion_historica_errores.ipynb` | Métricas y errores | 5 celdas de código y 28 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/03_optimizacion_y_validacion.ipynb` | Notebook | 5 | Optimización y evaluación interna I1 | Histórico · copia del corte original | Fase 3, pliegues, criterios y predicciones I1 · Contraparte `wrangler/05_EVALUACION/03_optimizacion_y_validacion.ipynb` | Métricas y selección | 8 celdas de código y 48 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/04_evaluacion_kmeans.ipynb` | Notebook | 5 | Segmentación, estabilidad y perfiles | Histórico · copia del corte original | CSV y resultados K-means de I1 · Contraparte `wrangler/05_EVALUACION/04_evaluacion_kmeans.ipynb` | Resultados y perfiles | 4 celdas de código y 14 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/05_dictamen_y_cierre.ipynb` | Notebook | 5 | Dictamen de aprobación por modelo I1 | Histórico · copia del corte original | Protocolo, métricas y cierre I1 · Contraparte `wrangler/05_EVALUACION/05_dictamen_y_cierre.ipynb` | Decisiones y límites | 4 celdas de código y 10 salidas guardadas. Revisión estática OK. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md` | Markdown | 5 | Dictamen y consolidación de resultados de evaluación | Histórico · copia del corte original | Protocolos, criterios, selecciones y resultados Fase 5 · Contraparte `wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md` | Resultados y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/analisis_errores.md` | Markdown | 5 | Errores pareados y límites | Histórico · copia del corte original | Predicciones y matrices I1 · Contraparte `wrangler/05_EVALUACION/informes/analisis_errores.md` | Métricas e interpretación | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/auditoria_fase_4.md` | Markdown | 5 | Registro de reparaciones y reproducción | Histórico · copia del corte original | Git, evidencia histórica y verificadores · Contraparte `wrangler/05_EVALUACION/informes/auditoria_fase_4.md` | Huellas, comandos y resultados | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/cumplimiento_objetivos.md` | Markdown | 5 | Balance de metas, errores y reglas I1 | Histórico · copia del corte original | Criterios de Fases 1 y 5, evaluaciones e importancias · Contraparte `wrangler/05_EVALUACION/informes/cumplimiento_objetivos.md` | Métricas y dictamen | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/decision_despliegue.md` | Markdown | 5 | Decisión de I1 y condiciones para F6 | Histórico · copia del corte original | Criterios, recibo y cierre I1 · Contraparte `wrangler/05_EVALUACION/informes/decision_despliegue.md` | Dictamen | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/evaluacion_kmeans.md` | Markdown | 5 | Evaluación descriptiva de la segmentación | Histórico · copia del corte original | Metadatos, asignaciones, centroides y estabilidad de I1 · Contraparte `wrangler/05_EVALUACION/informes/evaluacion_kmeans.md` | Métricas y perfiles | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/evaluacion_modelos.md` | Markdown | 5 | Resultados y configuraciones por protocolo I1 | Histórico · copia del corte original | Predicciones y resultados I1 · Contraparte `wrangler/05_EVALUACION/informes/evaluacion_modelos.md` | Métricas | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/evaluacion_variables.md` | Markdown | 5 | Interpretación predictiva I1 | Histórico · copia del corte original | Importancias, coeficientes y reglas I1 · Contraparte `wrangler/05_EVALUACION/informes/evaluacion_variables.md` | Interpretación | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/informes/limitaciones.md` | Markdown | 5 | Límites y confirmación externa | Histórico · copia del corte original | Procedencia, dictámenes de Fase 5 · Contraparte `wrangler/05_EVALUACION/informes/limitaciones.md` | Conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/README.md` | Markdown | 5 | Guía de la fase y procedencia de resultados | Histórico · copia del corte original | Informes, artefactos y herramientas de la fase · Contraparte `wrangler/05_EVALUACION/README.md` | Resumen y procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md` | Markdown | 5 | Dictamen y consolidación de resultados de evaluación | Vigente | Protocolos, criterios, selecciones y resultados Fase 5 | Resultados y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/analisis_errores.md` | Markdown | 5 | Errores pareados y límites | Histórico I1 · referencia trazable | Predicciones y matrices I1 | Métricas e interpretación | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/auditoria_fase_4.md` | Markdown | 5 | Registro de reparaciones y reproducción | Histórico I1 · referencia trazable | Git, evidencia histórica y verificadores | Huellas, comandos y resultados | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/comparacion_iteraciones.md` | Markdown | 5 | Comparación F4/I1/I2 por protocolo | Vigente | CSV de comparaciones y predicciones | Métricas | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/cumplimiento_objetivos.md` | Markdown | 5 | Balance de metas, errores y reglas I1 | Histórico I1 · referencia trazable | Criterios de Fases 1 y 5, evaluaciones e importancias | Métricas y dictamen | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/decision_despliegue.md` | Markdown | 5 | Decisión de I1 y condiciones para F6 | Histórico I1 · referencia trazable | Criterios, recibo y cierre I1 | Dictamen | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/decision_despliegue_iteracion_2.md` | Markdown | 5 | Decisión de I2 y condiciones para F6 | Vigente | Criterios, recibo y cierre I2 | Dictamen | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/evaluacion_kmeans.md` | Markdown | 5 | Evaluación descriptiva de la segmentación | Histórico I1 · referencia trazable | Metadatos, asignaciones, centroides y estabilidad de I1 | Métricas y perfiles | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/evaluacion_modelos.md` | Markdown | 5 | Resultados y configuraciones por protocolo I1 | Histórico I1 · referencia trazable | Predicciones y resultados I1 | Métricas | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/evaluacion_variables.md` | Markdown | 5 | Interpretación predictiva I1 | Histórico I1 · referencia trazable | Importancias, coeficientes y reglas I1 | Interpretación | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/limitaciones.md` | Markdown | 5 | Límites y confirmación externa | Histórico I1 · referencia trazable | Procedencia, dictámenes de Fase 5 | Conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/nuevos_criterios.md` | Markdown | 5 | Tolerancia y prioridades de I2 | Vigente | criterios_aceptacion.json, protocolo I2 | Regla de aceptación | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/informes/segunda_optimizacion.md` | Markdown | 5 | Copia del informe consolidado I2 | Vigente · copia de informe consolidado | INFORME_FINAL_FASE_5.md, protocolo y resultados I2 | Resultados y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/05_EVALUACION/README.md` | Markdown | 5 | Guía de la fase y procedencia de resultados | Vigente | Informes, artefactos y herramientas de la fase | Resumen y procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/01_despliegue.ipynb` | Notebook | 6 | Verificación local de KPI y servicios | Vigente | App, artefactos congelados y FastAPI TestClient | Pruebas y conclusiones | 4 celdas de código y 6 salidas guardadas. Revisión estática OK. Kernel nuevo OK. |
| `wrangler/06_DESPLIEGUE/CONCLUSIONES.md` | Markdown | 6 | Conclusiones, alcance y trabajo pendiente | Vigente | CSV, dictámenes de Fase 5 y comprobaciones de Fase 6 | Conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | Markdown | 1–5, corte previo a 6 | Presentación, estado, ejecución y materiales | Histórico · copia del corte original | Flujo de las seis fases y manual de Fase 6 · Contraparte `README.md` | Resumen | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/INFORME_FASE_6.md` | Markdown | 6 | Cierre, arquitectura y evidencia local | Vigente | App, pruebas, manuales y verificación | Pruebas y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/INFORME_FINAL_PROYECTO.md` | Markdown | 6 | Síntesis de las seis fases | Vigente | Fuentes de las seis fases y dictamen de Fase 5 | Resultados y conclusiones | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/INFORME_PRUEBAS.md` | Markdown | 6 | Pruebas funcionales, navegador y límites | Vigente | TestClient, Chromium, verificacion.json | Resultados de pruebas | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/MANUAL_TECNICO.md` | Markdown | 6 | Arquitectura, instalación y API | Vigente | Código, requisitos y verificador F6 | Procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/MANUAL_USUARIO.md` | Markdown | 6 | Operación e interpretación de la interfaz | Vigente | Módulos de la app y capturas | Procedimiento | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/PLAN_DESPLIEGUE.md` | Markdown | 6 | Instalación local y preparación de alojamiento | Vigente | FastAPI, scripts, contenedor y demo | Especificación | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/PLAN_MANTENIMIENTO.md` | Markdown | 6 | Controles, operación y recuperación | Vigente | Integridad, salud y pruebas F6 | Especificación | Texto, referencias y contraste revisados. |
| `wrangler/06_DESPLIEGUE/README.md` | Markdown | 6 | Guía de la fase y procedencia de resultados | Vigente | Informes, artefactos y herramientas de la fase | Resumen y procedimiento | Texto, referencias y contraste revisados. |

### A.2 Inventario completo de otros archivos

Los archivos se agrupan por carpeta exacta. En los registros compactos de recibos se expande cada punto como `carpeta/subcarpeta/archivo`. El nombre de cada subcarpeta se enumera sin comodines. Los grupos y sus fases se determinan por su relación con el pipeline.

| Grupo e identificación | Propósito, vigencia y dependencia | Evidencia y revisión |
| --- | --- | --- |
| Raíz, dataset y ENTREGABLES | Configuración de Git, entorno actual, CSV canónico y copia pedagógica. Aplicación, notebooks y guías usan la fuente canónica. | SHA-256 de archivos y análisis de CSV. Los dos conjuntos son iguales. |
| docs y materiales de tools | Verificación histórica de Fases 1–3 y activos complementarios. Disposición real según el inventario. | Evidencia JSON, lectura de HTML, enlaces, código y referencias. |
| app, scripts, deployment, tests | Capa vigente de despliegue. Depende de requisitos, dataset y artefactos autorizados. | Código estático, pruebas, navegador y arranque. Docker revisado en código. |
| Fase 3, artefactos | Datos, lector, configuración, dependencias y huellas para las fases siguientes. | Campos, alineación, contenidos exactos y huellas. |
| Fase 4, paquete, figuras y 3db94eb69df3c875 | Código de Modelado y resultados históricos, paquete de publicación y evidencia de selección. | Huellas y cotejo de CV guardada, predicciones y métricas. |
| Fase 5, scripts, figuras y 4eed4b60785c35d4 | Primera evaluación, interpretación, errores, estimaciones, recibos y K-means. Fuente actual de los modelos de demostración. | Manifiesto, JSON/CSV, NPZ, predicciones y recarga de los modelos de demostración. |
| Fase 5, scripts y ac56acd954f89171 | Segunda evaluación congelada, escenarios, resultados, pesos, umbrales y artefactos de candidatos. | Huellas, formato, predicciones, comparaciones, Pareto, decisiones y recibos. |
| Fases 4–6, historico y publicacion | Instantáneas y contexto documental según cada manifiesto, con vigencia limitada al corte. | Comparación byte a byte y contraste histórico de referencias. |
| Fase 6, artefactos y activos | Pruebas locales, capturas y presentación del despliegue. | Lectura de JSON e imágenes, revisión de alcance y nueva prueba independiente. |

<details><summary>Rutas exactas de los otros 10.843 archivos</summary>

Distribución por extensión `.json` 6.991, `.npz` 3.360, `.csv` 209, `.png` 121, `.joblib` 76, `.py` 60, `.txt` 9, `(sin extensión)` 4, `.js` 3, `.html` 3, `.webp` 2, `.example` 1, `.css` 1, `.dockerignore` 1, `.ps1` 1, `.sh` 1.

```text
. → .env.example, .gitattributes, .gitignore, LogoTipo_EduAnalytics.webp, requirements-lock.txt, requirements.txt
.vscode → settings.json
ENTREGABLES → ai_student_impact_dataset (1).csv
app → __init__.py, main.py, repository.py, services.py
app/frontend → app.js, config.js, index.html, style.css
app/frontend/assets → brand.webp
dataset → ai_student_impact_dataset (1).csv
deployment → Dockerfile, Dockerfile.dockerignore, build_static_demo.py
docs → VERIFICACION_FASES_1_2_3.json
scripts → start.ps1, start.sh
tests → test_deployment.py
tools → crear_notebook_segunda_optimizacion.py, crear_notebooks_evaluacion.py, crear_notebooks_modelado.py, ejecutar_evaluacion.py, ejecutar_modelado.py, ejecutar_notebook_despliegue.py, ejecutar_segunda_optimizacion.py, presentacion_eduanalytics_h2.html, probar_navegador_despliegue.py, reportes_analisis_dataset_principal.html, verificar_despliegue.py, verificar_html.js, verificar_modelado.py, verificar_proyecto.py, verificar_segunda_optimizacion_limpia.py
wrangler/03_PREPARACION_DATOS/artefactos → decisiones_limpieza.csv, manifest.json, preprocesamiento.py, requirements_preparacion.txt, test.csv, train.csv, validation.csv, variables.csv
wrangler/04_MODELADO/artefactos → experimento_actual.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875 → cierre.json, comparacion.csv, copia_limpia.json, ejecucion_notebooks_carpetas.json, ejecucion_notebooks_raiz.json, incidencias_implementacion.json, inicio_prueba.json, manifest.json, pliegues.csv, pliegues_sha256.json, protocolo.json, reproduccion_final.json, revision_figuras.json, seleccion_congelada.json, seleccion_modelo.json, sensibilidad.csv, verificacion.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/final → ejecucion.json, pipeline_final.joblib, predicciones_prueba.csv, recibo.json, resultado.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/principal/arbol → arbol_interpretacion.joblib, busqueda_cv.csv, ejecucion.json, importancia_impureza.csv, importancia_permutacion.csv, predicciones_validacion.csv, recibo.json, reglas.txt, resultado.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/principal/dummy → busqueda_cv.csv, ejecucion.json, predicciones_validacion.csv, recibo.json, resultado.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/principal/logistica → busqueda_cv.csv, coeficientes.csv, ejecucion.json, predicciones_validacion.csv, recibo.json, resultado.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/principal/random_forest → busqueda_cv.csv, ejecucion.json, importancia_impureza.csv, importancia_permutacion.csv, predicciones_validacion.csv, recibo.json, resultado.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/tools → crear_notebooks_modelado.py, ejecutar_modelado.py, verificar_modelado.py
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/eduanalytics_modelado → __init__.py, academico.py, core.py, verificacion.py
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/reducido/arbol → arbol_interpretacion.joblib, busqueda_cv.csv, ejecucion.json, importancia_impureza.csv, importancia_permutacion.csv, predicciones_validacion.csv, recibo.json, reglas.txt, resultado.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/reducido/logistica → busqueda_cv.csv, coeficientes.csv, ejecucion.json, predicciones_validacion.csv, recibo.json, resultado.json
wrangler/04_MODELADO/artefactos/3db94eb69df3c875/reducido/random_forest → busqueda_cv.csv, ejecucion.json, importancia_impureza.csv, importancia_permutacion.csv, predicciones_validacion.csv, recibo.json, resultado.json
wrangler/04_MODELADO/eduanalytics_modelado → __init__.py, academico.py, core.py, verificacion.py
wrangler/04_MODELADO/figuras/3db94eb69df3c875 → comparacion_arbol_confusion.png, comparacion_dummy_confusion.png, comparacion_logistica_confusion.png, comparacion_modelos.png, comparacion_random_forest_confusion.png, comparacion_sensibilidad.png, final_prueba_confusion.png, principal_arbol_confusion.png, principal_arbol_cv.png, principal_arbol_estructura.png, principal_arbol_importancias.png, principal_dummy_confusion.png, principal_logistica_coeficientes.png, principal_logistica_confusion.png, principal_logistica_cv.png, principal_random_forest_confusion.png, principal_random_forest_cv.png, principal_random_forest_importancias.png, reducido_arbol_confusion.png, reducido_arbol_cv.png, reducido_arbol_estructura.png, reducido_arbol_importancias.png, reducido_logistica_coeficientes.png, reducido_logistica_confusion.png, reducido_logistica_cv.png, reducido_random_forest_confusion.png, reducido_random_forest_cv.png, reducido_random_forest_importancias.png
wrangler/05_EVALUACION/artefactos → experimento_actual.json, experimento_iteracion_2.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4 → cierre.json, configuraciones_congeladas.json, confirmacion_iniciada.json, copia_limpia.json, criterios_aceptacion.json, criterios_cumplimiento.json, ejecucion_notebooks_carpeta.json, ejecucion_notebooks_raiz.json, especificacion_fase6.json, figuras_generadas.json, incidencias_ejecucion.json, manifiesto.json, protocolo.json, recibo_congelacion.json, revision_figuras.json, seleccion_final.json, tiempos.json, verificacion.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/comparaciones → analisis_falsos_negativos.csv, analisis_falsos_positivos.csv, calibracion.csv, calibracion_resumen.csv, coincidencias_modelos.csv, coincidencias_resumen.csv, comparacion_modelos.csv, diferencias_pareadas.csv, evaluacion_class_weight.csv, evaluacion_umbrales.csv, hiperparametros_evaluados.csv, matriz_decision.csv, metricas_globales.csv, metricas_por_clase.csv, perfiles_errores_categoricos.csv, perfiles_errores_numericos.csv, recibo.json, registros_errores.csv, resultados_validacion_cruzada.csv, resumen_class_weight.csv
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/confirmacion → principal_arbol.joblib, principal_arbol_predicciones.csv, principal_logistica.joblib, principal_logistica_predicciones.csv, principal_referencia.joblib, principal_referencia_predicciones.csv, recibo.json, resultados.json, sensibilidad_arbol.joblib, sensibilidad_arbol_predicciones.csv, sensibilidad_logistica.joblib, sensibilidad_logistica_predicciones.csv, sensibilidad_referencia.joblib, sensibilidad_referencia_predicciones.csv
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/historico → metricas.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/interpretabilidad → arbol_estructura_y_rutas.json, coeficientes_logistica.csv, importancia_variables.csv, recibo.json, reglas_arbol.txt
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/kmeans → asignaciones.csv, centroides.csv, distribucion_riesgo.csv, estabilidad.csv, evaluacion.json, evaluacion_clusters.csv, perfiles_clusters.csv, recibo.json, segmentacion_descriptiva.joblib, silhouette_muestra.csv
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/modelos_finales → recibo.json, seleccion_final.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/particiones → pliegues_exteriores.csv, pliegues_interiores.csv, pliegues_interiores_seleccion_final.csv, recibo.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal → arbol_predicciones_exteriores.csv, logistica_predicciones_exteriores.csv, metricas_exteriores.json, referencia_predicciones_exteriores.csv
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_0 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_0/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_1 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_1/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_2 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_2/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_3 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_3/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_4 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_4/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/seleccion_final → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad → arbol_predicciones_exteriores.csv, logistica_predicciones_exteriores.csv, metricas_exteriores.json, referencia_predicciones_exteriores.csv
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_0 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_0/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_1 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_1/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_2 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_2/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_3 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_3/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_4 → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_4/evaluados → arbol.joblib, arbol_predicciones.csv, logistica.joblib, logistica_predicciones.csv, recibo.json, referencia.joblib, referencia_predicciones.csv, resultados.json
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/seleccion_final → evaluacion_umbrales.csv, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171 → cierre.json, configuraciones_congeladas.json, confirmacion_iniciada.json, copia_limpia.json, criterios_aceptacion.json, criterios_cumplimiento.json, decision_despliegue.json, ejecucion_notebook_carpeta.json, ejecucion_notebook_raiz.json, espacios_busqueda.json, especificacion_fase6.json, figuras_generadas.json, incidencias_ejecucion.json, inicio_busqueda_operativo.json, inicio_congelacion_operativo.json, kmeans_reutilizado.json, manifiesto.json, protocolo.json, recibo_congelacion.json, referencias_tecnicas.json, resultados_confirmacion.json, revision_figuras.json, seleccion_final.json, tiempos.json, tiempos_busqueda.json, verificacion.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/comparaciones → advertencias.csv, analisis_falsos_negativos.csv, analisis_falsos_positivos.csv, calibracion.csv, coincidencias_modelos.csv, coincidencias_resumen.csv, comparacion_iteraciones.csv, comparacion_modelos.csv, diferencias_iteraciones.csv, diferencias_pareadas.csv, diferencias_pareadas_pliegues.csv, entrenamientos.csv, errores_categorias.csv, errores_estadisticas.csv, errores_todos.csv, evaluacion_class_weight.csv, evaluacion_umbrales.csv, hiperparametros_evaluados.csv, matrices_confusion.csv, metricas_f2_high.csv, metricas_globales.csv, metricas_por_clase.csv, recibo.json, resultados_confirmacion.csv, resultados_oof.csv, resultados_validacion_cruzada.csv
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/interpretabilidad → arbol_estructura_y_rutas.json, coeficientes_logistica.csv, correlaciones_predictoras.csv, distribucion_hojas.csv, importancia_variables.csv, recibo.json, reglas_arbol.txt
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/modelos_finales → recibo.json, seleccion_final.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/operacional → 2026-12-01T051859015658_0000_confirmar.json, 2026-12-01T051914420078_0000_exportar.json, 2026-12-01T051955490666_0000_analizar.json, 2026-12-01T052104038714_0000_analizar.json, 2026-12-01T052158789757_0000_analizar.json, 2026-12-01T052305893706_0000_informar.json, 2026-12-01T052334547398_0000_verificar.json, 2026-12-01T052847985819_0000_notebook.json, 2026-12-01T052946714976_0000_notebook.json, 2026-12-01T052954438336_0000_notebook.json, 2026-12-01T053011756557_0000_notebook.json, 2026-12-01T053023686787_0000_notebook.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/pareto → frontera_exterior_descriptiva.csv, frontera_pareto.csv
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/particiones → pliegues_exteriores.csv, pliegues_interiores.csv, pliegues_interiores_seleccion_final.csv, recibo.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal → arbol_predicciones_exteriores.csv, logistica_predicciones_exteriores.csv, metricas_exteriores.json, referencia_predicciones_exteriores.csv
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/confirmacion/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_0 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_0/complejidad → arbol_2cf0c1cf86fde0282ad7.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_0/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_1 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_1/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_2 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_2/complejidad → logistica_15ed7be8c34fd6c7e906.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_2/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_3 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_3/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_4 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_4/complejidad → logistica_15ed7be8c34fd6c7e906.json, logistica_7d9b9f9146f538cdabdc.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_4/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/seleccion_final → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/seleccion_final/complejidad → logistica_061d75bf01d3c9999f58.json, logistica_c9e3e08c1c3961f875d5.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad → arbol_predicciones_exteriores.csv, logistica_predicciones_exteriores.csv, metricas_exteriores.json, referencia_predicciones_exteriores.csv, sensibilidad_criterios.csv
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/confirmacion/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_0 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_0/complejidad → arbol_427c64c960a2d1e0aa3c.json, arbol_dd9917d69483616e362e.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_0/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_1 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_1/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_2 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_2/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_3 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_3/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_4 → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_4/complejidad → logistica_15ed7be8c34fd6c7e906.json, logistica_7d9b9f9146f538cdabdc.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_4/evaluados → arbol.joblib, arbol_predicciones.csv, arbol_resultado.json, logistica.joblib, logistica_predicciones.csv, logistica_resultado.json, recibo.json, referencia.joblib, referencia_predicciones.csv, referencia_resultado.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/seleccion_final → arbol_refinamiento.json, evaluacion_umbrales.csv, logistica_refinamiento.json, seleccion_interior.json
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/seleccion_final/complejidad → logistica_af5dd19486f9a698d7bb.json
wrangler/05_EVALUACION/configuraciones → auditoria_cierre.json, auditoria_inicial.json, criterios_aceptacion.json, criterios_iteracion_2.json, ejecucion_cuaderno_maestro.json, espacios_busqueda.json, espacios_busqueda_iteracion_2.json, protocolo.json, protocolo_iteracion_2.json, verificadores_heredados.json
wrangler/05_EVALUACION/figuras/4eed4b60785c35d4 → arbol_estructura.png, boxplots_high_arbol.png, boxplots_high_logistica.png, calibracion_confirmacion.png, coeficientes_logistica.png, coincidencias_modelos.png, comparacion_protocolos.png, confirmacion_interna_arbol.png, confirmacion_interna_logistica.png, confirmacion_interna_referencia.png, errores_probabilidades_arbol.png, errores_probabilidades_logistica.png, exterior_OOF_arbol.png, exterior_OOF_logistica.png, exterior_OOF_referencia.png, historico_principal_arbol.png, historico_principal_dummy.png, historico_principal_logistica.png, historico_principal_random_forest.png, historico_prueba_logistica.png, impureza_arbol.png, kmeans_centroides.png, kmeans_indices.png, kmeans_perfiles.png, kmeans_riesgo.png, kmeans_silhouette.png, permutacion_arbol.png, permutacion_logistica.png, precision_recall_exterior.png, umbrales_interiores_arbol.png, umbrales_interiores_logistica.png, uso_principal_high_arbol.png, uso_principal_high_logistica.png
wrangler/05_EVALUACION/figuras/ac56acd954f89171 → iter2_arbol.png, iter2_coeficientes.png, iter2_coincidencias.png, iter2_comparacion_confirmacion_interna.png, iter2_comparacion_exterior_OOF.png, iter2_confirmacion_interna_arbol.png, iter2_confirmacion_interna_logistica.png, iter2_confirmacion_interna_referencia.png, iter2_correlaciones.png, iter2_errores_arbol.png, iter2_errores_logistica.png, iter2_exterior_OOF_arbol.png, iter2_exterior_OOF_logistica.png, iter2_exterior_OOF_referencia.png, iter2_importancias.png, iter2_pareto_arbol.png, iter2_pareto_logistica.png, iter2_pesos_controlados_arbol.png, iter2_pesos_controlados_logistica.png, iter2_pr_y_fiabilidad.png, iter2_sensibilidad_criterios_arbol.png, iter2_sensibilidad_criterios_logistica.png, iter2_umbrales_arbol.png, iter2_umbrales_logistica.png
wrangler/05_EVALUACION/historico/4eed4b60785c35d4 → .gitattributes, cierre.json, indice.json, manifiesto.json, seleccion_final.json
wrangler/05_EVALUACION/historico/4eed4b60785c35d4/tools → crear_notebooks_evaluacion.py, ejecutar_evaluacion.py
wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/configuraciones → auditoria_cierre.json, auditoria_inicial.json, criterios_aceptacion.json, ejecucion_cuaderno_maestro.json, espacios_busqueda.json, protocolo.json, verificadores_heredados.json
wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/figuras/4eed4b60785c35d4 → arbol_estructura.png, boxplots_high_arbol.png, boxplots_high_logistica.png, calibracion_confirmacion.png, coeficientes_logistica.png, coincidencias_modelos.png, comparacion_protocolos.png, confirmacion_interna_arbol.png, confirmacion_interna_logistica.png, confirmacion_interna_referencia.png, errores_probabilidades_arbol.png, errores_probabilidades_logistica.png, exterior_OOF_arbol.png, exterior_OOF_logistica.png, exterior_OOF_referencia.png, historico_principal_arbol.png, historico_principal_dummy.png, historico_principal_logistica.png, historico_principal_random_forest.png, historico_prueba_logistica.png, impureza_arbol.png, kmeans_centroides.png, kmeans_indices.png, kmeans_perfiles.png, kmeans_riesgo.png, kmeans_silhouette.png, permutacion_arbol.png, permutacion_logistica.png, precision_recall_exterior.png, umbrales_interiores_arbol.png, umbrales_interiores_logistica.png, uso_principal_high_arbol.png, uso_principal_high_logistica.png
wrangler/05_EVALUACION/historico/4eed4b60785c35d4/wrangler/05_EVALUACION/scripts → __init__.py, auditoria.py, base.py, evaluacion.py, metricas.py, optimizacion.py, presentacion.py, umbrales.py, verificacion.py, visualizaciones.py
wrangler/05_EVALUACION/scripts → __init__.py, auditoria.py, base.py, evaluacion.py, metricas.py, optimizacion.py, presentacion.py, umbrales.py, verificacion.py, visualizaciones.py
wrangler/05_EVALUACION/scripts/iteracion_2 → __init__.py, analisis.py, busqueda.py, core.py, documentacion.py, figuras.py, inferencia.py, verificacion.py
wrangler/06_DESPLIEGUE/artefactos → dashboard-1366.png, dashboard-390.png, navegador.json, simulador.png, verificacion.json
wrangler/06_DESPLIEGUE/historico/fase3 → requirements-lock.txt, requirements.txt
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_0/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_0/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_1/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_1/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_2/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_2/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_3/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_3/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_4/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/exterior_4/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/seleccion_final/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/principal/seleccion_final/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_0/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_0/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_1/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_1/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_2/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_2/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_3/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_3/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_4/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/exterior_4/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/seleccion_final/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15, 16, 17, 18, 19
  20, 21, 22, 23
wrangler/05_EVALUACION/artefactos/4eed4b60785c35d4/sensibilidad/seleccion_final/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00, 01, 02, 03, 04, 05, 06, 07, 08, 09
  10, 11, 12, 13, 14, 15
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_0/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 048cbd1faf176555cea1, 0618580699610a58ca94, 062b518a4ceb7c6ef2f0, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 0e0fa228f65216ba3b4b, 11c964c9744570b1c0a7, 12fc7a6f02d03f8eee23, 15f1765c04dab2e37010
  1636fa870b3224285c29, 2769d9de75991f93e2ab, 27794efeee0e14eac192, 284e2cde0e99d7a71664, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca, 2f48f0289077369745ea, 31c7bf427d02a8fd77b5, 327fff5e2cbbcda3d64f
  3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3901ecd58300dbeeecb6, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3fe52422fd98000e41bd, 4047ae28366188fc43b4, 427c64c960a2d1e0aa3c
  427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 490209a98eb188fc563d, 4a2676c52554be710ecc, 53d1c128f445f3eab449, 542027647c3d1e2e2ff1, 5456f78381bf8448c871, 56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197
  5a658a84281a62afde47, 5f531d043958a825ca62, 60f981b2f8072c80d02a, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6a99e86a9bb92ba986e4, 6b4518bad249e23977dc, 6b5c31472fbe74fb06d5, 6c675129b80a1a8d3686, 6ea22a8bb01b0c638147
  70d4bd0ea60a7a9f1505, 717689d10ca66d228aa9, 76c3361ec61e02873555, 79953baab36fab03ac02, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 876804a03779cee0530e, 879ecbef4e966e90bba6
  8d7d684abe613d49bb59, 91a0dfdb21b094fe8691, 91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 92aef68f450c60cb5ba2, 93d2ffff61e5fb426ee0, 98d7cb657d68412c3fd9, 9a1c0afae71f90071661, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5
  9d0391058a673fe663fa, a26b7a7a73034b64ce9d, ab2b5185bc8ebd785ae6, ab7968c8d873cdb41b9e, aedb49bde0e1264d5c0c, b06c2eb04a1318944636, b078044344c4c1536b24, b36edb423c663e21cc90, b59895fb865b905ebd2c, b9305d80376d1953b295
  b9de02fac05e552afeba, bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2, bf4c154b601a29374187, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045, c6ac4e494fe4347fd98f
  c8df687ac8919ca3a80e, ca97873530828fa1cd24, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, d252740dcacd47be7384, d56b172503a811f97647, d7460accc10bd54af0b9, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9, dc576bbf8f69b57e0d8d
  dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e0763218d49cbcfda081, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e76c12d5ddece2301a91, e8abcef82a40b7e30650
  e9567f465199f7f4311f, e9af307223a38ca87eac, ea01964e75be45c277f1, edcab9a6490294b9b159, ef6108fe14f69191cfea, ef77dc33dc8f206e8369, f5c7adba5cfab4c6c45d, f61e4b180e51c92c67a3, f67438249c014bdc7360, fbac59eb2b42b96f36c5
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_0/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 07c2e6c6ca1f05b71604, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 323e01ba37dc27c164aa, 32d539b50f726bb46bb9, 33178f820196f6fe1b33, 3398726d451b21e0c245, 3501d3f7a5bddc50fa7b
  360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 42fa291e9445add0f5d9, 44a1601930c46e85b6c5, 45683498dbe57707c0a3, 47f550585d1bbe3ae283
  4b55f8ab7d3be0babef6, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04, 5b4f8864f82d4afa4e95
  604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6da728085b28943548c9, 6e58636363f5aa38a2c9
  6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7c936094faacf4cf9089
  7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc, 83336e2cfbef3ce5934d, 892459773e302bc5a2aa, 8970f4fcd9baf828a41e, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700
  8d09e6cf9bb5990c8de4, 91801177ae770bfa2fc9, 928839bfbe5289d97ffe, 94106affec37af6bcb1d, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a, a0c9902c49803f761078
  a17b4322f7873278db94, a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a68f1beb58422063d831, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, aca406fa26fca3852876, acd3957422a42ac8e923
  ad9a1412066413275af6, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c38c11570762c68a3bdc, c4eef13b3a7c16091b66
  c58d509a152c66feeb12, c7d2431141d181ace54f, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d
  dd42c32a61132ab3e235, e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e8b29f9634acbd93cdf7, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_1/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 01c1cf6ea8ce348c106a, 0204a2fe067f6239a1bb, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 0653d04bfbac5bd5d172, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 11c964c9744570b1c0a7, 15f1765c04dab2e37010
  1636fa870b3224285c29, 1dd6784ddfcf4a9d5b27, 255fa5e03c20f8d0bf2b, 2650ce325cea5c50779f, 2769d9de75991f93e2ab, 284e2cde0e99d7a71664, 28d64d26b3688a22c76c, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca
  3313827edc185805e9db, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3fb6928a05fde73227c3, 427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2
  44c923f4912b27b222ae, 490209a98eb188fc563d, 4a2676c52554be710ecc, 53d1c128f445f3eab449, 5456f78381bf8448c871, 56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a
  63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc, 6c675129b80a1a8d3686, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 78497de591a0ecc01a18
  7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 87a567889a22353f4ac1, 8ded64d3abb85c3b2513, 8e6e631820d787049f72, 90ab0009a2858d592bff, 91a0dfdb21b094fe8691, 91e38f0d0468089a9957
  91f0a03a2c9cce04086f, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d, a5680fa1be385a3d0f68, a5920713ed8db825ff62, a689cb0c10092c8ea808
  ab2b5185bc8ebd785ae6, ac2881c1ec662c69ca56, ae05dfe05adf941b7c8c, aedb49bde0e1264d5c0c, af1f3546facc2bc46de7, b2f5ea3c32544f09a8f0, b3b819aee29acd2fb83d, bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2, bd46df2de0c98ff88e71
  bf4c154b601a29374187, c0fc9d18c4ef6d000193, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045, c8df687ac8919ca3a80e, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc
  ccedc00a6e6ef91c7621, ce464206fc3a82533bcb, cfa3ce791e21484009ab, d319c5950221d19c17e2, d56b172503a811f97647, d677761d42105aa82743, d8a16e5264821be7fb35, d9d6f810af00619b66e7, db4ca4abc3a4ac23a9d9, dc576bbf8f69b57e0d8d
  dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e0ead223430304f790cf, e1888c6fe3aa799f5c43, e19eb1c8300fae20c33d, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650
  e9567f465199f7f4311f, e9af307223a38ca87eac, ea01964e75be45c277f1, ef6108fe14f69191cfea, f48940dc1ec8aac880fd, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f8411a54149f26bb2773, faa93be5582749d7436b, fbac59eb2b42b96f36c5
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_1/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 15310136f78935481d7e, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1a7537b0e083496b796c, 1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2, 323e01ba37dc27c164aa, 32d539b50f726bb46bb9
  33178f820196f6fe1b33, 3398726d451b21e0c245, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 44a1601930c46e85b6c5, 45683498dbe57707c0a3
  47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4bbf49ce022945d78f64, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04
  604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6da728085b28943548c9, 6e58636363f5aa38a2c9
  6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 7518db940c08bfb47e15, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de
  7c936094faacf4cf9089, 7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc, 7ed9a52037a5c7ad816d, 83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34
  8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700, 91801177ae770bfa2fc9, 94106affec37af6bcb1d, 965d8166277ec684e6bf, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9fd1cfd4ed8f9c586c1a, a0c9902c49803f761078
  a17b4322f7873278db94, a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a68f1beb58422063d831, a7f2c164f2a1288c0925, abc5ebef6f3546bdefa7, aca406fa26fca3852876, acd3957422a42ac8e923
  ad9a1412066413275af6, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c38c11570762c68a3bdc, c3def9439c35f189c8d3
  c4eef13b3a7c16091b66, c58d509a152c66feeb12, c7d2431141d181ace54f, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c
  d9388634d28a3f27a17d, dd42c32a61132ab3e235, e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_2/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 01c1cf6ea8ce348c106a, 0204a2fe067f6239a1bb, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 0653d04bfbac5bd5d172, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 11c964c9744570b1c0a7, 15f1765c04dab2e37010
  1636fa870b3224285c29, 206be026f6ca40e735e8, 2769d9de75991f93e2ab, 279f42f98fc21b5b830c, 284e2cde0e99d7a71664, 28d64d26b3688a22c76c, 2a3149c06c44a91cc3d4, 2ada90edeae560a39b10, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6
  2e27b72d336c0e34bfca, 31dd1ceb3a1de29a2510, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08
  427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871
  56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc, 6c675129b80a1a8d3686
  6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 90ab0009a2858d592bff, 91a0dfdb21b094fe8691
  91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d, a5920713ed8db825ff62, a7439a4e4fea7d1cf517
  a750366c3a0ff3d7ba8e, a7f7c51bff98e8e49085, ab2b5185bc8ebd785ae6, ae05dfe05adf941b7c8c, aedb49bde0e1264d5c0c, b2f5ea3c32544f09a8f0, b4b809e187e4f6576568, b5b92e95d36236a84fd7, b89cd8dbb4378068f634, b8a2508075ef3b4295f5
  bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2, bf340b9f2b4aadba66ad, bf4c154b601a29374187, c0fc9d18c4ef6d000193, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045
  c8df687ac8919ca3a80e, ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, cfa3ce791e21484009ab, d319c5950221d19c17e2, d56b172503a811f97647, d677761d42105aa82743, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9
  dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f
  e982363745050fb79b14, e9af307223a38ca87eac, ea01964e75be45c277f1, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f9b729af8f737fde863d, faa93be5582749d7436b, fbac59eb2b42b96f36c5, fcc560d7db129a0c4b12
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_2/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 15310136f78935481d7e, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1a7537b0e083496b796c, 1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 27267bfc97d2f9175575, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2, 323e01ba37dc27c164aa
  3398726d451b21e0c245, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 3ef80930bee4117d1aea, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 44a1601930c46e85b6c5, 45683498dbe57707c0a3
  47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04
  604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6f06ebc221e9620f4786
  710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc
  7ed9a52037a5c7ad816d, 80e2d454788c6fa829d2, 83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700
  91801177ae770bfa2fc9, 94106affec37af6bcb1d, 965d8166277ec684e6bf, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a, a090d96e8155941f0b71, a0c9902c49803f761078
  a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, abc5ebef6f3546bdefa7, aca406fa26fca3852876, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb
  b4e583ff0309b8e037b8, b6d8aba9db8608fed16a, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c3def9439c35f189c8d3, c4eef13b3a7c16091b66, c58d509a152c66feeb12, c7d2431141d181ace54f
  c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d, dd42c32a61132ab3e235, e18aa39265ebf623688e
  e371ff96e4e96a590d85, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e665d54b74bd268fdd2b, e8b29f9634acbd93cdf7, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_3/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00e831c28ac778b57114, 00f03e6f7ed6f05c29df, 01c1cf6ea8ce348c106a, 0204a2fe067f6239a1bb, 048cbd1faf176555cea1, 05fbff4abc3820f864bb, 062b518a4ceb7c6ef2f0, 0653d04bfbac5bd5d172, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7
  11c964c9744570b1c0a7, 12346606677f8600f442, 15f1765c04dab2e37010, 1636fa870b3224285c29, 2769d9de75991f93e2ab, 284e2cde0e99d7a71664, 28d64d26b3688a22c76c, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca
  31dd1ceb3a1de29a2510, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08, 427c64c960a2d1e0aa3c
  427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871, 56436bf48fb375555010
  56a8ca2b97b20a935232, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc, 6c675129b80a1a8d3686
  6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 8d57ccf5a4fee24dfb72, 90ab0009a2858d592bff
  91a0dfdb21b094fe8691, 91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9c482eabb5a7692f15a1, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d
  a5920713ed8db825ff62, a750366c3a0ff3d7ba8e, a7f7c51bff98e8e49085, ab2b5185bc8ebd785ae6, ae05dfe05adf941b7c8c, aedb49bde0e1264d5c0c, b2f5ea3c32544f09a8f0, b433ecfcb8b42f176d4a, b4b809e187e4f6576568, b5b92e95d36236a84fd7
  ba7de72bed21d4d208b5, bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2, bf4c154b601a29374187, c0fc9d18c4ef6d000193, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045
  c8df687ac8919ca3a80e, ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, cfa3ce791e21484009ab, d319c5950221d19c17e2, d56b172503a811f97647, d677761d42105aa82743, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9
  dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f
  e982363745050fb79b14, e9af307223a38ca87eac, ea01964e75be45c277f1, ecee29330fecf5698b26, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f9b729af8f737fde863d, faa93be5582749d7436b, fbac59eb2b42b96f36c5
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_3/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 07c2e6c6ca1f05b71604, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1a7537b0e083496b796c, 1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2, 323e01ba37dc27c164aa, 32d539b50f726bb46bb9, 33178f820196f6fe1b33
  3398726d451b21e0c245, 3501d3f7a5bddc50fa7b, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 42fa291e9445add0f5d9, 44a1601930c46e85b6c5
  45683498dbe57707c0a3, 47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4bbf49ce022945d78f64, 4cff9e3b0fdea1894835, 50daabd088503d22a7e6, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04
  5b4f8864f82d4afa4e95, 604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6da728085b28943548c9
  6e58636363f5aa38a2c9, 6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 7518db940c08bfb47e15, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d
  7c7aabfdeb4c5299a6de, 7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc, 7ed9a52037a5c7ad816d, 83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2
  8cd97d27482ae2f54700, 8d09e6cf9bb5990c8de4, 91801177ae770bfa2fc9, 928839bfbe5289d97ffe, 94106affec37af6bcb1d, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a
  a0c9902c49803f761078, a17b4322f7873278db94, a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925, abc5ebef6f3546bdefa7, aca406fa26fca3852876, acd3957422a42ac8e923
  ad9a1412066413275af6, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c38c11570762c68a3bdc, c3def9439c35f189c8d3
  c4eef13b3a7c16091b66, c58d509a152c66feeb12, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d
  dd42c32a61132ab3e235, e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_4/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 01c1cf6ea8ce348c106a, 0204a2fe067f6239a1bb, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 0653d04bfbac5bd5d172, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 11c964c9744570b1c0a7, 15f1765c04dab2e37010
  1636fa870b3224285c29, 2769d9de75991f93e2ab, 284e2cde0e99d7a71664, 28d64d26b3688a22c76c, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca, 31dd1ceb3a1de29a2510, 3526613f65c4a018f439, 35b83aae9f1e017fe83b
  3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08, 427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2
  490209a98eb188fc563d, 491245a1f9d5ded25527, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871, 56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197
  5e66210b4fe9598c47d2, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc, 6c675129b80a1a8d3686, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9
  7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 79e490b06664ce57a5c4, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 8b6dbe555622e3a4689e, 90ab0009a2858d592bff, 91a0dfdb21b094fe8691
  91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 94a6e3f623ce5aee3c4a, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d, a5920713ed8db825ff62
  a750366c3a0ff3d7ba8e, a7f7c51bff98e8e49085, ab2b5185bc8ebd785ae6, ae05dfe05adf941b7c8c, aedb49bde0e1264d5c0c, b2f5ea3c32544f09a8f0, b4b809e187e4f6576568, b5b92e95d36236a84fd7, bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2
  bf4c154b601a29374187, c0410ad9935cf8db66cb, c0fc9d18c4ef6d000193, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045, c8df687ac8919ca3a80e, ca80a7c87f2060c584cf
  cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, ce8fe12fb1285219bace, cfa3ce791e21484009ab, d26f4e2cfb16b1768b66, d319c5950221d19c17e2, d56b172503a811f97647, d677761d42105aa82743, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9
  dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f
  e982363745050fb79b14, e9af307223a38ca87eac, ea01964e75be45c277f1, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f9b729af8f737fde863d, faa93be5582749d7436b, fbac59eb2b42b96f36c5, fd050dd3ddf1fe2aea6a
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/exterior_4/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  059feb65af312e2f16f9, 061d75bf01d3c9999f58, 08ec1960b8202550ba5a, 13cd292add5e4020c5a1, 15310136f78935481d7e, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057, 1a7537b0e083496b796c, 1b66918a9bd237be0732
  1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 27267bfc97d2f9175575, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2, 323e01ba37dc27c164aa, 32d539b50f726bb46bb9, 3398726d451b21e0c245
  360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 3ef80930bee4117d1aea, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 44a1601930c46e85b6c5, 45683498dbe57707c0a3, 47f550585d1bbe3ae283
  4b55f8ab7d3be0babef6, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04, 604409711a0a01fb573d
  614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75
  718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 7518db940c08bfb47e15, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc
  7ed9a52037a5c7ad816d, 80e2d454788c6fa829d2, 83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700
  91801177ae770bfa2fc9, 94106affec37af6bcb1d, 965d8166277ec684e6bf, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a, a090d96e8155941f0b71, a0c9902c49803f761078
  a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, abc5ebef6f3546bdefa7, aca406fa26fca3852876, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb
  b4e583ff0309b8e037b8, b6d8aba9db8608fed16a, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c3def9439c35f189c8d3, c4eef13b3a7c16091b66, c58d509a152c66feeb12, c7d2431141d181ace54f
  c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d, dd42c32a61132ab3e235, e18aa39265ebf623688e
  e371ff96e4e96a590d85, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e665d54b74bd268fdd2b, e8b29f9634acbd93cdf7, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/seleccion_final/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00b18a0ae140543485dd, 00f03e6f7ed6f05c29df, 044a6ad95b04a62d2675, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 0aa019279caaaaf6047c, 0c1ba8911ea7b094962a, 11c964c9744570b1c0a7
  1353a04d94a5e63b0ab4, 15f1765c04dab2e37010, 1636fa870b3224285c29, 206be026f6ca40e735e8, 22f302d388923eb7db55, 2769d9de75991f93e2ab, 279f42f98fc21b5b830c, 284e2cde0e99d7a71664, 2a3149c06c44a91cc3d4, 2ada90edeae560a39b10
  2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca, 320aacb8804c6f91e766, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8dcd485de0679f44ab, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62
  3df4f650f172a9756402, 400cd8f7a6916685cc08, 427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272
  53d1c128f445f3eab449, 5456f78381bf8448c871, 56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e8cb33b7ae1827ef3d3, 60f981b2f8072c80d02a, 62d11cb9f508128383de, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734
  6b4518bad249e23977dc, 6c675129b80a1a8d3686, 6d3afbf5b5f826e1ddda, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 76c3361ec61e02873555, 78f2bdc5f0455108f83b, 7d300ee57a49bac98784, 7dfe56cbb9d98a23ebaf, 82c480576051691a500f
  84dddf15e8ef33a5de14, 85338ea88f13080fce15, 8cef59053563ed0c3ee0, 91a0dfdb21b094fe8691, 91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa
  a26b7a7a73034b64ce9d, a7439a4e4fea7d1cf517, a750366c3a0ff3d7ba8e, ab2b5185bc8ebd785ae6, aedb49bde0e1264d5c0c, b4b809e187e4f6576568, b5b92e95d36236a84fd7, b89cd8dbb4378068f634, b8a2508075ef3b4295f5, bad0f1dcba4fea5f96df
  bcc3d1785c68857d50a2, bf340b9f2b4aadba66ad, bf4c154b601a29374187, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5738232fa5dff3c4b72, c5f1a883c3047569a045, c8df687ac8919ca3a80e
  ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, d26f4e2cfb16b1768b66, d483f880dcf640463f50, d56b172503a811f97647, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9, dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b
  dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e6735bf281fa88b20425, e8abcef82a40b7e30650, e9567f465199f7f4311f, e982363745050fb79b14
  e9af307223a38ca87eac, ea01964e75be45c277f1, eb739b941977f2cb8a71, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f9b729af8f737fde863d, fbac59eb2b42b96f36c5, fcc560d7db129a0c4b12, febe6745fcc55939046f, ffa107df63e8c1184aac
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/principal/seleccion_final/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 07c2e6c6ca1f05b71604, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 27267bfc97d2f9175575, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 323e01ba37dc27c164aa, 32d539b50f726bb46bb9, 33178f820196f6fe1b33
  3398726d451b21e0c245, 3501d3f7a5bddc50fa7b, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 3ef80930bee4117d1aea, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 44a1601930c46e85b6c5
  45683498dbe57707c0a3, 47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4bbf49ce022945d78f64, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226
  55489d0259957fe34b7c, 57c4e886aa78a8b43d04, 604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7
  6a4a765de6cddb226fa2, 6da728085b28943548c9, 6e58636363f5aa38a2c9, 6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 7518db940c08bfb47e15, 75c239430733852f03e6
  77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc, 7ed9a52037a5c7ad816d, 83336e2cfbef3ce5934d, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee
  8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700, 91801177ae770bfa2fc9, 94106affec37af6bcb1d, 965d8166277ec684e6bf, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393
  9fd1cfd4ed8f9c586c1a, a0c9902c49803f761078, a17b4322f7873278db94, a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, abc5ebef6f3546bdefa7
  aca406fa26fca3852876, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c4eef13b3a7c16091b66, c58d509a152c66feeb12
  c7d2431141d181ace54f, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d, dd42c32a61132ab3e235
  e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e8b29f9634acbd93cdf7, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_0/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 0204a2fe067f6239a1bb, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 11c964c9744570b1c0a7, 15555e10b22c7fd483f3, 15f1765c04dab2e37010, 1636fa870b3224285c29
  1831a2a458fc0fdb3432, 206be026f6ca40e735e8, 2769d9de75991f93e2ab, 279f42f98fc21b5b830c, 284e2cde0e99d7a71664, 2a3149c06c44a91cc3d4, 2ada90edeae560a39b10, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca
  31dd1ceb3a1de29a2510, 330c8048f279b0150244, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08
  427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871
  56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 62dff5b53ec48281f142, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc
  6c675129b80a1a8d3686, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 8df3b6323cde57b604fc
  90ab0009a2858d592bff, 91a0dfdb21b094fe8691, 91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d
  a5920713ed8db825ff62, a5f8350295c08e077d77, a7439a4e4fea7d1cf517, a750366c3a0ff3d7ba8e, ab2b5185bc8ebd785ae6, aedb49bde0e1264d5c0c, b4b809e187e4f6576568, b5b92e95d36236a84fd7, b5c93a113059eb2893ab, b89cd8dbb4378068f634
  b8a2508075ef3b4295f5, bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2, bf340b9f2b4aadba66ad, bf4c154b601a29374187, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045
  c8df687ac8919ca3a80e, ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, d319c5950221d19c17e2, d56b172503a811f97647, d8a16e5264821be7fb35, d982ebdeced1ed866926, db4ca4abc3a4ac23a9d9, dc576bbf8f69b57e0d8d
  dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f, e982363745050fb79b14
  e9af307223a38ca87eac, ea01964e75be45c277f1, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f6ff52d12b375f4f44b9, f7937fe120a4d49d0766, f9b729af8f737fde863d, fbac59eb2b42b96f36c5, fcc560d7db129a0c4b12, febe6745fcc55939046f
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_0/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  059feb65af312e2f16f9, 061d75bf01d3c9999f58, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02
  243ea3c95387f8bd25bf, 27267bfc97d2f9175575, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2, 32d539b50f726bb46bb9, 33178f820196f6fe1b33, 3398726d451b21e0c245, 360c2dbcfc06b6101543, 3666243e486c0f3decc4
  397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 3ef80930bee4117d1aea, 4086e27f72c22f1b0491, 44a1601930c46e85b6c5, 45683498dbe57707c0a3, 47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4bbf49ce022945d78f64, 4cff9e3b0fdea1894835
  4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04, 5b4f8864f82d4afa4e95, 604409711a0a01fb573d, 614e88a358bc8e0fc4b1
  621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6da728085b28943548c9, 6e58636363f5aa38a2c9, 6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75
  718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 7518db940c08bfb47e15, 75c239430733852f03e6, 77965e2c606d754bf9c9, 7c7aabfdeb4c5299a6de, 7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc, 80e2d454788c6fa829d2
  83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8970f4fcd9baf828a41e, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700, 8d09e6cf9bb5990c8de4
  91801177ae770bfa2fc9, 928839bfbe5289d97ffe, 94106affec37af6bcb1d, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9fd1cfd4ed8f9c586c1a, a090d96e8155941f0b71, a0c9902c49803f761078, a17b4322f7873278db94
  a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, abc5ebef6f3546bdefa7, aca406fa26fca3852876, acd3957422a42ac8e923, adbf2b62ecb81df2719e
  af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, b6d8aba9db8608fed16a, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c4eef13b3a7c16091b66, c58d509a152c66feeb12, c7d2431141d181ace54f
  c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d, dd42c32a61132ab3e235, e18aa39265ebf623688e
  e371ff96e4e96a590d85, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e665d54b74bd268fdd2b, e8b29f9634acbd93cdf7, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_1/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00e831c28ac778b57114, 00f03e6f7ed6f05c29df, 0204a2fe067f6239a1bb, 044a6ad95b04a62d2675, 048cbd1faf176555cea1, 05fbff4abc3820f864bb, 062b518a4ceb7c6ef2f0, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 0aa019279caaaaf6047c
  11c964c9744570b1c0a7, 12346606677f8600f442, 1353a04d94a5e63b0ab4, 15f1765c04dab2e37010, 1636fa870b3224285c29, 2769d9de75991f93e2ab, 284e2cde0e99d7a71664, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca
  31dd1ceb3a1de29a2510, 320aacb8804c6f91e766, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08
  427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871
  56436bf48fb375555010, 56a8ca2b97b20a935232, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e8cb33b7ae1827ef3d3, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734
  6b4518bad249e23977dc, 6c675129b80a1a8d3686, 6d3afbf5b5f826e1ddda, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14
  85338ea88f13080fce15, 8d57ccf5a4fee24dfb72, 90ab0009a2858d592bff, 91a0dfdb21b094fe8691, 91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5
  9c482eabb5a7692f15a1, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d, a5920713ed8db825ff62, a750366c3a0ff3d7ba8e, ab2b5185bc8ebd785ae6, aedb49bde0e1264d5c0c, af3d99ff40de980928d2, b433ecfcb8b42f176d4a, b4b809e187e4f6576568
  b5b92e95d36236a84fd7, ba7de72bed21d4d208b5, bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2, bf4c154b601a29374187, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5738232fa5dff3c4b72
  c5f1a883c3047569a045, c61c5be9b0cdf2fd54e8, c8df687ac8919ca3a80e, ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, d319c5950221d19c17e2, d56b172503a811f97647, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9
  dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f
  e982363745050fb79b14, e9af307223a38ca87eac, ea01964e75be45c277f1, eb739b941977f2cb8a71, ecee29330fecf5698b26, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f9b729af8f737fde863d, fbac59eb2b42b96f36c5
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_1/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 07c2e6c6ca1f05b71604, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 323e01ba37dc27c164aa, 32d539b50f726bb46bb9, 33178f820196f6fe1b33, 3398726d451b21e0c245
  3501d3f7a5bddc50fa7b, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 3ef80930bee4117d1aea, 4086e27f72c22f1b0491, 42fa291e9445add0f5d9, 44a1601930c46e85b6c5, 45683498dbe57707c0a3
  47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04
  604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6e58636363f5aa38a2c9
  6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7c936094faacf4cf9089
  7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc, 83336e2cfbef3ce5934d, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700, 8d09e6cf9bb5990c8de4
  91801177ae770bfa2fc9, 928839bfbe5289d97ffe, 94106affec37af6bcb1d, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a, a0c9902c49803f761078, a17b4322f7873278db94
  a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a68f1beb58422063d831, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, abc5ebef6f3546bdefa7, aca406fa26fca3852876, acd3957422a42ac8e923
  ad9a1412066413275af6, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c38c11570762c68a3bdc, c4eef13b3a7c16091b66
  c58d509a152c66feeb12, c7d2431141d181ace54f, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d
  dd42c32a61132ab3e235, e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e8b29f9634acbd93cdf7, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_2/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 01c1cf6ea8ce348c106a, 0204a2fe067f6239a1bb, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 0653d04bfbac5bd5d172, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 11c964c9744570b1c0a7, 15f1765c04dab2e37010
  1636fa870b3224285c29, 206be026f6ca40e735e8, 2769d9de75991f93e2ab, 279f42f98fc21b5b830c, 284e2cde0e99d7a71664, 28d64d26b3688a22c76c, 2a3149c06c44a91cc3d4, 2ada90edeae560a39b10, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6
  2e27b72d336c0e34bfca, 31dd1ceb3a1de29a2510, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08
  427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871
  56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc, 6c675129b80a1a8d3686
  6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 90ab0009a2858d592bff, 91a0dfdb21b094fe8691
  91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d, a5920713ed8db825ff62, a7439a4e4fea7d1cf517
  a750366c3a0ff3d7ba8e, a7f7c51bff98e8e49085, ab2b5185bc8ebd785ae6, ae05dfe05adf941b7c8c, aedb49bde0e1264d5c0c, b2f5ea3c32544f09a8f0, b4b809e187e4f6576568, b5b92e95d36236a84fd7, b89cd8dbb4378068f634, b8a2508075ef3b4295f5
  bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2, bf340b9f2b4aadba66ad, bf4c154b601a29374187, c0fc9d18c4ef6d000193, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045
  c8df687ac8919ca3a80e, ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, cfa3ce791e21484009ab, d319c5950221d19c17e2, d56b172503a811f97647, d677761d42105aa82743, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9
  dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f
  e982363745050fb79b14, e9af307223a38ca87eac, ea01964e75be45c277f1, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f9b729af8f737fde863d, faa93be5582749d7436b, fbac59eb2b42b96f36c5, fcc560d7db129a0c4b12
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_2/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 07c2e6c6ca1f05b71604, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 15310136f78935481d7e, 159b93780380dd90f012, 15ed7be8c34fd6c7e906
  1650e83f905f94327057, 1a7537b0e083496b796c, 1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 27267bfc97d2f9175575, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2
  323e01ba37dc27c164aa, 32d539b50f726bb46bb9, 3398726d451b21e0c245, 3501d3f7a5bddc50fa7b, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 4086e27f72c22f1b0491, 421df96be0541d63fa01
  44a1601930c46e85b6c5, 45683498dbe57707c0a3, 47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4bbf49ce022945d78f64, 4cff9e3b0fdea1894835, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226
  55489d0259957fe34b7c, 57c4e886aa78a8b43d04, 5b4f8864f82d4afa4e95, 604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 6a34f42144b38090e0f7
  6a4a765de6cddb226fa2, 6da728085b28943548c9, 6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 7518db940c08bfb47e15, 75c239430733852f03e6, 77965e2c606d754bf9c9
  78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7d9b9f9146f538cdabdc, 7ed9a52037a5c7ad816d, 80e2d454788c6fa829d2, 83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8970f4fcd9baf828a41e, 8b6e02bc9fc0c2e1436d
  8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700, 8d09e6cf9bb5990c8de4, 91801177ae770bfa2fc9, 928839bfbe5289d97ffe, 94106affec37af6bcb1d, 965d8166277ec684e6bf, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc
  9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a, a0c9902c49803f761078, a17b4322f7873278db94, a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925
  abc5ebef6f3546bdefa7, aca406fa26fca3852876, acd3957422a42ac8e923, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3
  c3def9439c35f189c8d3, c4eef13b3a7c16091b66, c58d509a152c66feeb12, c7d2431141d181ace54f, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd
  d812eef7c48860ffba6c, d9388634d28a3f27a17d, dd42c32a61132ab3e235, e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_3/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 01c1cf6ea8ce348c106a, 0204a2fe067f6239a1bb, 044a6ad95b04a62d2675, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 0653d04bfbac5bd5d172, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 0aa019279caaaaf6047c
  11c964c9744570b1c0a7, 1353a04d94a5e63b0ab4, 15f1765c04dab2e37010, 1636fa870b3224285c29, 2769d9de75991f93e2ab, 284e2cde0e99d7a71664, 28d64d26b3688a22c76c, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca
  31dd1ceb3a1de29a2510, 320aacb8804c6f91e766, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08
  427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871
  56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e8cb33b7ae1827ef3d3, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc
  6c675129b80a1a8d3686, 6d3afbf5b5f826e1ddda, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15
  90ab0009a2858d592bff, 91a0dfdb21b094fe8691, 91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d
  a5920713ed8db825ff62, a750366c3a0ff3d7ba8e, a7f7c51bff98e8e49085, ab2b5185bc8ebd785ae6, ae05dfe05adf941b7c8c, aedb49bde0e1264d5c0c, b2f5ea3c32544f09a8f0, b4b809e187e4f6576568, b5b92e95d36236a84fd7, bad0f1dcba4fea5f96df
  bcc3d1785c68857d50a2, bf4c154b601a29374187, c0fc9d18c4ef6d000193, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5738232fa5dff3c4b72, c5f1a883c3047569a045, c8df687ac8919ca3a80e
  ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, cfa3ce791e21484009ab, d26f4e2cfb16b1768b66, d319c5950221d19c17e2, d56b172503a811f97647, d677761d42105aa82743, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9
  dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f
  e982363745050fb79b14, e9af307223a38ca87eac, ea01964e75be45c277f1, eb739b941977f2cb8a71, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f9b729af8f737fde863d, faa93be5582749d7436b, fbac59eb2b42b96f36c5
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_3/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 07c2e6c6ca1f05b71604, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 323e01ba37dc27c164aa, 32d539b50f726bb46bb9, 33178f820196f6fe1b33, 3398726d451b21e0c245
  3501d3f7a5bddc50fa7b, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 3ef80930bee4117d1aea, 4086e27f72c22f1b0491, 42fa291e9445add0f5d9, 44a1601930c46e85b6c5, 45683498dbe57707c0a3
  47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04
  604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6e58636363f5aa38a2c9
  6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7c936094faacf4cf9089
  7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc, 83336e2cfbef3ce5934d, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700, 8d09e6cf9bb5990c8de4
  91801177ae770bfa2fc9, 928839bfbe5289d97ffe, 94106affec37af6bcb1d, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a, a0c9902c49803f761078, a17b4322f7873278db94
  a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a68f1beb58422063d831, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, abc5ebef6f3546bdefa7, aca406fa26fca3852876, acd3957422a42ac8e923
  ad9a1412066413275af6, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c38c11570762c68a3bdc, c4eef13b3a7c16091b66
  c58d509a152c66feeb12, c7d2431141d181ace54f, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d
  dd42c32a61132ab3e235, e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e8b29f9634acbd93cdf7, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_4/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00f03e6f7ed6f05c29df, 01c1cf6ea8ce348c106a, 0204a2fe067f6239a1bb, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 0653d04bfbac5bd5d172, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 11c964c9744570b1c0a7, 15f1765c04dab2e37010
  1636fa870b3224285c29, 2769d9de75991f93e2ab, 284e2cde0e99d7a71664, 28d64d26b3688a22c76c, 2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca, 31dd1ceb3a1de29a2510, 3526613f65c4a018f439, 35b83aae9f1e017fe83b
  3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62, 3df4f650f172a9756402, 3e1eef6eff0f8be622c8, 400cd8f7a6916685cc08, 427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2
  490209a98eb188fc563d, 491245a1f9d5ded25527, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272, 53d1c128f445f3eab449, 5456f78381bf8448c871, 56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197
  5e66210b4fe9598c47d2, 5e995ef9466dbae11a0f, 60f981b2f8072c80d02a, 63978930bf6c69cecffe, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734, 6b4518bad249e23977dc, 6c675129b80a1a8d3686, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9
  7549f67f9bdf1e2b0888, 76c3361ec61e02873555, 79e490b06664ce57a5c4, 7d300ee57a49bac98784, 82c480576051691a500f, 84dddf15e8ef33a5de14, 85338ea88f13080fce15, 8b6dbe555622e3a4689e, 90ab0009a2858d592bff, 91a0dfdb21b094fe8691
  91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 94a6e3f623ce5aee3c4a, 9692decbfad67c9d8025, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa, a26b7a7a73034b64ce9d, a5920713ed8db825ff62
  a750366c3a0ff3d7ba8e, a7f7c51bff98e8e49085, ab2b5185bc8ebd785ae6, ae05dfe05adf941b7c8c, aedb49bde0e1264d5c0c, b2f5ea3c32544f09a8f0, b4b809e187e4f6576568, b5b92e95d36236a84fd7, bad0f1dcba4fea5f96df, bcc3d1785c68857d50a2
  bf4c154b601a29374187, c0410ad9935cf8db66cb, c0fc9d18c4ef6d000193, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5f1a883c3047569a045, c8df687ac8919ca3a80e, ca80a7c87f2060c584cf
  cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, ce8fe12fb1285219bace, cfa3ce791e21484009ab, d26f4e2cfb16b1768b66, d319c5950221d19c17e2, d56b172503a811f97647, d677761d42105aa82743, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9
  dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b, dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e8abcef82a40b7e30650, e9567f465199f7f4311f
  e982363745050fb79b14, e9af307223a38ca87eac, ea01964e75be45c277f1, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f7937fe120a4d49d0766, f9b729af8f737fde863d, faa93be5582749d7436b, fbac59eb2b42b96f36c5, fd050dd3ddf1fe2aea6a
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/exterior_4/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 15310136f78935481d7e, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1a7537b0e083496b796c, 1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 27267bfc97d2f9175575, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2, 323e01ba37dc27c164aa
  3398726d451b21e0c245, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 3ef80930bee4117d1aea, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 44a1601930c46e85b6c5, 45683498dbe57707c0a3
  47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226, 55489d0259957fe34b7c, 57c4e886aa78a8b43d04
  604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7, 6a4a765de6cddb226fa2, 6f06ebc221e9620f4786
  710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 75c239430733852f03e6, 77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7cad60958e36bbf578d0, 7d9b9f9146f538cdabdc
  7ed9a52037a5c7ad816d, 80e2d454788c6fa829d2, 83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee, 8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700
  91801177ae770bfa2fc9, 94106affec37af6bcb1d, 965d8166277ec684e6bf, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393, 9fd1cfd4ed8f9c586c1a, a090d96e8155941f0b71, a0c9902c49803f761078
  a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925, ab6e1e66caaf574eb150, abc5ebef6f3546bdefa7, aca406fa26fca3852876, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb
  b4e583ff0309b8e037b8, b6d8aba9db8608fed16a, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c3def9439c35f189c8d3, c4eef13b3a7c16091b66, c58d509a152c66feeb12, c7d2431141d181ace54f
  c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d, dd42c32a61132ab3e235, e18aa39265ebf623688e
  e371ff96e4e96a590d85, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e4dbd22cb3da4ce9e444, e665d54b74bd268fdd2b, e8b29f9634acbd93cdf7, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/seleccion_final/interiores/arbol/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  00b18a0ae140543485dd, 00f03e6f7ed6f05c29df, 044a6ad95b04a62d2675, 048cbd1faf176555cea1, 062b518a4ceb7c6ef2f0, 080d163a0929fa98f527, 094ee7e4c56b0a538ad7, 0aa019279caaaaf6047c, 0c1ba8911ea7b094962a, 11c964c9744570b1c0a7
  1353a04d94a5e63b0ab4, 15f1765c04dab2e37010, 1636fa870b3224285c29, 206be026f6ca40e735e8, 22f302d388923eb7db55, 2769d9de75991f93e2ab, 279f42f98fc21b5b830c, 284e2cde0e99d7a71664, 2a3149c06c44a91cc3d4, 2ada90edeae560a39b10
  2cf0c1cf86fde0282ad7, 2e0ea6f2fa830b75eae6, 2e27b72d336c0e34bfca, 320aacb8804c6f91e766, 3526613f65c4a018f439, 35b83aae9f1e017fe83b, 3b8dcd485de0679f44ab, 3b8efd8a250dbfaea9c0, 3c525b75d2edb905f9ca, 3de3789286d8571cbe62
  3df4f650f172a9756402, 400cd8f7a6916685cc08, 427c64c960a2d1e0aa3c, 427ce28e0c74e6bb1ba2, 44c923f4912b27b222ae, 4713ba247a4250a214c2, 490209a98eb188fc563d, 4a2676c52554be710ecc, 4c85d25ab2e8d509a631, 5255ed163a92dde2f272
  53d1c128f445f3eab449, 5456f78381bf8448c871, 56436bf48fb375555010, 580374261f03a8c0e429, 5863438647f0bfdfb197, 5e8cb33b7ae1827ef3d3, 60f981b2f8072c80d02a, 62d11cb9f508128383de, 64d9d7bb0190d424ad16, 69b452b3b20ed6633734
  6b4518bad249e23977dc, 6c675129b80a1a8d3686, 6d3afbf5b5f826e1ddda, 6ea22a8bb01b0c638147, 717689d10ca66d228aa9, 76c3361ec61e02873555, 78f2bdc5f0455108f83b, 7d300ee57a49bac98784, 7dfe56cbb9d98a23ebaf, 82c480576051691a500f
  84dddf15e8ef33a5de14, 85338ea88f13080fce15, 8cef59053563ed0c3ee0, 91a0dfdb21b094fe8691, 91e38f0d0468089a9957, 91f0a03a2c9cce04086f, 98d7cb657d68412c3fd9, 9aff32eb140115be22a7, 9c2b70e0b1a7564f17b5, 9d0391058a673fe663fa
  a26b7a7a73034b64ce9d, a7439a4e4fea7d1cf517, a750366c3a0ff3d7ba8e, ab2b5185bc8ebd785ae6, aedb49bde0e1264d5c0c, b4b809e187e4f6576568, b5b92e95d36236a84fd7, b89cd8dbb4378068f634, b8a2508075ef3b4295f5, bad0f1dcba4fea5f96df
  bcc3d1785c68857d50a2, bf340b9f2b4aadba66ad, bf4c154b601a29374187, c1767bde8dc5814fd442, c20fdf9afd012bcea9db, c4970092e8c07548e141, c5583ca2638590317cab, c5738232fa5dff3c4b72, c5f1a883c3047569a045, c8df687ac8919ca3a80e
  ca80a7c87f2060c584cf, cbbe4b44afb672b5fd57, cbd21e071c3958b70cfc, d26f4e2cfb16b1768b66, d483f880dcf640463f50, d56b172503a811f97647, d8a16e5264821be7fb35, db4ca4abc3a4ac23a9d9, dc576bbf8f69b57e0d8d, dcae02626cf51eb9f93b
  dd9917d69483616e362e, ddb4a17aa4823207dfa7, e02c4a908c1ccb072b52, e1888c6fe3aa799f5c43, e1f6e7d98990e6f32051, e324a861e1702873be18, e6735bf281fa88b20425, e8abcef82a40b7e30650, e9567f465199f7f4311f, e982363745050fb79b14
  e9af307223a38ca87eac, ea01964e75be45c277f1, eb739b941977f2cb8a71, ef6108fe14f69191cfea, f5c7adba5cfab4c6c45d, f9b729af8f737fde863d, fbac59eb2b42b96f36c5, fcc560d7db129a0c4b12, febe6745fcc55939046f, ffa107df63e8c1184aac
wrangler/05_EVALUACION/artefactos/ac56acd954f89171/sensibilidad/seleccion_final/interiores/logistica/<subcarpeta> → ajustes.json, probabilidades.npz, recibo.json
  049e9a046c4ecee53841, 059feb65af312e2f16f9, 061d75bf01d3c9999f58, 07c2e6c6ca1f05b71604, 08ec1960b8202550ba5a, 0ac1a8efba7187b6b3cb, 13cd292add5e4020c5a1, 159b93780380dd90f012, 15ed7be8c34fd6c7e906, 1650e83f905f94327057
  1a7537b0e083496b796c, 1b66918a9bd237be0732, 1c9918ff6798c567453b, 1d7c95fc6adfc42f0a02, 243ea3c95387f8bd25bf, 27267bfc97d2f9175575, 2ac12baa70b597eb0da9, 2c73ce295df0ec9c7126, 2f1c81a556d25bd9d6d2, 323e01ba37dc27c164aa
  32d539b50f726bb46bb9, 3398726d451b21e0c245, 3501d3f7a5bddc50fa7b, 360c2dbcfc06b6101543, 3666243e486c0f3decc4, 397d46ec5091cdbd89bd, 3b52a70318dcff4040b9, 4086e27f72c22f1b0491, 421df96be0541d63fa01, 44a1601930c46e85b6c5
  45683498dbe57707c0a3, 47f550585d1bbe3ae283, 4b55f8ab7d3be0babef6, 4bbf49ce022945d78f64, 4cff9e3b0fdea1894835, 4f7aa15939452cfc7481, 50daabd088503d22a7e6, 517f20d743286740a3b9, 52be449776c627b54b49, 53b462b0e991dfd13226
  55489d0259957fe34b7c, 57c4e886aa78a8b43d04, 604409711a0a01fb573d, 614e88a358bc8e0fc4b1, 61e4d9fe7fe19532002a, 621b82ca55bc926ce68c, 657e9708173488a04f63, 66e10ad69b194f7123a5, 681178ce4b03ee6f0e38, 6a34f42144b38090e0f7
  6a4a765de6cddb226fa2, 6da728085b28943548c9, 6e58636363f5aa38a2c9, 6f06ebc221e9620f4786, 710f55ce3ffc5dea6f75, 718f444090f8f0515d6d, 72b11fe2847030fe5a91, 7315d0819b2d9c910047, 7518db940c08bfb47e15, 75c239430733852f03e6
  77965e2c606d754bf9c9, 78086f96462d1169038d, 7c7aabfdeb4c5299a6de, 7d9b9f9146f538cdabdc, 7ed9a52037a5c7ad816d, 83336e2cfbef3ce5934d, 871388ee34ea97a0fe96, 892459773e302bc5a2aa, 8b6e02bc9fc0c2e1436d, 8b87011ff7acc242deee
  8b9c67a97f46ddfc1b34, 8c619c809b4c7e3fe7c2, 8cd97d27482ae2f54700, 91801177ae770bfa2fc9, 94106affec37af6bcb1d, 965d8166277ec684e6bf, 97cee4ed5f0e9279c8b4, 991d8718d38fd53f8bdc, 9ae1ea6cae1bf17e5e8e, 9bf0fbeecfcb28ec5393
  9fd1cfd4ed8f9c586c1a, a090d96e8155941f0b71, a0c9902c49803f761078, a17b4322f7873278db94, a1f2e1db97078af956ae, a1f6b08c4b4eb29687ea, a392db1ffffcd10b4ddc, a48964ce3098b77d883e, a7f2c164f2a1288c0925, abc5ebef6f3546bdefa7
  aca406fa26fca3852876, adbf2b62ecb81df2719e, af5dd19486f9a698d7bb, b4e583ff0309b8e037b8, ba9fd6ea891a83795528, bb4b6c2e5088684409a0, bdb1138583bc7d8c8a83, be642a6a97b884a101c3, c3def9439c35f189c8d3, c4eef13b3a7c16091b66
  c58d509a152c66feeb12, c7d2431141d181ace54f, c9e3e08c1c3961f875d5, ca931291018750271e08, ce9541e5aa9fa684a80d, cf08f38b3e5dfdcb2ec9, cfa713c94266b56585c6, d763de58c48a3dd404fd, d812eef7c48860ffba6c, d9388634d28a3f27a17d
  dd42c32a61132ab3e235, e18aa39265ebf623688e, e47dc23a5c5ce4abc5ac, e4c2923e7fd57148dad4, e8b29f9634acbd93cdf7, f6919be334254baf85fd, fbbc9e524ed1552e7c9c, fc1dc8d130dd3ea23063, fdbbb11245c971a3f75c, febff341c10fbcbaf8ce
```

</details>

## Anexo B. Destinos sin resolver y rutas montadas

### Enlaces de documentos actuales o complementarios

| Archivo | Ubicación | Destino |
| --- | --- | --- |
| `docs/notebook_eduanalytics_md.ipynb` | C6:9 | `docs/PROCEDENCIA_DATASET.md` |
| `edu_analitycs_clusterizacion_kmeans.ipynb` | C24:26 | `h4_1_kmeans_ejemplo.ipynb` |
| `tools/presentacion_eduanalytics_h2.html` | 242 | `docs/PROCEDENCIA_DATASET.md` |
| `tools/reportes_analisis_dataset_principal.html` | 41 | `docs/PROCEDENCIA_DATASET.md` |

### Enlaces en instantáneas parciales

| Archivo | Ubicación | Destino |
| --- | --- | --- |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md` | 47 | `figuras/3db94eb69df3c875/principal_logistica_confusion.png` |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md` | 59 | `figuras/3db94eb69df3c875/principal_arbol_confusion.png` |
| `wrangler/04_MODELADO/artefactos/3db94eb69df3c875/publicacion/wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md` | 71 | `figuras/3db94eb69df3c875/principal_random_forest_confusion.png` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/docs/notebook_eduanalytics_md.ipynb` | C6:9 | `docs/PROCEDENCIA_DATASET.md` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | 129 | `ENTREGABLES/` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | 130 | `ENTREGABLES/edu_analitycs_arbol_decision_clasificacion.ipynb` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | 131 | `ENTREGABLES/edu_analitycs_Regresion_Logistica.ipynb` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | 132 | `ENTREGABLES/h3_03_evaluacion1_grupal_proyecto_crisp.ipynb` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | 156 | `docs/DICCIONARIO_DATOS.md` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | 157 | `docs/VERIFICACION_FASES_1_2_3.md` |
| `wrangler/05_EVALUACION/historico/4eed4b60785c35d4/README.md` | 158 | `wrangler/04_MODELADO/README_FASE4.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 27 | `docs/notebook_eduanalytics_md.ipynb` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 128 | `docs/notebook_eduanalytics_md.ipynb` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 129 | `ENTREGABLES/` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 130 | `ENTREGABLES/edu_analitycs_arbol_decision_clasificacion.ipynb` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 131 | `ENTREGABLES/edu_analitycs_Regresion_Logistica.ipynb` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 132 | `ENTREGABLES/h3_03_evaluacion1_grupal_proyecto_crisp.ipynb` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 133 | `wrangler/` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 155 | `docs/notebook_eduanalytics_md.ipynb` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 156 | `docs/DICCIONARIO_DATOS.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 157 | `docs/VERIFICACION_FASES_1_2_3.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 158 | `wrangler/04_MODELADO/README_FASE4.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 162 | `wrangler/05_EVALUACION/README.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 163 | `wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 212 | `wrangler/05_EVALUACION/06_segunda_optimizacion.ipynb` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 213 | `wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 214 | `wrangler/05_EVALUACION/README.md` |
| `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/README.md` | 215 | `wrangler/05_EVALUACION/artefactos/ac56acd954f89171/seleccion_final.json` |

### Rutas de montaje comprobadas por HTTP o por el navegador

| Archivo | Ubicación | Destino |
| --- | --- | --- |
| `app/frontend/index.html` | 8 | `./ui/assets/brand.webp` |
| `app/frontend/index.html` | 9 | `./ui/style.css` |
| `app/frontend/index.html` | 10 | `./vendor/plotly.min.js` |
| `app/frontend/index.html` | 11 | `./ui/config.js` |
| `app/frontend/index.html` | 12 | `./ui/app.js` |
| `app/frontend/index.html` | 18 | `./ui/assets/brand.webp` |
