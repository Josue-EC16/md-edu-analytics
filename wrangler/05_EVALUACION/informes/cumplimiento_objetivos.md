# Cumplimiento

1. **Diferenciación de clases:** las métricas por clase muestran discriminación parcial y errores relevantes. No se demuestra una clasificación suficientemente fiable para decisiones institucionales.

2–3. **Identificación de High y falsos negativos:** las diferencias pareadas siguientes cuantifican mejoras y pérdidas sobre las mismas muestras, sin mezclar prueba histórica con OOF o confirmación.

| protocol | family | n | delta_macro_f1 | delta_recall_high | delta_precision_high | fn_reduced | wins_over_reference | losses_to_reference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exterior_OOF | arbol | 35000 | -0.017000 | 0.013156 | -0.033914 | 115 | 2796 | 3582 |
| exterior_OOF | logistica | 35000 | -0.000075 | 0.076307 | -0.066752 | 667 | 752 | 901 |
| confirmacion_interna | arbol | 7500 | -0.001460 | 0.051255 | -0.041536 | 96 | 605 | 665 |
| confirmacion_interna | logistica | 7500 | -0.000519 | 0.056594 | -0.049171 | 106 | 121 | 151 |

4–5. **Precision y Macro F1:** ambos requisitos se verifican sin redondear en exteriores y confirmación. Una pérdida pequeña sigue siendo incumplimiento bajo el criterio acordado de pérdida cero.

6–7. **Variables y reglas:** ver importancias por permutación e impureza y coeficientes exportados. El árbol evaluado tiene profundidad 5, 63 nodos y 32 hojas. Las reglas CART completas y las tres rutas de ejemplo están exportadas; cuando existe umbral High la decisión final incluye esa regla adicional.

8. **Complementariedad:** aciertos y High exclusivos de cada modelo se cuantifican en coincidencias_resumen.csv. Se conservan ambas salidas; no hay votación, stacking ni sustitución automática.

9. **K-Means:** perfil de mayor uso de IA: 9765 registros (19.53 %); 5849 High (46.84 % de todos los High). Describe asociaciones retrospectivas.

10. **Metas técnicas:** F1 macro ≥0,78, Recall High ≥0,85 y silhouette >0,60 son metas declaradas ahora. Los criterios históricos verificables no contenían esos números. Su cumplimiento se registra separado; no se modificó la Fase 1.

11–12. **Criterios internos y despliegue:** el dictamen individual determina qué puede mostrarse. Los modelos no aprobados se conservan como experimentales, sin autorización de despliegue predictivo. La logística no sustituye al árbol cuando este falla.

13. **Límites:** fórmula de la etiqueta y origen sintético no confirmados; sin validación institucional, sin inferencia causal o clínica. GPA final y retención son retrospectivos. Los errores no prueban ruido de etiquetas ni una causa concreta.
