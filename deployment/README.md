# Preparación de alojamiento

Desde la raíz, construir una imagen local mediante `docker build -f deployment/Dockerfile -t eduanalytics-local .`. Iniciar con `docker run --rm -p 127.0.0.1:8000:8000 eduanalytics-local`. La receta utiliza un usuario de ejecución sin privilegios. La prueba principal utiliza Uvicorn local.

Generar una demo estática con `python deployment/build_static_demo.py --output .cache/pages/eduanalytics` y servirla mediante `python -m http.server 8001 --bind 127.0.0.1 --directory .cache/pages`. Abrir `http://localhost:8001/eduanalytics/`. Utiliza un destino vacío en cada construcción. En un alojamiento estático, publicar el contenido generado en el subdirectorio elegido. Revisar la configuración CORS y la URL base si se conecta posteriormente una API.

La demo contiene agregados y activos gráficos. Las operaciones que requieren backend presentan su estado en la interfaz. Revisar [procedencia y licencia declarada](../docs/PROCEDENCIA_DATASET.md) antes de redistribuir.

El contenedor usa `/api/v1/health/ready` para comprobar los componentes requeridos. `/api/v1/health/live` queda disponible para supervisar el proceso. El estado degradado conserva la analítica independiente y deshabilita el modelo afectado en el simulador. Las reglas de `Dockerfile.dockerignore` limitan la distribución operativa y el repositorio conserva los experimentos completos.

Para un alojamiento futuro revisa compatibilidad con Python 3.10.6, espacio de imagen y datos, memoria, capacidad de ejecución continua y tiempos de arranque. Mantén `EDU_CORS_ORIGINS` limitado a orígenes autorizados, fija límites de carga y revisa el uso de HTTPS, control de abuso y políticas de redistribución. El proyecto se verificó para uso académico local. Las mediciones del equipo y el límite de la validación Docker figuran en la [verificación final](../INFORME_VERIFICACION_FINAL_EDUANALYTICS.md).
