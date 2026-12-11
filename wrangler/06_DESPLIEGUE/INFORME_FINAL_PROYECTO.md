# Informe final · EduAnalytics

## 1. Resumen ejecutivo

EduAnalytics integró seis fases de CRISP-DM en una aplicación académica local. El CSV contiene 50.000 registros y 16 variables. El 24,974 % tiene la etiqueta High. Las asociaciones y los perfiles permiten formular preguntas sobre hábitos de estudio. Los dos clasificadores sirven como demostraciones experimentales.

## 2. Identidad institucional

**EduAnalytics: Análisis de patrones de uso de IA generativa y riesgo de burnout estudiantil.** Universidad Privada Franz Tamayo — UNIFRANZ, Minería de Datos, Grupo 5. Integran el equipo Milenka Melody Chuquimia Osco, Edson Teddy Tito Chuquimia, Carlos Daniel Valverde Mendoza, Álvaro Luis Carlos del Carpio Blanco y Marcelo Josué Escobar Chipana.

## 3. Contexto

El uso de IA generativa tiene distintas intensidades y propósitos. El análisis combina esas variables con hábitos académicos, rendimiento, dependencia percibida y ansiedad durante exámenes.

## 4. Problema

Saber si un estudiante usa IA ofrece información limitada para comprender qué hábitos se observan junto con niveles distintos de la etiqueta. El proyecto compara comportamientos y perfiles dentro de los datos disponibles.

## 5. Objetivo general

Identificar patrones de uso de IA generativa y hábitos académicos asociados con niveles elevados de riesgo de burnout, para apoyar la detección de perfiles de mayor riesgo y futuras estrategias de uso responsable de IA en estudiantes.

## 6. Objetivos específicos acreditados

La Fase 1 establece comprender el uso de IA, identificar variables asociadas a cada etiqueta, analizar relaciones entre uso, dependencia, ansiedad, estudio y rendimiento, reconocer perfiles y preparar clasificadores. La regresión para rendimiento y la evaluación institucional de propuestas permanecen como líneas secundarias. [Documento general, sección 5](../../docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md)

## 7. Alcance

Los análisis se refieren a registros universitarios completos del CSV. El público de la aplicación incluye al equipo, docentes y otros lectores académicos. UNIFRANZ es la universidad del equipo. La procedencia institucional de la población sigue sin acreditarse.

## 8. Dataset y procedencia

La consulta archivada registró la publicación de Kaggle versión 1 de `ranaghulamnabi` con licencia declarada CC0. El CSV original de este repositorio usa punto y coma. El control de equivalencia con la publicación y las huellas se documentan en la [ficha de procedencia](../../docs/PROCEDENCIA_DATASET.md).

## 9. Diccionario de datos

El diccionario separa identificador, variables descriptivas continuas y discretas, categóricas, booleano y objetivo `Burnout_Risk_Level`. Conserva nombres y dominios observados. [Diccionario](../../docs/DICCIONARIO_DATOS.md)

## 10. KPI principal

| Etiqueta | Registros | Porcentaje |
|---|---:|---:|
| Low | 16.369 | 32,738 % |
| Medium | 21.144 | 42,288 % |
| High | 12.487 | 24,974 % |

KPI observado = 100 × 12.487 / 50.000 = **24,974 %**. La tasa filtrada usa el total del subconjunto. Seleccionar High produce 100 % por construcción. Las recomendaciones de concentración se suspenden al restringir la etiqueta.

## 11. Metodología CRISP-DM

Negocio → Datos → Preparación → Modelado → Evaluación → Despliegue. La evaluación volvió a Modelado dos veces. Cada retorno conservó su protocolo, referencia comparable y dictamen.

## 12. Entendimiento del negocio

Se definieron población, unidad de análisis, objetivo, alcance y línea base. La Fase 1 documenta criterios propios de finalización. [Cuaderno](../01_ENTENDIMIENTO_NEGOCIO/01_entendimiento_negocio.ipynb)

## 13. Entendimiento de los datos

