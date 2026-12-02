# EduAnalytics · Fase 5: evaluación y nueva iteración de modelado

Árbol candidato principal, regresión logística secundaria y K-Means descriptivo, cada uno con dictamen propio. Random Forest se conserva como comparación histórica: **cero entrenamientos nuevos**. No hay votación, stacking ni sustitución automática entre clasificadores. No se implementa Fase 6 ni dashboard.

El informe final y `artefactos/<id>/seleccion_final.json` contienen el resultado real, incluido cualquier modelo no aprobado. La creación de notebooks no equivale al cierre: consultar las evidencias de ejecución y verificación.

## Entorno y comandos

Python **3.10.6** y scikit-learn **1.7.2**. Se reutilizan `requirements.txt` y `requirements-lock.txt` de la raíz; no se añadieron dependencias. `joblib` y `threadpoolctl` ya estaban fijadas en el lock. Desde raíz, con el intérprete verificado:

```powershell
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py auditar --historicos
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py preparar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py optimizar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py congelar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py confirmar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py exportar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py analizar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py kmeans
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py informar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py verificar
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py notebooks --desde raiz
.venv/Scripts/python.exe tools/ejecutar_evaluacion.py notebooks --desde carpeta
```

`todo` realiza las etapas experimentales, informe, pruebas y los dos recorridos de notebooks después de auditar y preparar. Las búsquedas válidas se reutilizan mediante recibos; no se repiten al ejecutar los notebooks. Los modelos de confirmación también se reutilizan. Una confirmación interrumpida después de iniciarse produce un error para preservar evidencia, sin reiniciar selección en silencio.

Desde `wrangler/05_EVALUACION`, usar `../../.venv/Scripts/python.exe ../../tools/ejecutar_evaluacion.py ...`. Los notebooks funcionan desde raíz y desde su carpeta, con kernel nuevo. La ruta de entrada se resuelve desde el repositorio, sin rutas absolutas del equipo.

## Protocolo congelado

Se conservan los CSV de Fase 3, su orden y pertenencia: 35.000 entrenamiento, 7.500 validación y 7.500 prueba histórica. Las fábricas de Fase 3 producen preprocesadores nuevos; las seis entradas de K-Means permanecen separadas de los 14/12 predictores supervisados. Student_ID, _row_id y objetivo no entran en X.

Se reutilizan cinco pliegues exteriores históricos y se crean tres interiores estratificados con semilla 42. Cada ajuste aprende categorías, escalado y pesos balanced exclusivamente en su entrenamiento. La selección de parámetros y umbrales utiliza probabilidades interiores OOF; los exteriores evalúan el procedimiento. La referencia logística C100 sin pesos se reajusta en exactamente las mismas muestras, sin reutilizar el pipeline histórico de 42.500 registros.

El árbol evalúa 24 configuraciones, seis por estrategia de pesos, incluyendo la histórica y ambas impurezas. Logística evalúa 16 combinaciones. Se comparan argmax y 13 umbrales High de 0,20 a 0,80, paso 0,05, reutilizando probabilidades sin volver a entrenar por umbral. Si P(High) alcanza el umbral, asignar High; de lo contrario elegir entre Low/Medium. Las probabilidades se alinean por classes_ antes de aplicar la regla. Los empates de argmax respetan el orden alfabético real de sklearn.

La selección interior maximiza Recall High entre configuraciones con Precision High ≥0,60 y Macro F1 sin pérdida respecto de la referencia interior. Sin configuraciones factibles se conserva el mejor argmax por Macro F1 como diagnóstico explícito. Después se exige mejora estricta de Recall y los otros dos requisitos en el agregado exterior y en una única confirmación fija, además de factibilidad en la selección final interior. Tolerancia 1e-12; no se redondea para aprobar.

La selección final se obtiene sobre los 35.000 registros mediante tres pliegues interiores, no escogiendo el mejor ajuste de un exterior. Ambas familias se congelan antes de la confirmación. La sensibilidad de 12 variables no determina el escenario final. No hay SMOTE, recortes, cambio de etiquetas o selección automática de variables.

**Prueba histórica está bloqueada para nuevos candidatos.** Sus predicciones guardadas solo se usan como diagnóstico retrospectivo. Integridad puede leer bytes o reconstruir registros; eso no autoriza seleccionar con prueba. Validación fija ya se utilizó históricamente y todo el CSV fue explorado: la confirmación actual es interna, no externa.

