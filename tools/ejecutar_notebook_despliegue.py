"""Crea y ejecuta el notebook de Fase 6 con el intérprete del proyecto."""
import os
import sys
from pathlib import Path

import nbformat as nb
from jupyter_client import KernelManager
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "wrangler/06_DESPLIEGUE/01_despliegue.ipynb"


def main():
    md, py = nb.v4.new_markdown_cell, nb.v4.new_code_cell
    book = nb.v4.new_notebook(cells=[
        md("# EduAnalytics · Fase 6\n\nUNIFRANZ · Minería de Datos · Grupo 5\n\n**Objetivo.** Llevar las evidencias de CRISP-DM a una aplicación académica local. El navegador usa JavaScript y Plotly. FastAPI coordina servicios que consultan CSV y modelos congelados. La demostración estática contiene agregados."),
        py("""from pathlib import Path
import sys
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p/'app/main.py').is_file())
sys.path.insert(0,str(ROOT))
from fastapi.testclient import TestClient
from app.main import app
from app.repository import SOURCE, PREP, digest, read_json
c = TestClient(app)
assert digest(SOURCE) == read_json(PREP/'manifest.json')['input']['sha256']
c.get('/api/v1/health').json()"""),
        md("## Indicador y fuente\n\nEl indicador siempre se calcula sobre etiquetas observadas. El filtro cambia el subconjunto y preserva la referencia global."),
        py("""from pprint import pprint
d = c.get('/api/v1/dashboard').json()
q = c.get('/api/v1/dataset/quality').json()
assert d['kpi'] == 100*d['classes'][2]['count']/d['n'] == 24.974
pprint({k:q[k] for k in ['rows','columns','missing','duplicates','unique_ids']})
pprint(d['classes'])
print('KPI (%)',d['kpi'])
f = c.post('/api/v1/analytics/filter',json={'categories':{'Burnout_Risk_Level':['High']}}).json()
assert f['kpi']==100 and f['global_kpi']==d['kpi']"""),
        md("## Modelos congelados\n\nLa demostración usa el árbol y la logística de la primera iteración de Fase 5. Los dictámenes experimentales siguen vigentes. K-means complementa el análisis con perfiles descriptivos."),
        py("""from app import services
from app.repository import CLASS_ORDER, FIRST, table
import numpy as np
from threadpoolctl import threadpool_limits
X = table(PREP/'validation.csv')[services.repo.predictors]
for name,family in [('tree','arbol'),('logistic','logistica')]:
    m = services.classifier(name)
    ref = table(FIRST/'confirmacion'/f'principal_{family}_predicciones.csv')
    with threadpool_limits(limits=1):
        assert np.array_equal(m.predict(X),ref.predicted)
        assert np.array_equal(m.predict_proba(X),ref[['prob_'+col for col in CLASS_ORDER]])
    print(name,m.threshold,c.get('/api/v1/models/'+name).json()['metrics']['high'])
r = c.post('/api/v1/simulation',json={'example':1,'acknowledged':True}).json()
pprint({k:r[k] for k in ['original_label','tree','logistic','agreement']})"""),
        md("## Pruebas del servicio y alcance\n\nLa simulación procesa características académicas. Su resultado se interpreta como ejercicio retrospectivo. La fórmula de las etiquetas y la procedencia sintética siguen sin confirmar. Confirmación externa independiente pendiente."),
        py("""p = c.get('/api/v1/clusters').json()
peak = next(x for x in p['profiles'] if x['Cluster']==1)
print({k:peak[k] for k in ['n','high_n','percent_total','percent_high_within','percent_all_high']})
sample = c.get('/api/v1/simulation/template?example=true').content
headers = {'Content-Type':'text/csv','X-Academic-Acknowledged':'true'}
assert c.post('/api/v1/simulation/batch',content=sample,headers=headers).json()['n']==1
assert c.post('/api/v1/reports/export',json={'kind':'dashboard','format':'html'}).status_code==200
evidence = ROOT/'wrangler/06_DESPLIEGUE/artefactos/navegador.json'
if evidence.exists():
    pprint(read_json(evidence))
else:
    print('La ejecución de navegador se registra en un artefacto separado.')"""),
        md("## Conclusión\n\nLos datos sustentan asociaciones y perfiles retrospectivos. El cierre académico integra esas evidencias en una aplicación y preserva el alcance experimental de los clasificadores. El KPI observado permanece en 24,974 %.")]
    )
    km = KernelManager(kernel_name="python3")
    km.kernel_spec.argv = [sys.executable,"-m","ipykernel_launcher","-f","{connection_file}"]
    cache = ROOT / ".cache/fase6-notebook"
    cache.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, IPYTHONDIR=str(cache/"ipython"), JUPYTER_RUNTIME_DIR=str(cache/"runtime"),
               PYTHONDONTWRITEBYTECODE="1")
    NotebookClient(book,km=km,timeout=180,record_timing=False,
                   resources={"metadata":{"path":str(ROOT)}}).execute(env=env)
    DEST.parent.mkdir(parents=True,exist_ok=True)
    DEST.write_text(nb.writes(book)+"\n",encoding="utf-8")
    print(DEST)


if __name__ == "__main__":
    main()
