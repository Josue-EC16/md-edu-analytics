# Correcciones y alineación de EduAnalytics

**Fecha:** 2026-12-02. **Revisión local de base:** `fa714b73` con cambios previos. **Dictamen:** Conforme para cierre académico local.

## 1. Resumen ejecutivo

Se resolvieron y verificaron 18 hallazgos accionables y se documentaron cuatro observaciones informativas. No se modificaron los datos, las etiquetas, los criterios de aceptación, los modelos ni los resultados de los experimentos. El alcance permanece académico, retrospectivo y local.

## 2. Estado inicial y alcance autorizado

La auditoría anterior registró 10.928 archivos, 22 hallazgos, cuatro enlaces vigentes sin destino y 31 pruebas aprobadas. El estado local incluía desarrollos de Evaluación y Despliegue todavía sin incorporar al historial. Se autorizó corregir documentación, presentación, aplicación y verificadores preservando el trabajo previo. La línea base de la ronda actual incluyó la auditoría original y los tres recursos de Swagger.

## 3. Correcciones por hallazgo

| ID | Severidad | Corrección realizada | Archivos afectados | Prueba | Resultado | Estado |
|---|---|---|---|---|---|---|
| A01 | Alta | Actualización del estado de las seis fases y sus límites | Documento general | Lectura cruzada con informe final y ejecución de Fases 1 y 2 | Vigencia y 18 medias verificadas | Resuelto y verificado |
| A02 | Alta | Versiones de presentación con interpretación retrospectiva y prueba interna | Tres cuadernos de ENTREGABLES y README | Comparación de celdas de código, contadores y salidas con los tres originales | Originales intactos y código/salidas idénticos en las nuevas versiones | Resuelto y verificado |
| A03 | Alta | Separación de verificación histórica y vigente | verificar_integridad.py, verificar_despliegue.py, entorno y README | Revisiones Git, inventarios SHA-256 y prueba de alteración en copia aislada | 114 + 1.698 + 9.031 entradas de experimentos comprobadas | Resuelto y verificado |
| A04 | Media | Separación de Fase 4, dos iteraciones y despliegue | Notebook maestro | Comparación de cada celda de código y salidas con la instantánea | Se añadieron aclaraciones y se conservaron código y resultados | Resuelto y verificado |
| A05 | Baja | Referencia de K-means a la revisión que contiene el ejemplo | Notebook complementario de K-means | git ls-tree del blob en 6b6b73aa y contraste de huella en fa714b73 | Referencia existente y origen experimental acreditado | Resuelto y verificado |
| A06 | Baja | Reparación de rutas a procedencia | Notebook maestro y dos HTML de tools | Barrido de enlaces y prueba de lógica de los HTML con Node | Cero destinos locales vigentes rotos | Resuelto y verificado |
| A07 | Media | Parseo controlado de cabeceras y filas CSV | app/main.py y regresiones | Siete entradas inválidas más lote válido y error de interfaz | HTTP 422 con explicación y operación válida preservada | Resuelto y verificado |
| A08 | Media | Confirmación booleana estricta y afirmativa | app/main.py y regresiones | Siete entradas inválidas, casos afirmativos existentes | Se rechazan coerciones y se mantienen ejemplos y formulario | Resuelto y verificado |
| A09 | Media | Historial completo y F2 retrospectivo acreditado | app/services.py, app.js y demo | 32 filas, cuatro protocolos y vista estática | Origen, tamaño, tipo, métricas y procedencia de F2 en la interfaz | Resuelto y verificado |
| A10 | Media | Seis fases con evidencia y dos retornos visuales | app/methodology.py, app.js, style.css y demo | Navegación, fuentes locales HTTP, capturas y contraste de móvil | Preguntas, métodos, resultados, decisiones y traspasos visibles | Resuelto y verificado |
| A11 | Media | Trazabilidad por huellas e identidad de la versión | Herramientas, JSON nuevo y siete capturas | Se acepta evidencia actual y se rechaza la desactualizada | Fecha, Git, estado local, código, entradas, configuración y dependencias | Resuelto y verificado |
| A12 | Informativa | Separación de web offline y HTML didáctico con CDN | Entorno, README y reporte HTML | Chromium bloqueando conexiones externas y prueba Node | La aplicación y la demo cargaron localmente | Observación informativa documentada |
| A13 | Informativa | Readiness en receta y alcance pendiente de contenedor | Dockerfile, documentación de alojamiento | docker version | Cliente disponible, daemon inaccesible | Observación informativa documentada |
| A14 | Baja | Título, Grupo 5 y grafías alineados | README, documento general, informe final y Acerca | Contraste de equipo y respuesta de /project | Identidad consistente con la información acreditada | Resuelto y verificado |
| A15 | Baja | Informe consolidado canónico y copia I2 declarada histórica | Índice documental e informe final | Comparación de huellas de ambos archivos | Se conservan el duplicado protegido y las instantáneas legítimas | Resuelto y verificado |
| A16 | Informativa | Documentación de contexto y límites de instantáneas | Informe final, archivado de Fase 6 | Consulta de Git, escaneo y manifiestos | Los destinos de archivos parciales se registran separados de documentos vigentes | Observación informativa documentada |
| A17 | Informativa | Separación de criterios acreditados, aspiraciones y aceptación de I1/I2 | Documento general, README, informe final y notebooks | Lectura del criterio de negocio, actas disponibles y resultados archivados | El desempeño frente a Dummy se comunica como comparación descriptiva | Observación informativa documentada |
| A18 | Media | Identificación de Spearman y su contexto en visualización y exportación | app/services.py, app.js y manual | Pruebas de método, escala, filtros, subconjunto vacío y descarga | Método, unidad, registros, filtros y límites visibles | Resuelto y verificado |
| A19 | Media | Liveness 200 y readiness 503 en modo degradado | API, Dockerfile y mantenimiento | Fallo controlado de árbol, analítica y logística disponibles | Los componentes afectados se identifican sin tocar modelos reales | Resuelto y verificado |
| A20 | Media | Entorno actual separado del lock histórico | ENTORNO_PROYECTO.md y README | 90 pines activos, 66 históricos, instalación y pip check | Versiones y comandos de la entrega comprobados | Resuelto y verificado |
| A21 | Media | Regla condicionada cuando se restringen etiquetas | Servicios, interfaz y manual | Nueve combinaciones, grupo pequeño no vacío y perfil K-means | El filtro High conserva 100 % y desactiva la recomendación tautológica | Resuelto y verificado |
| A22 | Media | CSV agregado con distribución, estadísticas y contexto | Exportación, interfaz, manual y regresiones | Completo, combinados, vacío, tipos, metadatos y fórmulas | CSV reutilizable con esquema único por tipo y protección conservada | Resuelto y verificado |

