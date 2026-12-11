# Comparación por protocolo

### Fase 4: validación histórica (7.500 muestras; selección histórica diferente)

| iteration | family | macro_f1 | precision_high | recall_high | f2_high | accuracy | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | arbol | 0.533385 | 0.622404 | 0.528030 | 0.544544 | 0.525733 | 884 | 600 |
| 0 | referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 | 0.533733 | 980 | 452 |
| 0 | random_forest | 0.534054 | 0.663762 | 0.487987 | 0.515278 | 0.531467 | 959 | 463 |

### exterior_OOF: 14 predictores

| iteration | family | macro_f1 | precision_high | recall_high | f2_high | accuracy | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | referencia | 0.539570 | 0.677192 | 0.473516 | 0.503822 | 0.538171 | 4602 | 1973 |
| 1 | arbol | 0.522571 | 0.643278 | 0.486672 | 0.511581 | 0.515714 | 4487 | 2359 |
| 1 | logistica | 0.539495 | 0.610441 | 0.549823 | 0.560964 | 0.533914 | 3935 | 3067 |
| 2 | referencia | 0.539570 | 0.677192 | 0.473516 | 0.503822 | 0.538171 | 4602 | 1973 |
| 2 | arbol | 0.528195 | 0.635441 | 0.508294 | 0.529483 | 0.523857 | 4298 | 2549 |
| 2 | logistica | 0.538958 | 0.602178 | 0.562979 | 0.570405 | 0.532857 | 3820 | 3251 |

### confirmacion_interna: 14 predictores

| iteration | family | macro_f1 | precision_high | recall_high | f2_high | accuracy | fn_high | fp_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 | 0.533733 | 980 | 452 |
| 1 | arbol | 0.533385 | 0.622404 | 0.528030 | 0.544544 | 0.525733 | 884 | 600 |
| 1 | logistica | 0.534326 | 0.614769 | 0.533369 | 0.547878 | 0.529733 | 874 | 626 |
| 2 | referencia | 0.534845 | 0.663941 | 0.476775 | 0.505262 | 0.533733 | 980 | 452 |
| 2 | arbol | 0.528369 | 0.628812 | 0.517352 | 0.536367 | 0.520533 | 904 | 572 |
| 2 | logistica | 0.533938 | 0.593610 | 0.565403 | 0.570828 | 0.528133 | 814 | 725 |
