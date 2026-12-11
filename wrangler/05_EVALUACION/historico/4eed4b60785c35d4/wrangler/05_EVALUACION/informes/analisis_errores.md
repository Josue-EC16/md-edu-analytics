# Errores pareados y su interpretación

| protocol | family | n | delta_macro_f1 | delta_recall_high | delta_precision_high | fn_reduced | wins_over_reference | losses_to_reference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| exterior_OOF | arbol | 35000 | -0.017000 | 0.013156 | -0.033914 | 115 | 2796 | 3582 |
| exterior_OOF | logistica | 35000 | -0.000075 | 0.076307 | -0.066752 | 667 | 752 | 901 |
| confirmacion_interna | arbol | 7500 | -0.001460 | 0.051255 | -0.041536 | 96 | 605 | 665 |
| confirmacion_interna | logistica | 7500 | -0.000519 | 0.056594 | -0.049171 | 106 | 121 | 151 |

Se conservan medias, medianas, DE, cuartiles, extremos y categorías de TP/FN/FP en los CSV de comparaciones. Las figuras usan OOF exterior para describir errores de desarrollo. La prueba histórica solo es diagnóstico retrospectivo. Superposición, ruido de etiquetas e información insuficiente son hipótesis, sin atribución causal.
