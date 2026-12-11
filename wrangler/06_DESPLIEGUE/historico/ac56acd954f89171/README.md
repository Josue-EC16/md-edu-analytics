# EduAnalytics: Análisis de Patrones de Uso de IA Generativa y Riesgo de Burnout Estudiantil

## Presentación del proyecto

**Universidad:** Universidad Privada Franz Tamayo (UNIFRANZ)

**Materia:** Minería de Datos

### Integrantes

- Milenka Melody Chuquimia Osco
- Edson Teddy Tito Chuquimia
- Carlos Daniel Valverde Mendoza
- Alvaro Luis Carlos del Carpio Blanco
- Marcelo Josue Escobar Chipana

## Descripción general

EduAnalytics es un proyecto de minería de datos orientado al análisis de patrones de uso de inteligencia artificial generativa en estudiantes y su relación con variables académicas y de bienestar. Parte de un conjunto de datos obtenido de Kaggle que reúne información sobre uso de IA, hábitos de estudio, rendimiento académico, dependencia percibida, ansiedad, retención de habilidades y nivel de riesgo de burnout.

## Qué busca lograr

El proyecto busca identificar patrones de uso de IA generativa y hábitos académicos asociados con los niveles de riesgo de burnout, para apoyar el análisis de perfiles y futuras estrategias de uso responsable.

El proyecto analiza asociaciones presentes en el dataset; la etiqueta de riesgo de burnout no equivale a un diagnóstico clínico.

Para más detalles, consultar el [cuaderno de información general del proyecto](docs/notebook_eduanalytics_md.ipynb).

---

## Dataset del proyecto

El dataset utilizado en este proyecto se encuentra en la carpeta `dataset/` y se llama `ai_student_impact_dataset (1).csv`.

- URL: https://www.kaggle.com/datasets/ranaghulamnabi/ai-usage-and-student-academic-performance-analysis
- Título publicado: **AI Usage & Student Academic Performance Analysis**.
- Usuario publicador: **ranaghulamnabi**; nombre mostrado: **Coding expert G.N**.
- Licencia declarada por Kaggle: **CC0: Public Domain**.
- Versión consultada: **1**, única versión enumerada; nota: `Initial release`.
- Fecha de creación de esa versión según metadatos: **2026-05-15T18:10:29.143Z**. No es la fecha de descarga del equipo.
- Archivo contenido en el ZIP: `ai_student_impact_dataset (1).csv`; el ZIP contiene solamente ese CSV.

## Requisitos del Sistema e Instalación Paso a Paso

Para que cualquier persona pueda ejecutar y probar localmente cualquier notebook (`.ipynb`) o script (`.py`) del proyecto, debe seguir estos pasos:

### 1. Requisitos Previos (Software a Instalar)

- **Python:** Usar la versión auditada **Python 3.10.6** para reproducir las verificaciones. No se acredita aquí compatibilidad con otras versiones. Verificar con:
  ```powershell
  python --version
  ```
