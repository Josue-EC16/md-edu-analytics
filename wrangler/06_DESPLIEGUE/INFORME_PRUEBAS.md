# Informe de pruebas

## Evidencia de la versión corregida

La [verificación de cierre](artefactos/cierre_20261202/verificacion.json) comprueba integridad, configuración, inferencia sin ajuste y resultados de pruebas. El [registro de Chromium](artefactos/cierre_20261202/navegador/navegador.json) identifica los 12 módulos, los cinco anchos, recorridos, capturas y huellas de los archivos pertinentes. Los informes nuevos conservan los resultados anteriores.

## Evidencia histórica de la primera entrega local

El [reporte de verificación](artefactos/verificacion.json) registra los resultados ejecutados, el estado de dependencias, las huellas históricas y la recarga de modelos. La [evidencia de navegador](artefactos/navegador.json) registra rutas, tamaños, flujos, errores de consola y solicitudes externas. Las capturas están enlazadas en el [manual](MANUAL_USUARIO.md).

Durante la integración se corrigieron la declaración de los cuerpos de dos endpoints y el desbordamiento de un contenedor de Plotly al reducir el ancho. La comprobación de probabilidades usa un hilo numérico para reproducir las salidas guardadas byte a byte. El chequeo offline bloquea solicitudes del navegador a orígenes distintos de los dos servidores locales de prueba. La receta de contenedor se entrega para una prueba posterior en su entorno de alojamiento.

Chromium recorrió los doce módulos y completó los flujos de exploración, filtros, simulación por ejemplo, formulario y CSV. Comprobó las descargas CSV y HTML, el menú móvil y el ancho del dashboard a 1920, 1366, 1024, 768 y 390 px. La demo estática se sirvió bajo `/eduanalytics/`. El registro contiene cero errores de consola y cero solicitudes externas.

El daemon de Docker no estaba accesible en el entorno de verificación. La prueba del contenedor queda pendiente. Pytest emite un aviso de deprecación de la integración TestClient con HTTPX en Starlette. Las pruebas de API registran el resultado efectivo.