Se verificaron cero nulos y duplicados completos, y 50.000 identificadores únicos. El uso medio semanal de IA es 4,64 h en Low, 7,35 en Medium y 15,21 en High. El EDA diferencia Spearman para asociaciones monotónicas y Pearson para relaciones lineales, entre ellas GPA inicial y final. [EDA](../02_COMPRENSION_DATOS/02_comprension_datos_eda.ipynb)

## 14. Preparación

Se preservaron los registros y extremos plausibles. El pipeline supervisado excluye identificador y etiqueta. El escenario principal usa 14 predictores y el de sensibilidad excluye GPA final y retención. La semilla 42 preservó 35.000, 7.500 y 7.500 registros en entrenamiento, validación y prueba interna. La codificación y el escalado se ajustaron dentro del entrenamiento correspondiente. [Manifiesto](../03_PREPARACION_DATOS/artefactos/manifest.json)

## 15. Modelado

Dummy, regresión logística, árbol y Random Forest se compararon en validación. La logística `C=100` obtuvo Macro F1 de 0,534845 en validación y 0,534332 en prueba interna, con 1.025 falsos negativos High. La ventaja descriptiva sobre Dummy carece de una prueba de significación en ese protocolo. [Informe Fase 4](../04_MODELADO/INFORME_FASE4_MODELADO.md)

## 16. Evaluación

Fase 5 separó evaluación exterior OOF de confirmación fija. Utilizó referencias entrenadas en contexto comparable. La muestra de prueba histórica se conservó para diagnóstico y no aportó decisiones de selección en Fase 5.

## 17. Primera optimización

Exigió mejora de Recall High, Precision High ≥0,60 y pérdida cero de Macro F1. En confirmación interna, el árbol y la logística aumentaron Recall High, con Macro F1 inferior a la referencia.

## 18. Segunda optimización

Admitió 0,005 de pérdida de Macro F1 e incorporó F2 High como complemento. En confirmación, el árbol perdió más Macro F1 de lo permitido y la logística obtuvo 59,36 % de Precision High, debajo de 60 %. Se preserva el dictamen de ambos. Las metas F1 macro ≥0,78, Recall High ≥85 % y silhouette >0,60 se registraron posteriormente como aspiraciones y quedaron incumplidas. No se localizó un Charter independiente que las estableciera originalmente. [Evaluación consolidada](../05_EVALUACION/INFORME_FINAL_FASE_5.md)

## 19. Segmentación K-means

Tres perfiles, seis variables y 50.000 asignaciones. Silhouette 0,163155436 sobre 10.000 registros y ARI 0,976717–0,981335. El perfil de mayor uso de IA representa 19,53 % del CSV. Contiene 59,90 % de High y concentra 46,84 % de todos los High. La separación limitada restringe el uso a descripción. [Segmentación](../05_EVALUACION/informes/evaluacion_kmeans.md)

## 20. Modelos de demostración

| Artefacto de Fase 5 I1 en confirmación interna (7.500) | Accuracy | Macro F1 | Precision High | Recall High | F2 High |
|---|---:|---:|---:|---:|---:|
| Árbol argmax | 52,57 % | 0,533385 | 62,24 % | 52,80 % | 0,544544 |
| Logística `C=1`, High×2, umbral 0,55 | 52,97 % | 0,534326 | 61,48 % | 53,34 % | 0,547878 |

F2 High fue recalculado retrospectivamente para I1. El catálogo carga los artefactos congelados con sus configuraciones originales. Los clasificadores siguen siendo experimentales. Random Forest solo aparece en comparaciones históricas. [Catálogo](../../app/repository.py)

## 21. Despliegue

FastAPI sirve una aplicación local y recursos de interfaz. Una demo estática ofrece analítica y narrativa con datos agregados. Las operaciones que requieren inferencia o filtrado en servidor quedan señalizadas en la demo. La publicación queda pendiente de aprobación posterior.

## 22. Arquitectura

Navegador → FastAPI → CSV, agregados y modelos congelados. El frontend usa HTML, CSS, JavaScript y Plotly local. `/health/live` comprueba el proceso y `/health/ready` devuelve 503 cuando un componente obligatorio está degradado. [Manual técnico](MANUAL_TECNICO.md)