## 4. Cambios de aplicación

- Parseo CSV exhaustivo mediante respuestas 422, confirmación booleana estricta, disponibilidad por componentes y reglas de recomendación condicionadas a la selección efectiva de la etiqueta.
- Historial con 32 filas, F2 registrado o recalculado y protocolos separados. Metodología con seis grupos de evidencia, dos retornos visibles, fuentes locales y un gráfico de compromisos.
- Exportación agregada con tamaños, clases, unidades, medidas y contexto. Spearman identifica método y filtros en la vista y su CSV. La tabla histórica móvil mantiene columnas legibles mediante desplazamiento interno.

## 5. Cambios documentales

Se actualizaron 11 documentos Markdown y 3 notebooks existentes. Se crearon tres notebooks de presentación científica y una copia archivada del notebook inicial de Fase 6. Se conservaron los tres originales de los entregables y la copia de informe de I2 con huella de manifiesto. El informe general mantiene el objetivo acreditado.

### Archivos existentes modificados

- `README.md`
- `app/frontend/app.js`
- `app/frontend/style.css`
- `app/main.py`
- `app/repository.py`
- `app/services.py`
- `deployment/Dockerfile`
- `deployment/Dockerfile.dockerignore`
- `deployment/README.md`
- `deployment/build_static_demo.py`
- `docs/ENTORNO_PROYECTO.md`
- `docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md`
- `docs/notebook_eduanalytics_md.ipynb`
- `edu_analitycs_clusterizacion_kmeans.ipynb`
- `tools/presentacion_eduanalytics_h2.html`
- `tools/probar_navegador_despliegue.py`
- `tools/reportes_analisis_dataset_principal.html`
- `tools/verificar_despliegue.py`
- `tools/verificar_html.js`
- `wrangler/06_DESPLIEGUE/01_despliegue.ipynb`
- `wrangler/06_DESPLIEGUE/CONCLUSIONES.md`
- `wrangler/06_DESPLIEGUE/INFORME_FASE_6.md`
- `wrangler/06_DESPLIEGUE/INFORME_FINAL_PROYECTO.md`
- `wrangler/06_DESPLIEGUE/INFORME_PRUEBAS.md`
- `wrangler/06_DESPLIEGUE/MANUAL_TECNICO.md`
- `wrangler/06_DESPLIEGUE/MANUAL_USUARIO.md`
- `wrangler/06_DESPLIEGUE/PLAN_MANTENIMIENTO.md`