- **Git:** Para clonar el repositorio y respetar los finales de línea configurados en `.gitattributes`.
- **Editor / IDE:** [Visual Studio Code](https://code.visualstudio.com/) con la extensión de **Python** y **Jupyter**, o en su defecto **JupyterLab** / **Jupyter Notebook**.

---

### 2. Pasos de Instalación y Configuración del Entorno

#### Paso 1: Abrir la terminal en la raíz del proyecto

Abrir PowerShell o CMD (en Windows) o la terminal (en Linux/macOS) en la carpeta raíz del repositorio (`md-edu-analytics`).

#### Paso 2: Crear el entorno virtual aislado (`.venv`)

- **Windows (PowerShell / CMD):**
  ```powershell
  python -m venv .venv
  ```
- **Linux / macOS:**
  ```bash
  python3 -m venv .venv
  ```

#### Paso 3: Activar el entorno virtual

- **Windows (PowerShell):**
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
  _(Si PowerShell bloquea la ejecución de scripts, ejecutar previamente: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`)_
- **Windows (CMD):**
  ```cmd
  .venv\Scripts\activate.bat
  ```
- **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

#### Paso 4: Instalar las dependencias del proyecto

Actualizar pip e instalar los paquetes fijados en `requirements.txt`:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

`requirements.txt` aplica `requirements-lock.txt` como restricciones, conservando las 66 dependencias resueltas. El entorno fijado permite reproducir el experimento; no garantiza identidad de bytes entre plataformas diferentes.

#### Paso 5: Comprobar la integridad de la instalación

Verificar que no existan conflictos de paquetes ejecutando:

```powershell
pip check
```

_(Debe responder: `No broken requirements found.`)_

#### Paso 6: Registrar el kernel para Jupyter y VS Code

Para que VS Code o Jupyter reconozcan el entorno con el nombre oficial del proyecto:

```powershell
python -m ipykernel install --user --name eduanalytics-py3106 --display-name "EduAnalytics (Python 3.10.6)"
```

---

## Cómo Ejecutar y Probar el Proyecto

### A. Para Ejecutar Notebooks (`.ipynb`)

1. Abrir VS Code o ejecutar `jupyter notebook`.
2. Abrir cualquier cuaderno del repositorio:
   - **Cuaderno Maestro de Referencia (CRISP-DM Fases 1 a 5):** [`docs/notebook_eduanalytics_md.ipynb`](docs/notebook_eduanalytics_md.ipynb).
   - **Entregables Autónomos (100% aislados):** En la carpeta [`ENTREGABLES/`](ENTREGABLES/):
     - [`edu_analitycs_arbol_decision_clasificacion.ipynb`](ENTREGABLES/edu_analitycs_arbol_decision_clasificacion.ipynb) (Árbol de Decisión CART).
     - [`edu_analitycs_Regresion_Logistica.ipynb`](ENTREGABLES/edu_analitycs_Regresion_Logistica.ipynb) (Regresión Logística Multinomial).
     - [`h3_03_evaluacion1_grupal_proyecto_crisp.ipynb`](ENTREGABLES/h3_03_evaluacion1_grupal_proyecto_crisp.ipynb) (CRISP-DM Fases 1 a 4).
   - **Flujo Modular de Wrangler:** En [`wrangler/`](wrangler/) (`01_entendimiento_negocio`, `02_comprension_datos_eda`, `03_preparacion_datos`, `04_MODELADO/`).
3. En la esquina superior derecha del notebook, seleccionar el kernel: **EduAnalytics (Python 3.10.6)** o el intérprete `.venv`.
4. Seleccionar **Restart Kernel and Run All** (Reiniciar y ejecutar todo).

### B. Para Ejecutar Scripts de Automatización y Modelado (`.py`)

Con el entorno virtual activado:

- **Auditoría general de Fases 1, 2 y 3:**
  ```powershell
  python tools/verificar_proyecto.py
  ```
- **Automatización del Modelado (Fase 4):**
  ```powershell
  python tools/ejecutar_modelado.py comparar
  python tools/verificar_modelado.py
  ```

---

## Documentación Complementaria

- [Cuaderno Maestro de Referencia (CRISP-DM Fases 1 a 5)](docs/notebook_eduanalytics_md.ipynb)
- [Diccionario de Variables y Datos](docs/DICCIONARIO_DATOS.md)
- [Verificación y Auditoría de Fases 1, 2 y 3](docs/VERIFICACION_FASES_1_2_3.md)
- [Manual de Modelado y Protocolo Experimental (Fase 4)](wrangler/04_MODELADO/README_FASE4.md)

## Fase 5 · Primera iteración: dictamen histórico

La Fase 5 está implementada en [wrangler/05_EVALUACION](wrangler/05_EVALUACION/README.md).
El [informe ejecutado](wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md) separa resultados históricos,
validación anidada y confirmación interna. Árbol candidato principal, logística secundaria y K-Means
descriptivo; Random Forest solo histórico, sin nuevos ajustes.

En la confirmación interna de 7.500 registros:

| Modelo | Macro F1 | Precision High | Recall High | FN High |
|---|---:|---:|---:|---:|
| Referencia reajustada | 0.534845 | 66.39% | 47.68% | 980 |
| Árbol | 0.533385 | 62.24% | 52.80% | 884 |
| Logística ajustada | 0.534326 | 61.48% | 53.34% | 874 |

**Dictamen:** sin mejora aceptable bajo los criterios establecidos. Ambos clasificadores reducen
High omitidos y superan Precision High del 60 %, pero pierden Macro F1 frente a la referencia comparable.
Permanecen **experimentales, no aprobados para despliegue predictivo**. La logística no sustituye
automáticamente al árbol. K-Means queda **aprobado con restricciones para descripción académica**,
con silhouette aproximado 0,163, por debajo de la meta >0,60.

Las metas Macro F1 ≥0,78, Recall High ≥85 % y silhouette >0,60 fueron declaradas por el responsable
en Fase 5; no se atribuyen retroactivamente a Fase 1. El KPI continúa en **24,974 %**.

Los verificadores heredados pasan en la revisión aislada e7d0cf0a; en la copia actual señalan el README
posterior a sus huellas. No se cambiaron los manifiestos históricos para ocultarlo. La Fase 5 tiene
verificaciones propias de datos, pliegues, modelos, reglas y artefactos; consultar sus resultados ejecutados.

Fase 6 está **especificada y pendiente de implementación**. No se creó dashboard. El despliegue
predictivo de los clasificadores de esa primera iteración no está autorizado bajo sus criterios.
**Confirmación externa independiente pendiente.** No hay aprobación clínica o institucional,
ni evidencia de causalidad, detección anticipada o reducción real del burnout.

<!-- EDUANALYTICS_ITERACION_2_INICIO -->
## Fase 5 · Segunda iteración de optimización

Experimento **`ac56acd954f89171`**, posterior a `4eed4b60785c35d4`, cuyo dictamen de pérdida cero se conserva intacto. Segunda iteración completa, ejecutada y verificada; ver evidencias y alcance de las pruebas en sus artefactos.

La nueva tolerancia de Macro F1 **0,005** es una decisión exploratoria posterior a los resultados anteriores; también se exige Precision High ≥0,60 y mejora estricta de Recall High, en OOF exterior y confirmación. F2 High complementa la selección. No se modificaron datos, particiones ni el KPI **24,974 %**.

Confirmación interna sobre las mismas 7.500 muestras históricas (no prueba ni cohorte externa):

| family | macro_f1 | precision_high | recall_high | f2_high | accuracy | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 | 0.533733 | 980 | 452 |
| arbol | 0.528369 | 0.628812 | 0.517352 | 0.536367 | 0.520533 | 904 | 572 |
| logistica | 0.533938 | 0.593610 | 0.565403 | 0.570828 | 0.528133 | 814 | 725 |

**arbol: No aprobado**; **logistica: No aprobado**. K-means conserva aprobación descriptiva con restricciones; no se volvió a ajustar. La logística no sustituye automáticamente al árbol y no hay combinación de modelos.

Se completaron 2880 configuraciones por escenario/pliegue/familia agregados, 7257 ajustes nuevos y 1452 reutilizaciones de ajustes verificadas. No son configuraciones todas distintas globalmente: el límite es 120 por familia/proceso interior. Random Forest: cero ajustes nuevos.

- [Notebook de segunda optimización](wrangler/05_EVALUACION/06_segunda_optimizacion.ipynb).
- [Informe consolidado de Fase 5](wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md).
- [Comandos, reproducción y carga](wrangler/05_EVALUACION/README.md).
- [Dictamen y artefactos actuales](wrangler/05_EVALUACION/artefactos/ac56acd954f89171/seleccion_final.json).

Fase 6 queda especificada, sin dashboard. Los artefactos aprobados solo podrán utilizarse como prototipos académicos retrospectivos con restricciones. **Confirmación externa independiente pendiente.** Sin aprobación clínica o institucional, causalidad, detección anticipada ni evidencia de reducción real de burnout.
<!-- EDUANALYTICS_ITERACION_2_FIN -->
