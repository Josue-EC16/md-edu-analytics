# EduAnalytics: Análisis de patrones de uso de IA generativa y riesgo de burnout estudiantil

![Logotipo oficial de EduAnalytics](LogoTipo_EduAnalytics.webp)

**Universidad Privada Franz Tamayo — UNIFRANZ · Minería de Datos · Grupo 5**

- Milenka Melody Chuquimia Osco
- Edson Teddy Tito Chuquimia
- Carlos Daniel Valverde Mendoza
- Álvaro Luis Carlos del Carpio Blanco
- Marcelo Josué Escobar Chipana

**Objetivo general.** Identificar patrones de uso de IA generativa y hábitos académicos asociados con niveles elevados de riesgo de burnout, para apoyar la detección de perfiles de mayor riesgo y futuras estrategias de uso responsable de IA en estudiantes.

La aplicación académica explora asociaciones retrospectivas entre los registros de estudiantes universitarios representados en el CSV. UNIFRANZ corresponde al equipo. La población de procedencia y la fórmula de la etiqueta siguen sin acreditarse. [Objetivo y alcance](docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md) · [Repositorio oficial](https://github.com/Josue-EC16/md-edu-analytics)

## Datos y resultados

| Datos originales | Resultado |
|---|---:|
| Registros y variables | 50.000 × 16 |
| Etiquetas Low / Medium / High | 16.369 / 21.144 / 12.487 |
| KPI observado | **24,974 %** |
| IA semanal media Low / Medium / High | 4,64 / 7,35 / 15,21 h |
| Entrenamiento / validación / prueba histórica | 35.000 / 7.500 / 7.500 |

El KPI es `100 × 12.487 / 50.000` y describe etiquetas del CSV. Kaggle registró versión 1 y licencia declarada CC0 en la consulta archivada. [Procedencia](docs/PROCEDENCIA_DATASET.md) · [Diccionario](docs/DICCIONARIO_DATOS.md)

| Artefacto | Alcance | Evidencia de confirmación interna |
|---|---|---|
| Árbol con argmax, Fase 5 I1 | Demostración experimental | F1 macro 0,533385, Precision High 62,24 %, Recall High 52,80 % |
| Logística `C=1`, peso High×2 y umbral 0,55, Fase 5 I1 | Demostración experimental | F1 macro 0,534326, Precision High 61,48 %, Recall High 53,34 % |
| K-means, 3 perfiles | Descriptivo con restricciones | Silhouette 0,163155436 en 10.000 registros. El perfil de mayor uso reúne 46,84 % de todos los High. |

Los criterios de aceptación predictiva quedaron incumplidos en ambas iteraciones. La optimización de Fase 5 conservó los dictámenes. Random Forest se conserva como comparador histórico. La detección anticipada, la interpretación clínica, la causalidad, la representatividad institucional y la reducción efectiva del burnout quedan sin demostración. La confirmación externa está pendiente. [Evaluación](wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md)

## Aplicación académica local

**Navegador → API FastAPI → CSV y artefactos verificados.** Python 3.10.6, FastAPI, Uvicorn, Pandas, scikit-learn 1.7.2 y Joblib en el backend. HTML, CSS, JavaScript y Plotly local en la interfaz.

Los doce módulos son dashboard, exploración, análisis segmentado, árbol de decisión, regresión logística, simulador, K-means, evaluación, recomendaciones, exportación, metodología y Acerca del proyecto.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Abrir [localhost:8000](http://localhost:8000) o [Swagger local](http://localhost:8000/docs) tras iniciar la aplicación. En Linux/macOS se usa `.venv/bin/python`. La demo estática conserva la narrativa y los resultados descriptivos e indica cuándo una operación requiere FastAPI.

```powershell
& $py deployment/build_static_demo.py --output .cache/pages/eduanalytics
& $py -m http.server 8001 --bind 127.0.0.1 --directory .cache/pages
```

Abrir [demo bajo subdirectorio](http://localhost:8001/eduanalytics/). La preparación de la distribución no implica publicación en Internet. [Preparación de alojamiento](deployment/README.md)

## Pruebas y verificación

```powershell
& $py -m pytest -q
& $py tools/verificar_integridad.py historico
& $py tools/probar_navegador_despliegue.py --output .cache/qa/navegador
& $py tools/verificar_despliegue.py --browser .cache/qa/navegador/navegador.json --output .cache/qa/verificacion.json
```

Usa un destino nuevo por ejecución. El verificador histórico contrasta las revisiones originales y sus manifiestos. El verificador vigente comprueba el entorno, la inferencia congelada y una corrida de navegador ligada a las huellas del código y sus entradas. [Entorno reproducible](docs/ENTORNO_PROYECTO.md)

![Dashboard vigente en Chromium](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/navegador/inicio-1366.png)
![Iteraciones de CRISP-DM en Chromium](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/navegador/metodologia-1366.png)

## Índice documental

| Fase | Fuente canónica | Estado |
|---|---|---|
| 1. Negocio | [Cuaderno de negocio](wrangler/01_ENTENDIMIENTO_NEGOCIO/01_entendimiento_negocio.ipynb) | Alcance, problema, objetivos e indicador establecidos |
| 2. Datos | [EDA](wrangler/02_COMPRENSION_DATOS/02_comprension_datos_eda.ipynb) | Calidad, distribuciones y asociaciones |
| 3. Preparación | [Cuaderno](wrangler/03_PREPARACION_DATOS/03_preparacion_datos.ipynb) y [manifiesto](wrangler/03_PREPARACION_DATOS/artefactos/manifest.json) | Datos, particiones y predictores congelados |
| 4. Modelado | [Informe](wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md) y [selección](wrangler/04_MODELADO/05_comparacion_y_seleccion.ipynb) | Comparación y prueba interna histórica |
| 5. Evaluación | [Informe consolidado](wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md) y [notebook de iteración 2](wrangler/05_EVALUACION/06_segunda_optimizacion.ipynb) | Dos iteraciones, dictámenes y perfiles |
| 6. Despliegue | [Guía, manuales y evidencias](wrangler/06_DESPLIEGUE/README.md) y [notebook](wrangler/06_DESPLIEGUE/01_despliegue.ipynb) | Aplicación académica local y demo estática |

- **Vigentes.** [Informe final del proyecto](wrangler/06_DESPLIEGUE/INFORME_FINAL_PROYECTO.md), [correcciones y seguimiento](INFORME_CORRECCIONES_Y_ALINEACION_EDUANALYTICS.md), [verificación final](INFORME_VERIFICACION_FINAL_EDUANALYTICS.md) y [acta](ACTA_CIERRE_PROYECTO_EDUANALYTICS.md).
- **Complementarios para presentación.** [Cuaderno maestro](docs/notebook_eduanalytics_md.ipynb), [síntesis grupal](ENTREGABLES/h3_03_evaluacion1_grupal_proyecto_crisp_presentacion.ipynb), [árbol](ENTREGABLES/edu_analitycs_arbol_decision_clasificacion_presentacion.ipynb), [logística](ENTREGABLES/edu_analitycs_Regresion_Logistica_presentacion.ipynb) y [segmentación](edu_analitycs_clusterizacion_kmeans.ipynb).
- **Históricos.** Los cuadernos grupales sin sufijo `_presentacion` preservan su redacción original. El [reporte HTML didáctico](tools/reportes_analisis_dataset_principal.html) requiere Internet para algunas bibliotecas y fuentes. La aplicación principal opera con recursos locales.
- **Instantáneas de reproducción.** Los directorios `historico/` y `publicacion/` conservan cortes parciales. [Contexto, fuentes canónicas y referencias archivadas](wrangler/06_DESPLIEGUE/INFORME_FINAL_PROYECTO.md) · [Auditoría original](INFORME_AUDITORIA_INTEGRAL_EDUANALYTICS.md)
