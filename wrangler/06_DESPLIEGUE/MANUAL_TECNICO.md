# Manual técnico

`app/main.py` concentra configuración HTTP, esquemas de solicitud, errores, archivos estáticos y exportación. `app/services.py` calcula agregados, interpreta métricas, valida el dominio y ejecuta inferencia. `app/repository.py` carga CSV y artefactos por rutas autorizadas y comprueba su huella.

La API se describe en `/openapi.json` y `/docs`. Con `EDU_SERVE_FRONTEND=0` puede funcionar como servicio independiente. La URL base se configura en `app/frontend/config.js`. Las variables `EDU_CORS_ORIGINS`, `EDU_MAX_CSV_BYTES` y `EDU_MAX_CSV_ROWS` controlan orígenes y tamaño del lote. Los scripts leen host y puerto del entorno. `.env.example` documenta valores para configurar el proceso.

La simulación manual requiere `"acknowledged": true` como booleano JSON estricto. El lote envía `text/csv` y `X-Academic-Acknowledged: true`. La cabecera CSV UTF-8 debe contener los 14 predictores. El código comprueba tipos, categorías y dimensiones antes de inferir. Los errores de estructura devuelven 422 con línea o explicación y los límites devuelven 413.

Ambos modelos provienen de la confirmación principal de la primera iteración. Conservan preprocesamiento, orden Low–Medium–High y la decisión serializada. El árbol usa argmax y la logística usa umbral 0,55. Los datos estáticos de interpretación provienen de los resultados históricos. La versión para Pages contiene agregados, recursos locales y navegación relativa.

`GET /api/v1/health/live` confirma que el proceso responde. `GET /api/v1/health/ready` verifica datos, modelos y componentes requeridos por la configuración y devuelve HTTP 503 si detecta degradación. `/health` se conserva como consulta compatible de diagnóstico. Docker usa readiness y las simulaciones indican qué modelo está disponible individualmente.

El CSV agregado utiliza columnas para contexto, sección, variable, categoría, estadístico, valor y unidad. Se neutralizan fórmulas en cadenas. Las fuentes metodológicas se descargan a través de un catálogo de rutas autorizado.

Los comandos de pruebas, verificación histórica y vigente están centralizados en el [entorno reproducible](../../docs/ENTORNO_PROYECTO.md).