### Archivos nuevos fuera del paquete de evidencia

- `ACTA_CIERRE_PROYECTO_EDUANALYTICS.md`
- `ENTREGABLES/edu_analitycs_Regresion_Logistica_presentacion.ipynb`
- `ENTREGABLES/edu_analitycs_arbol_decision_clasificacion_presentacion.ipynb`
- `ENTREGABLES/h3_03_evaluacion1_grupal_proyecto_crisp_presentacion.ipynb`
- `INFORME_CORRECCIONES_Y_ALINEACION_EDUANALYTICS.md`
- `INFORME_VERIFICACION_FINAL_EDUANALYTICS.md`
- `app/methodology.py`
- `tests/test_cierre.py`
- `tools/evidencia_despliegue.py`
- `tools/verificar_integridad.py`
- `wrangler/06_DESPLIEGUE/historico/ac56acd954f89171/docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md`
- `wrangler/06_DESPLIEGUE/historico/primera_entrega_local/01_despliegue.ipynb`

El paquete nuevo contiene el informe del verificador, la auditoría estructurada y el registro de navegador con siete capturas.

## 6. Comparación antes y después

| Control | Inicial | Cierre |
|---|---:|---:|
| Hallazgos críticos, altos, medios o bajos abiertos | 0 / 3 / 11 / 4 | 0 / 0 / 0 / 0 |
| Hallazgos accionables verificados | 0 / 18 | 18 / 18 |
| Observaciones informativas documentadas | 0 / 4 | 4 / 4 |
| Enlaces vigentes sin destino | 4 | 0 |
| Pruebas automatizadas aprobadas | 31 / 31 | 63 / 63 |
| Módulos verificados | 12 / 12 | 12 / 12 en cada ancho |
| KPI observado | 24,974 % | 24,974 % |
| Modificaciones a artefactos protegidos | 0 | 0 |
| Entrenamientos nuevos | 0 | 0 |

## 7. Evidencia y límites

La auditoría base y los resultados históricos permanecen intactos. Se revisó la presentación móvil dos veces y se ajustó la tabla de métricas. Se corrigió una ruta obsoleta que apareció al ejecutar el control de los HTML complementarios. Docker sigue pendiente por falta de daemon y la política de PowerShell impidió ejecutar `start.ps1` por archivo. El arranque directo mediante Uvicorn quedó comprobado. La validación externa y el alojamiento público permanecen fuera de este cierre local.

[Verificador vigente](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/verificacion.json) · [Evidencia de Chromium](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/navegador/navegador.json) · [Auditoría final estructurada](wrangler/06_DESPLIEGUE/artefactos/cierre_20261202/auditoria_final.json)
