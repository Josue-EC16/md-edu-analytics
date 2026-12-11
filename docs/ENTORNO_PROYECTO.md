# Entorno reproducible de EduAnalytics

## Instalación vigente

Usa **Python 3.10.6**. Desde la raíz crea un entorno nuevo con ese intérprete o conserva uno compatible.

```powershell
python --version
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m pip check
& $py -m playwright install chromium
```

En Linux/macOS, usa `.venv/bin/python`. Chromium se instala para las pruebas de interfaz. La aplicación utiliza recursos locales durante el uso normal. El archivo `requirements.txt` fija dependencias directas y aplica `requirements-lock.txt` como restricción. El lock vigente contiene **90 pines**. El lock de Fase 3 contenía **66 pines** y se preserva con sus requisitos en la [instantánea](../wrangler/06_DESPLIEGUE/historico/fase3/requirements-lock.txt).

| Componente | Versión fijada |
|---|---|
| Python | 3.10.6 |
| NumPy / Pandas | 2.2.6 / 2.3.3 |
| scikit-learn / Joblib | 1.7.2 / 1.6.0 |
| FastAPI / Uvicorn / Pydantic | 0.162.5 / 0.54.0 / 2.14.4 |
| Plotly | 7.2.0 |
| Jupyter ipykernel / nbformat / nbclient | 7.3.0 / 5.11.1 / 0.11.0 |
| Pytest / HTTPX / Playwright | 9.2.0 / 0.29.0 / 1.65.3 |

## Operación y pruebas

```powershell
& $py -m uvicorn app.main:app --host 127.0.0.1 --port 8000
& $py -m pytest -q
& $py tools/verificar_integridad.py historico
& $py tools/probar_navegador_despliegue.py --output .cache/qa/navegador
& $py tools/verificar_despliegue.py --browser .cache/qa/navegador/navegador.json --output .cache/qa/verificacion.json
& $py deployment/build_static_demo.py --output .cache/pages/eduanalytics
```

La revisión histórica usa los objetos Git de `e7d0cf0a` y `fa714b73`, las instantáneas conservadas y los manifiestos originales. El verificador vigente comprueba los datos, particiones, artefactos, modelos, aplicación y las huellas de una prueba de navegador reciente. Usa un directorio nuevo cuando captures otra ejecución. El verificador original `tools/verificar_proyecto.py` está reservado para el árbol de `e7d0cf0a`. Ejecutarlo en una copia aislada de esa revisión permite conservar el contexto del README y el lock correspondientes.

## Cuadernos

Selecciona el intérprete del entorno y el kernel Python 3.10.6 en VS Code/Jupyter. El [cuaderno maestro](notebook_eduanalytics_md.ipynb) está en `docs/` y los seis pasos están en `wrangler/`. Las correcciones conservan las salidas de modelado y evaluación. Ejecutar las secciones de entrenamiento o preparación histórica puede ajustar modelos o volver a exportar artefactos. Para verificar la versión vigente usa los comandos anteriores y el [notebook de Fase 6](../wrangler/06_DESPLIEGUE/01_despliegue.ipynb).

## Uso offline y materiales complementarios

La web principal y la demo estática sirven sus activos localmente. El [reporte HTML didáctico](../tools/reportes_analisis_dataset_principal.html) pertenece a otro flujo y utiliza Chart.js, Tailwind y fuentes remotas. Su comprobación de lógica con `node tools/verificar_html.js` simula el DOM. La comprobación en Chromium de EduAnalytics usa los recursos reales de la aplicación.