## Criterios y dictámenes

La Fase 1 verificable no fijaba metas numéricas. F1 macro ≥0,78, Recall High ≥85 % y silhouette >0,60 se documentan como metas declaradas por el responsable en esta fase, sin alterar retroactivamente Fase 1. Su cumplimiento se distingue de mejora interna, utilidad académica y aptitud institucional.

Cada clasificador recibe aprobación individual. El árbol no se aprueba por decisión de arquitectura. Logística no lo reemplaza automáticamente. Los modelos no aprobados se guardan para reproducción experimental; no se exporta un reajuste como si estuviera aprobado. Los aprobados se reajustarían con 42.500 registros conservando configuración y regla, con métricas anteriores claramente atribuidas al modelo evaluado de 35.000.

K-Means se juzga por interpretación, estabilidad y calidad de separación, sin Accuracy ni F1 intrínsecos. Conserva tres perfiles y la muestra histórica de silhouette, con índices adicionales. La aprobación descriptiva puede ser restringida por separación limitada y meta técnica incumplida.

## Artefactos y carga

`configuraciones/` contiene auditoría, resultados reales de verificadores heredados y protocolo visible. `artefactos/experimento_actual.json` identifica un experimento por entradas, versiones y código de entrenamiento. Dentro se guardan:

- `particiones/`: asignaciones de pliegues, posiciones y trazabilidad.
- `principal/` y `sensibilidad/`: probabilidades interiores, configuraciones, umbrales, modelos exteriores y predicciones OOF.
- `confirmacion/`: seis modelos exactos evaluados —referencia y dos familias por escenario—, predicciones y métricas.
- `comparaciones/`: métricas globales/por clase, errores, pesos, umbrales, diferencias y coincidencias.
- `interpretabilidad/`: coeficientes, importancias, reglas, estructura y rutas.
- `kmeans/`: segmentador completo, centroides, índices, estabilidad y asignaciones.
- `modelos_finales/`: selección y únicamente pipelines reajustados cuando existe aprobación.
- `criterios_cumplimiento.json`, `seleccion_final.json`, `especificacion_fase6.json`, pruebas, tiempos y manifiesto.

Los archivos de resultados necesarios, incluidas probabilidades interiores comprimidas, se versionan para reanudar y verificar sin búsquedas nuevas. Entornos, cachés de renderizado y copias temporales permanecen en `.cache/`, ignorados. UTF-8/LF para texto, joblib/npz binarios. Los manifiestos no se incluyen a sí mismos. Los tiempos y fechas son metadatos variables; las particiones, configuraciones y resultados deben reproducirse.

Carga de un **modelo experimental evaluado**, desde raíz:

```python
from pathlib import Path
import sys, joblib
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / 'wrangler/05_EVALUACION'))
from scripts import base, optimizacion as opt
d = opt.current()
base.check_receipt(d / 'confirmacion')
modelo = joblib.load(d / 'confirmacion/principal_arbol.joblib')
X, y, trazabilidad = base.load('validation')
predicciones = modelo.predict(X)       # Incluye la regla congelada.
probabilidades = modelo.predict_proba(X)
print(modelo.classes_, modelo.threshold)
```

Este ejemplo no convierte al modelo en aprobado. Consultar `seleccion_final.json` antes de cualquier integración. Mantener el entorno documentado y cargar solo objetos propios/verificados. La clase serializada reside en `scripts.umbrales`; incluir esta carpeta de Fase 5 en sys.path o importar desde su directorio. Las probabilidades son estimaciones de etiquetas: se comprueba fiabilidad mediante Brier/log-loss y diagramas, pero no se afirma calibración clínica ni riesgo futuro validado.

## Auditoría histórica y límites

Las reparaciones conservan los manifiestos históricos. Los verificadores antiguos pasan en la copia aislada de e7d0cf0a, pero en raíz detectan el README posterior: ese fallo se informa, no se oculta ni se cambia una huella para aparentar identidad. La Fase 5 verifica expresamente entradas y artefactos y registra los cambios documentales. Ver `informes/auditoria_fase_4.md`.

El KPI sigue siendo **24,974 %**. La fórmula de burnout y el origen sintético no están confirmados. No hay causalidad, diagnóstico, detección anticipada ni representatividad institucional acreditados. No se autoriza uso clínico, sanción automatizada o intervención individual basada solo en estos modelos. **Confirmación externa independiente pendiente.**
