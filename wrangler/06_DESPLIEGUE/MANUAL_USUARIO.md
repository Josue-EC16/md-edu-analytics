# Manual de usuario

Desde el repositorio, inicia el servidor según el [README](README.md) y abre http://localhost:8000.

1. En Vista general, consulta el KPI High de 24,974 %. Los gráficos comparan etiquetas observadas en el conjunto completo.
2. En Exploración de datos, consulta el diccionario o elige dos variables y un gráfico compatible. Para valores extremos revisa Q1, Q3 y los límites IQR. El calor de Spearman muestra tamaño, filtros, rango −1 a +1 y asociaciones monotónicas. Puedes descargar sus celdas y contexto en CSV.
3. En Análisis segmentado, combina categorías e intervalos. El porcentaje usa el denominador del subconjunto. Seleccionar solo High produce 100 % y limita las recomendaciones de concentración. Restablecer recupera el conjunto completo.
4. En Árbol y Regresión logística, revisa condiciones, métricas, coeficientes e importancia. Expande los nodos para ver las divisiones.
5. En Simulador, selecciona un ejemplo, completa el formulario ficticio o descarga y carga la plantilla CSV. Confirma el uso académico. Si el lote muestra líneas inválidas, corrígelas y vuelve a enviar el archivo completo.
6. Consulta los resultados de cada modelo y la ruta del árbol. Las estimaciones corresponden a etiquetas del dataset.
7. En Perfiles K-means, distingue participación del perfil, proporción High interna y concentración de todos los High.
8. En Evaluación, selecciona un protocolo. Abre «Origen y tipo de evidencia» para distinguir F2 registrado del recalculado retrospectivamente. En Recomendaciones puedes comparar hábitos o perfiles con la línea base.
9. En Exportar reportes, elige CSV, JSON o HTML. Los CSV de indicadores y filtros incluyen una fila por estadístico o por medida de clase. Las columnas de contexto repiten fuente, fecha UTC, tamaños, KPI y filtros. En un subconjunto vacío las proporciones quedan en blanco. Los CSV de perfiles y evaluación contienen sus tablas específicas. JSON conserva los agregados estructurados y HTML permite imprimir o guardar PDF. Los gráficos ofrecen descarga PNG.
10. En Metodología, recorre las seis fases, los dos retornos y las fuentes de evidencia. Acerca del proyecto reúne equipo, fuente y alcance.

![Dashboard en escritorio](artefactos/cierre_20261202/navegador/inicio-1366.png)

![Dashboard móvil](artefactos/cierre_20261202/navegador/inicio-390.png)

![Simulador y ruta](artefactos/cierre_20261202/navegador/simulador.png)

![Retornos de evaluación a modelado](artefactos/cierre_20261202/navegador/metodologia-1366.png)
