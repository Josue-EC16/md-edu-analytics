# Plan de despliegue

1. Instalar Python 3.10.6 y crear `.venv` con ese intérprete. Confirmar la versión antes de instalar los requisitos fijados de la raíz.
2. Ejecutar `python -m pip check` con el intérprete de la aplicación. Comprobar los archivos en las rutas del catálogo y el logo original.
3. Iniciar Uvicorn en 127.0.0.1:8000 con el script correspondiente. Consultar `/api/v1/health` y abrir el dashboard.
4. Ejecutar Pytest, las pruebas de Chromium y el verificador final. Revisar el informe antes de una demostración.
5. Para futuras pruebas de distribución, generar la demo estática o construir el contenedor según [deployment/README.md](../../deployment/README.md). La demo estática publica agregados y requiere un backend para filtros, simulación y exportaciones de servidor.

Se recomienda un único proceso ASGI local para compartir la copia en memoria de 50.000 filas. Antes de alojar el servicio, medir memoria y concurrencia en el equipo de destino. Usar HTTPS, orígenes CORS explícitos y límites de carga del proxy, y revisar las condiciones de redistribución. El repositorio documenta la licencia CC0 declarada por el publicador y la incertidumbre sobre el origen de los registros.
