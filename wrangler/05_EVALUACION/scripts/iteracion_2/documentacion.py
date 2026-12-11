"""Documentación consolidada a partir de resultados, preservando la primera iteración."""
import pandas as pd
from .core import *
from .analisis import md_table


START='<!-- EDUANALYTICS_ITERACION_2_INICIO -->'
END='<!-- EDUANALYTICS_ITERACION_2_FIN -->'


def replace_block(path,block,prepend=False):
    text=path.read_text(encoding='utf-8')
    if START in text:
        before,rest=text.split(START,1);_,after=rest.split(END,1)
        text=before+START+'\n'+block.strip()+'\n'+END+after
    elif prepend:text=START+'\n'+block.strip()+'\n'+END+'\n\n'+text
    else:text=text.rstrip()+'\n\n'+START+'\n'+block.strip()+'\n'+END+'\n'
    path.write_text(text.rstrip()+'\n',encoding='utf-8',newline='\n')


def update(d=None):
    d=d or current();selected=read_json(d/'seleccion_final.json');times=read_json(d/'tiempos.json')
    metrics=pd.read_csv(d/'comparaciones/metricas_globales.csv',sep=';')
    confirm=metrics[(metrics.scenario=='principal')&(metrics.protocol=='confirmacion_interna')]
    table=md_table(confirm,['family','macro_f1','precision_high','recall_high','f2_high','accuracy','fn_high','fp_high'])
    verdict='; '.join(f'**{f}: {r["verdict"]}**' for f,r in selected['models'].items())
    status='La ejecución y el cierre se verifican en `verificacion.json`, `copia_limpia.json` y `cierre.json`; consultar sus estados reales.'
    if (d/'cierre.json').exists():status='Segunda iteración completa, ejecutada y verificada; ver evidencias y alcance de las pruebas en sus artefactos.'
    rootblock=f'''## Fase 5 · Segunda iteración de optimización

Experimento **`{d.name}`**, posterior a `4eed4b60785c35d4`, cuyo dictamen de pérdida cero se conserva intacto. {status}

La nueva tolerancia de Macro F1 **0,005** es una decisión exploratoria posterior a los resultados anteriores; también se exige Precision High ≥0,60 y mejora estricta de Recall High, en OOF exterior y confirmación. F2 High complementa la selección. No se modificaron datos, particiones ni el KPI **24,974 %**.

Confirmación interna sobre las mismas 7.500 muestras históricas (no prueba ni cohorte externa):

{table}

{verdict}. K-means conserva aprobación descriptiva con restricciones; no se volvió a ajustar. La logística no sustituye automáticamente al árbol y no hay combinación de modelos.

Se completaron {times['inner_configurations']} configuraciones por escenario/pliegue/familia agregados, {times['new_classifier_fits']} ajustes nuevos y {times['reused_classifier_fits']} reutilizaciones de ajustes verificadas. No son configuraciones todas distintas globalmente: el límite es 120 por familia/proceso interior. Random Forest: cero ajustes nuevos.

- [Notebook de segunda optimización](wrangler/05_EVALUACION/06_segunda_optimizacion.ipynb).
- [Informe consolidado de Fase 5](wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md).
- [Comandos, reproducción y carga](wrangler/05_EVALUACION/README.md).
- [Dictamen y artefactos actuales](wrangler/05_EVALUACION/artefactos/{d.name}/seleccion_final.json).

Fase 6 queda especificada, sin dashboard. Los artefactos aprobados solo podrán utilizarse como prototipos académicos retrospectivos con restricciones. **Confirmación externa independiente pendiente.** Sin aprobación clínica o institucional, causalidad, detección anticipada ni evidencia de reducción real de burnout.
'''
    rootpath=ROOT/'README.md';text=rootpath.read_text(encoding='utf-8')
    text=text.replace('## Fase 5 · Evaluación y selección individual','## Fase 5 · Primera iteración: dictamen histórico')
    text=text.replace('predictivo de los clasificadores actuales no está autorizado bajo los criterios acordados.',
                      'predictivo de los clasificadores de esa primera iteración no está autorizado bajo sus criterios.')
    rootpath.write_text(text,encoding='utf-8',newline='\n');replace_block(rootpath,rootblock)
    phaseblock=f'''# Segunda iteración de Fase 5 · experimento `{d.name}`

{status} Los cinco notebooks originales y su dictamen siguen siendo históricos; el nuevo entregable es [06_segunda_optimizacion.ipynb](06_segunda_optimizacion.ipynb). Las secciones antiguas de este README describen la primera iteración y sus comandos, que **no** ejecutan la segunda.

Python **3.10.6**, scikit-learn **1.7.2**, mismos requisitos/lock; sin nuevas dependencias. Protocolo: 5 exteriores ×3 interiores, 80+40 configuraciones por familia/proceso, dos escenarios, 61 umbrales y argmax. Selección interior por Recall, F2, Macro F1, Precision y simplicidad. Aprobación exige las tres restricciones nuevas en OOF y confirmación, y factibilidad interior final. Guía de dos horas sin corte obligatorio, según decisión del responsable.

## Ejecución desde raíz

```powershell
.venv/Scripts/python.exe -m pip check
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py preparar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py optimizar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py congelar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py confirmar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py exportar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py analizar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py informar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py verificar
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py notebook --desde raiz
.venv/Scripts/python.exe -B -X utf8 tools/ejecutar_segunda_optimizacion.py notebook --desde carpeta
.venv/Scripts/python.exe -B -X utf8 tools/verificar_segunda_optimizacion_limpia.py
```

`todo` ejecuta las etapas después de preparar y reutiliza checkpoints verificados. Los notebooks solo presentan resultados; no repiten búsquedas. La prueba de copia limpia usa el intérprete verificado existente, sin copiar `.venv` ni cachés; no se afirma una instalación nueva. Desde la carpeta de fase, usar `../../.venv/Scripts/python.exe ../../tools/ejecutar_segunda_optimizacion.py ...`. Para regenerar el manifiesto después de una reproducción, ejecutar desde esa carpeta:

```powershell
../../.venv/Scripts/python.exe -B -X utf8 -c "from scripts.iteracion_2.verificacion import manifest; manifest()"
```

No volver a generar el notebook después de ejecutarlo: `tools/crear_notebook_segunda_optimizacion.py` construye su fuente y deja salidas vacías.

## Carga e inferencia explícita

```python
from pathlib import Path
import sys
raiz = next(p for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "wrangler/05_EVALUACION/scripts/iteracion_2").is_dir())
sys.path.insert(0, str(raiz / "wrangler/05_EVALUACION"))
from scripts.iteracion_2.core import current, dataset
from scripts.iteracion_2.inferencia import cargar_modelo, predecir
d = current()
X, y, trazabilidad = dataset("validation")  # reproducción; no nueva selección
# Elegir una familia explícita. Si no está aprobada, se rechaza por defecto.
from scripts.iteracion_2.core import read_json
seleccion = read_json(d / "seleccion_final.json")
if seleccion["models"]["logistica"]["internal_criteria_met"]:
    modelo, metadatos, carpeta = cargar_modelo("logistica", d)
    salidas = predecir("logistica", X.iloc[:5], d)
else:
    # Solo reproducción experimental explícita: no habilita despliegue.
    modelo, metadatos, carpeta = cargar_modelo("logistica", d,
                                           permitir_experimental=True)
    salidas = predecir("logistica", X.iloc[:5], d,
                      permitir_experimental=True)
```

`permitir_experimental=True` permite exclusivamente reproducción/inspección de un modelo no aprobado. No lo convierte en desplegable. No existe sustitución automática entre familias. `predict` aplica el umbral congelado; `predict_proba` devuelve Low–Medium–High. Se validan columnas/orden, nulos, numéricas finitas, enteros, booleanos y dominios; categorías desconocidas y extrapolación se señalan sin recortar valores. Las probabilidades son estimaciones de etiqueta sin garantía de calibración clínica.

## Resultados y versionado

{table}

{verdict}. Consultar [informe completo](INFORME_FINAL_FASE_5.md), [selección](artefactos/{d.name}/seleccion_final.json), [verificación](artefactos/{d.name}/verificacion.json) y [especificación de Fase 6](artefactos/{d.name}/especificacion_fase6.json).

`artefactos/experimento_iteracion_2.json` selecciona esta iteración; `experimento_actual.json` sigue apuntando a la primera para no romper sus herramientas. `historico/{LEGACY_ID}/indice.json` permite comprobar documentos/código anteriores tras cambios legítimos. Los bytes del antiguo directorio experimental y sus manifiestos se conservan.

El ejecutor histórico de notebooks está fijado a cinco cuadernos; con el sexto añadido no debe usarse para ejecutar todos desde la carpeta actual. Los cinco originales conservan sus salidas y huellas. Su reproducción histórica requiere una copia aislada de su contenido preservado. El nuevo verificador comprueba esa evidencia y ejecuta específicamente el notebook de segunda iteración.

Se versionan scripts, notebook ejecutado, configuraciones, predicciones, modelos, figuras, informes y checkpoints/recibos de este experimento. Los checkpoints son evidencia reutilizable para evitar búsquedas repetidas. `.venv`, `.cache`, cachés Python y configuración privada siguen ignorados. NPZ y joblib son binarios según `.gitattributes`; textos UTF-8/LF. No se requiere un nuevo paquete. Los hashes son de los archivos definitivos y el manifiesto no se incluye a sí mismo.

K-means se carga desde su artefacto anterior tras verificar su recibo; no se duplican sus datos ni se incorpora como predictor. No se usa prueba histórica para seleccionar/aprobar candidatos. Todo el dataset, validación y exteriores previos son conocidos: resultados internos y exploratorios. **Confirmación externa independiente pendiente.** Fase 6 no está implementada.

---
## Documentación conservada de la primera iteración
'''
    replace_block(FASE/'README.md',phaseblock,prepend=True)
    general=ROOT/'docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md'
    replace_block(general,f'''## Actualización de Fase 5 · segunda iteración

La sección previa de Fase 5 describe la primera iteración `{LEGACY_ID}` y su criterio de pérdida cero. Su dictamen se conserva. La segunda iteración `{d.name}` introduce exploratoriamente tolerancia 0,005 de Macro F1, Precision High mínima 0,60 y mejora estricta de Recall High, con F2 como complemento.

{verdict}. K-means mantiene uso descriptivo restringido. No cambia la población, objetivo, datos, particiones ni KPI 24,974 %. Ver [informe consolidado](../wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md) y [notebook](../wrangler/05_EVALUACION/06_segunda_optimizacion.ipynb). Fase 6 queda especificada, sin dashboard. Confirmación externa independiente pendiente.
''')
    return selected
