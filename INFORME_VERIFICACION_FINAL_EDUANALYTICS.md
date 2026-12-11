# Verificación final de EduAnalytics

**Fecha:** 2026-12-02. **Git:** `fa714b73bea68f6994627c90b4bec9f49d311727`. **Estado de origen:** árbol local con modificaciones previas y correcciones sin commit. **Identidad de ejecución:** `5988eeaa914a1d321e0823af2b385dfaad055562479cc2a7fd6c40ee8343a59c`.

## Inventario y auditoría documental

Se verificaron 10.954 archivos del árbol final, 55 Markdown y 39 notebooks, incluidos los materiales históricos. La comparación con el inventario inicial de 10.932 archivos confirmó 10.905 intactos y ningún cambio fuera del conjunto autorizado. Se encontraron **cero enlaces vigentes sin destino**. Los 33 enlaces de instantáneas parciales corresponden a sus contextos originales e incluyen las referencias adicionales de los cortes que se archivaron en esta ronda.

Los notebooks pasaron validación de estructura, sintaxis, contadores y salidas guardadas. Fases 1 y 2 volvieron a ejecutar 4 y 20 celdas en memoria. Fase 6 guarda cinco celdas ejecutadas. El maestro y tres cuadernos de presentación conservan los resultados previos. Fases 3–5 se inspeccionaron con sus archivos congelados y sin ejecutar celdas que ajustarían, reexportarían o repetirían experimentos.

## Datos y artefactos

- CSV original y copia autorizada coinciden con SHA-256 `585c433cf9b447df6812c76dbb6732d2bb663689a7b595a9a4b5d777fea991d5`. Se corroboraron 50.000 filas, 16 variables, cero nulos y duplicados, 50.000 identificadores únicos, distribución Low 16.369 / Medium 21.144 / High 12.487 y KPI **24,974 %**.
- Se recalcularon las 18 medias documentadas. Las horas High promedian **15,214823416353** y redondean a **15,21**. Las particiones 35.000 / 7.500 / 7.500 mantienen su pertenencia y reconstruyen el CSV. Continúan 14 predictores principales y 12 de sensibilidad.
- Se contrastaron 9 referencias de Fase 3 con `e7d0cf0a`, los ocho artefactos de preparación y **10.843 entradas de manifiestos experimentales**. El registro estructurado indica si se usó el archivo original o su instantánea documental. Ningún ajuste o entrenamiento fue necesario.

## Inferencia y métricas comprobadas

Orden Low, Medium, High. Filas observadas y columnas estimadas. Igualdad exacta de las estimaciones guardadas con un hilo numérico. La comprobación de API para el ejemplo usa tolerancia absoluta de 10⁻¹⁵.

| Artefacto | Registros | Matriz | Regla |
|---|---:|---|---|
| Árbol de Fase 5 I1 | 7.500 | `[[1448, 911, 96], [1162, 1506, 504], [253, 631, 989]]` | argmax |
| Logística de Fase 5 I1 | 7.500 | `[[1185, 1170, 100], [857, 1789, 526], [155, 719, 999]]` | High ≥ 0,55, de otro modo argmax entre Low y Medium |
| K-means | 50.000 | Asignaciones idénticas | Descriptivo |

El F2 High de los dos clasificadores es 0,544544 y 0,547878. Las dos optimizaciones originales preservan el dictamen experimental y K-means su aprobación descriptiva restringida.

## Pruebas y demostración

- Pytest: **63 aprobadas, 0 fallidas, 0 omitidas y 1 aviso** de deprecación de la integración TestClient–HTTPX. Tiempo comunicado por Pytest: 12.40 s. Pip check sin errores.
- Chromium **158.0.8127.89** verificó los doce módulos en **1920, 1366, 1024, 768 y 390 px**. Se probaron recorridos de filtrado, vacío, recomendación condicionada, perfil, ejemplo, formulario, lote, descarga, Spearman, historial, metodología y teclado móvil. Siete capturas. Cero solicitudes externas, cero errores de consola inesperados y un 422 esperado por CSV inválido. Accesibilidad probada en foco, navegación básica por teclado, legibilidad y distribución. Una certificación WCAG completa queda fuera del alcance.
- La demo se reconstruyó bajo `/eduanalytics/` con siete páginas comprobadas, incluidas comparación, metodología, recomendaciones y simulador desactivado. Snapshot SHA-256 `669ac49055b25db082f4c2d4c97c53fa4cf338f6f25ac9dd0cfce2c6db43ace5`. Distribución estática medida: **6.63 MiB**. Los activos de Plotly, Swagger y el logotipo de la versión local respondieron sin conexión a servicios externos durante los recorridos.
- Se comprobó la lógica de los HTML didácticos con Node 22.12.0 mediante DOM y Chart simulados. El reporte didáctico conserva sus dependencias visuales de Internet.

## Instalación, Docker y sistema operativo

Instalación aislada aprobada con Python 3.10.6, requisitos fijados y PyPI. Pip check, readiness, recursos locales, predicciones del caso de referencia y 63 pruebas aprobadas.

Windows es la plataforma probada. El arranque recomendado usa `python -m uvicorn`. La política efectiva de PowerShell bloqueó `scripts/start.ps1` ejecutado por archivo. Los scripts de Linux/macOS quedan disponibles sin verificación en esas plataformas. Docker 29.7.2 no consiguió conectarse a `docker_engine`. Build, ejecución y comprobaciones de contenedor permanecen pendientes.

## Preparación para alojamiento posterior

- Tamaño lógico final del árbol examinado: **1.63 GiB**. Incluye los experimentos. Los artefactos de Fase 5 ocupan **1609.91 MiB**. El CSV original ocupa **5,60 MiB**. Árbol y logística ocupan 5.339 y 3.362 bytes. El bundle K-means ocupa 22.871 bytes.
- Archivos individuales destacados: `evaluacion_umbrales.csv` de I2 (87.326.357 bytes), `resultados_oof.csv` de I2 (22.382.034), `registros_errores.csv` de I1 (18.940.905) y `frontera_pareto.csv` de I2 (14.803.095). Conservar archivos de investigación por separado del contexto operativo de Docker.
- Arranque a readiness de Uvicorn: **4.05 s**. Memoria RSS observada de un proceso caliente: **155.2 MiB**. Son medidas locales informativas. La memoria requerida en alojamiento depende de trabajadores, concurrencia y entorno.

| Operación | Mediana de cinco solicitudes locales con caché iniciada |
|---|---:|
| dashboard | 2.42 ms |
| readiness | 15.39 ms |
| history | 15.79 ms |
| profiles | 11.29 ms |
| filtered | 7.53 ms |
| simulation | 45.11 ms |

Puerto, CORS y límites de CSV se configuran con variables `EDU_*`. Para publicar faltan pruebas Docker y del entorno de alojamiento, HTTPS, comprobación de capacidad y políticas de abuso, revisión de redistribución y autorización de publicación. Sigue pendiente la confirmación externa si se amplía el uso analítico.

## Incidencias y dictamen

Durante la ronda se corrigieron una ruta de verificación de HTML, el control de teclado y la compresión de la tabla histórica en móvil. Se mantuvieron dos niveles de salud y se validó que una alteración real de huella produzca error. Los 18 hallazgos accionables se cerraron y las cuatro observaciones se documentaron. Docker y la falta de validación institucional no impiden el cierre académico local.

**Conforme para cierre académico local.**

[Verificador vigente](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/verificacion.json) · [Evidencia de Chromium](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/navegador/navegador.json) · [Auditoría final estructurada](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/auditoria_final.json)
