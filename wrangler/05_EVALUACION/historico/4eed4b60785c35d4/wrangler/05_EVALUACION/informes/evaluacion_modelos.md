# Modelos: protocolos separados

| protocol | scenario | family | macro_f1 | accuracy | precision_high | recall_high | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fase4_validacion_historica | principal | dummy | 0.198151 | 0.422933 | 0.000000 | 0.000000 | 1873 | 0 |
| Fase4_validacion_historica | principal | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| Fase4_validacion_historica | principal | logistica | 0.534845 | 0.533733 | 0.663941 | 0.476775 | 980 | 452 |
| Fase4_validacion_historica | principal | random_forest | 0.534054 | 0.531467 | 0.663762 | 0.487987 | 959 | 463 |
| Fase4_validacion_historica | sensibilidad | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| Fase4_validacion_historica | sensibilidad | logistica | 0.535526 | 0.534400 | 0.666915 | 0.477843 | 978 | 447 |
| Fase4_validacion_historica | sensibilidad | random_forest | 0.536140 | 0.533067 | 0.664978 | 0.490657 | 954 | 463 |
| Fase4_prueba_historica_solo_diagnostico | principal | logistica | 0.534332 | 0.535200 | 0.666143 | 0.452750 | 1025 | 425 |
| exterior_OOF | principal | referencia | 0.539570 | 0.538171 | 0.677192 | 0.473516 | 4602 | 1973 |
| confirmacion_interna | principal | referencia | 0.534845 | 0.533733 | 0.663941 | 0.476775 | 980 | 452 |
| exterior_OOF | principal | arbol | 0.522571 | 0.515714 | 0.643278 | 0.486672 | 4487 | 2359 |
| confirmacion_interna | principal | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| exterior_OOF | principal | logistica | 0.539495 | 0.533914 | 0.610441 | 0.549823 | 3935 | 3067 |
| confirmacion_interna | principal | logistica | 0.534326 | 0.529733 | 0.614769 | 0.533369 | 874 | 626 |
| exterior_OOF | sensibilidad | referencia | 0.539963 | 0.538714 | 0.677187 | 0.473744 | 4600 | 1974 |
| confirmacion_interna | sensibilidad | referencia | 0.535558 | 0.534400 | 0.667412 | 0.477843 | 978 | 446 |
| exterior_OOF | sensibilidad | arbol | 0.524156 | 0.517286 | 0.642825 | 0.487358 | 4481 | 2367 |
| confirmacion_interna | sensibilidad | arbol | 0.533385 | 0.525733 | 0.622404 | 0.528030 | 884 | 600 |
| exterior_OOF | sensibilidad | logistica | 0.539196 | 0.533914 | 0.614458 | 0.542615 | 3998 | 2976 |
| confirmacion_interna | sensibilidad | logistica | 0.534199 | 0.529600 | 0.615006 | 0.533903 | 873 | 626 |

### arbol: resultado y configuración

Parámetros `{"ccp_alpha":0.0,"class_weight":null,"criterion":"gini","max_depth":5,"min_samples_leaf":10,"min_samples_split":2}`; regla `argmax`. Selección interior factible: **False**. Dictamen **No aprobado**.

Frente a la referencia sobre los mismos 7.500 registros: Δ Recall High **+0.051255**, Δ Macro F1 **-0.001460**, falsos negativos reducidos **96**. High→Medium **631**; High→Low **253**; falsos positivos de High **600**.

Variables de mayor caída media de Macro F1 por permutación: **Weekly_GenAI_Hours, Year_of_Study, Institutional_Policy**. Importancia del modelo, sin interpretación causal. No se altera el criterio después de ver estas cifras.

### logistica: resultado y configuración

Parámetros `{"C":1,"class_weight":{"High":2,"Low":1,"Medium":1}}`; regla `High si P(High) >= 0.55`. Selección interior factible: **True**. Dictamen **No aprobado**.

Frente a la referencia sobre los mismos 7.500 registros: Δ Recall High **+0.056594**, Δ Macro F1 **-0.000519**, falsos negativos reducidos **106**. High→Medium **719**; High→Low **155**; falsos positivos de High **626**.

Variables de mayor caída media de Macro F1 por permutación: **Weekly_GenAI_Hours, Year_of_Study, Perceived_AI_Dependency**. Importancia del modelo, sin interpretación causal. No se altera el criterio después de ver estas cifras.
