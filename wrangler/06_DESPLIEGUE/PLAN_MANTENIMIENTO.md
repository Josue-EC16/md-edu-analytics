# Plan de monitoreo y mantenimiento

| Control | Responsable sugerido | Frecuencia | Procedimiento |
|---|---|---|---|
| Disponibilidad y latencia | Operación | Antes de cada demostración | Consultar `/api/v1/health/live` y `/api/v1/health/ready`. Si readiness devuelve 503, revisar el componente afectado y conservar el acceso a los módulos independientes. Medir dashboard y un lote pequeño. |
| Datos y modelos | Ciencia de datos | En cada cambio de insumos | Ejecutar el verificador. Si cambia una huella, recuperar el archivo original del experimento verificado. |
| Dependencias | Desarrollo | En cada entrega | Reconstruir el entorno con el lock y ejecutar pip check, Pytest y Chromium. |
| Errores y privacidad | Operación | Semanal durante uso activo | Revisar códigos y clases de error. Mantener los contenidos de formularios y cargas fuera de logs. |
| Reglas de recomendación | Equipo académico | Antes de cada ciclo | Verificar condición, fuente y ejemplo agregado. Revisar que no recomienden decisiones individuales. |
| Nuevos datos | Investigación | Al recibir una nueva cohorte | Acreditar procedencia, etiquetas, compatibilidad de esquema y separación respecto de las muestras previas. |

Versionar cambios evaluados y conservar los artefactos de referencia. Una actualización de modelo requiere una evaluación independiente, aprobación explícita, nuevo registro con huella y pruebas de equivalencia en la API. Recuperar una versión anterior restaurando el catálogo, dependencias y artefactos compatibles en conjunto. El proceso de despliegue carga los modelos congelados.

Cada corrección de código, de archivos de entrada o del entorno requiere una nueva prueba de navegador con huellas asociadas. Mantener separadas las evidencias de entrega y las de cada revisión posterior.