## 23. Funcionalidades

Dashboard, exploración, segmentación, árbol, logística, simulador, K-means, evaluación, recomendaciones, exportación, metodología y ficha institucional. Los CSV agregados incluyen distribución, estadísticas y contexto. El heatmap identifica método, escala, filtros y tamaño.

## 24. Pruebas

La [evidencia vigente](artefactos/cierre_20261202/verificacion.json) vincula las huellas, la inferencia, el entorno y la prueba de navegador. [Informe de pruebas](INFORME_PRUEBAS.md)

## 25. Data Storytelling y Gestalt

La pestaña metodológica organiza por proximidad preguntas, métodos, evidencia y decisiones. Una línea conecta fases y dos retornos visuales explican la iteración. Las tarjetas, reglas y gráficos mantienen la paleta de la aplicación y usan etiquetas además de color.

## 26. Cumplimiento de objetivos

Se documentaron patrones, asociaciones y relevancia según cada modelo. K-means aportó perfiles descriptivos. La optimización y los clasificadores quedaron como productos experimentales con criterios conjuntos incumplidos.

## 27. Limitaciones

Se desconocen el método de recolección, representatividad, temporalidad y fórmula de la etiqueta. El carácter real o sintético sigue sin confirmar. La evaluación sigue siendo retrospectiva y no demuestra causalidad, validez institucional, diagnóstico clínico, detección temprana o efecto sobre burnout.

## 28. Conclusiones

El propósito analítico y académico se alcanzó en el CSV. La selección de los modelos para la demostración preserva los dictámenes y permite explorar sus errores. El KPI describe la línea base observada de 24,974 %. [Conclusiones](CONCLUSIONES.md)

## 29. Recomendaciones

Usar los resultados para formular preguntas y diseñar estudios educativos futuros. Evitar intervenciones individuales basadas en la etiqueta o en umbrales de los modelos.

## 30. Trabajo futuro

Documentar adecuadamente la etiqueta, obtener una cohorte compatible, verificar validez externa, probar el contenedor y revisar recursos y condiciones de redistribución antes de alojar la aplicación. [Alojamiento](../../deployment/README.md)

## 31. Referencias y vigencia

- **Vigente:** este informe, la [guía de despliegue](README.md) y el [entorno reproducible](../../docs/ENTORNO_PROYECTO.md).
- **Histórico:** Fase 4 y sus resultados. La [copia equivalente del informe de I2](../05_EVALUACION/informes/segunda_optimizacion.md) se preserva byte por byte porque su manifiesto registra la huella. Las futuras actualizaciones consolidadas corresponden al [informe canónico de Fase 5](../05_EVALUACION/INFORME_FINAL_FASE_5.md).
- **Complementario:** notebook maestro, notebooks de presentación en `ENTREGABLES` y material HTML didáctico. El reporte didáctico utiliza recursos de Internet independientemente de la aplicación principal.
- **Instantáneas de reproducción:** Fase 3 refiere a `e7d0cf0a` y Fase 4 al paquete `3db94eb69df3c875/publicacion`. La I1 conserva contexto en `historico/4eed4b60785c35d4`. El cierre de I2 se preserva como parte de `historico/ac56acd954f89171` en Fase 6. Se incluyen los archivos requeridos por cada manifiesto. Los 28 enlaces internos sin destino indicados en el anexo B de la [auditoría](../../INFORME_AUDITORIA_INTEGRAL_EDUANALYTICS.md) remiten al árbol completo, cuyos materiales complementarios, figuras o carpetas pueden estar fuera de la instantánea.

## 32. Evidencias de cierre

[Notebook de despliegue](01_despliegue.ipynb) · [Navegador](artefactos/cierre_20261202/navegador/navegador.json) · [Plan de mantenimiento](PLAN_MANTENIMIENTO.md) · [Acta técnica](../../ACTA_CIERRE_PROYECTO_EDUANALYTICS.md)
