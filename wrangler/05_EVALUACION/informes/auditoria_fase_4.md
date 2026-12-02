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
