"""Verifica la entrega vigente y escribe una evidencia nueva sin reentrenar."""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import joblib
import nbformat
import numpy as np
from fastapi.testclient import TestClient
from sklearn.metrics import confusion_matrix, fbeta_score
from threadpoolctl import threadpool_limits

from app import services
from app.main import app
from app.repository import CLASS_ORDER, FIRST, PREP, TARGET, digest, read_json, table, verified
from tools.evidencia_despliegue import git_context, identity, validate_browser
from tools.verificar_integridad import verify_data, verify_experiments, verify_f3_context

MATRICES = {
    "tree":[[1448,911,96],[1162,1506,504],[253,631,989]],
    "logistic":[[1185,1170,100],[857,1789,526],[155,719,999]],
}
PHASE = ROOT/"wrangler/06_DESPLIEGUE"


def verify_inference(client):
    validation = table(PREP/"validation.csv")
    X = validation[services.repo.predictors]
    truth = validation[TARGET]
    evidence = {}
    with threadpool_limits(limits=1):
        for key, family, threshold in (("tree", "arbol", None), ("logistic", "logistica", .55)):
            classifier = services.classifier(key)
            assert classifier.threshold == threshold
            prediction = classifier.predict(X)
            estimates = classifier.predict_proba(X)
            saved = table(verified(FIRST / "confirmacion" / f"principal_{family}_predicciones.csv"))
            assert np.array_equal(validation[["_row_id","Student_ID"]],saved[["_row_id","Student_ID"]])
            assert np.array_equal(truth,saved.actual) and np.array_equal(prediction,saved.predicted)
            assert np.array_equal(estimates,saved[["prob_"+c for c in CLASS_ORDER]])
            assert np.allclose(estimates.sum(axis=1),1,rtol=0,atol=1e-12)
            decision = np.asarray(CLASS_ORDER)[estimates.argmax(axis=1)] if threshold is None else np.where(
                estimates[:,2]>=threshold,"High",np.asarray(CLASS_ORDER[:2])[estimates[:,:2].argmax(axis=1)])
            assert np.array_equal(prediction,decision)
            matrix = confusion_matrix(truth,prediction,labels=CLASS_ORDER).tolist()
            api = client.get(f"/api/v1/models/{key}").json()
            assert matrix == MATRICES[key] == api["metrics"]["confusion"]
            f2 = fbeta_score(truth.eq("High"),prediction=="High",beta=2)
            assert f2 == api["metrics"]["high"]["f2"]
            example = client.post("/api/v1/simulation",json={"example":1,"acknowledged":True}).json()
            candidate = table(PREP/"validation.csv").iloc[[0]][services.repo.predictors]
            candidate.iloc[0] = [example["features"][var] for var in candidate.columns]
            assert example[key]["label"] == classifier.predict(candidate)[0]
            np.testing.assert_allclose(list(example[key]["estimates"].values()),classifier.predict_proba(candidate)[0],rtol=0,atol=1e-15)
            evidence[key] = {"n":len(saved),"matrix":matrix,"threshold":threshold,"probabilities":"EXACT","f2_high":float(f2),
                             "model_sha256":digest(FIRST/"confirmacion"/f"principal_{family}.joblib")}
        bundle = joblib.load(verified(FIRST/"kmeans/segmentacion_descriptiva.joblib"))
        assigned = table(verified(FIRST/"kmeans/asignaciones.csv"))
        clusters = bundle["kmeans"].predict(bundle["scaler"].transform(services.repo.data[bundle["predictors"]]))
    np.testing.assert_array_equal(assigned.Cluster,clusters)
    assert client.get("/api/v1/clusters").json()["profiles"] == services.clusters()["profiles"]
    evidence["kmeans"] = {"n":len(assigned),"assignments":"EXACT","fit_performed":False}
    return evidence


def verify(browser_path):
    expected = identity()
    browser = read_json(browser_path)
    validate_browser(browser,browser_path.parent,expected)
    tests = subprocess.run([sys.executable,"-B","-X","utf8","-m","pytest","-q","-p","no:cacheprovider"],
                           cwd=ROOT,capture_output=True,text=True,encoding="utf-8")
    deps = subprocess.run([sys.executable,"-m","pip","check"],cwd=ROOT,capture_output=True,text=True)
    with TestClient(app) as client:
        live = client.get("/api/v1/health/live")
        ready = client.get("/api/v1/health/ready")
        assert live.status_code == ready.status_code == 200
        inferred = verify_inference(client)
    phase_files = ["README.md","01_despliegue.ipynb","PLAN_DESPLIEGUE.md","PLAN_MANTENIMIENTO.md","MANUAL_USUARIO.md",
                   "MANUAL_TECNICO.md","INFORME_PRUEBAS.md","INFORME_FASE_6.md","INFORME_FINAL_PROYECTO.md","CONCLUSIONES.md"]
    phase_hashes = {name:digest(PHASE/name) for name in phase_files}
    notebook = nbformat.read(PHASE/"01_despliegue.ipynb",as_version=4)
    nbformat.validate(notebook)
    code = [cell for cell in notebook.cells if cell.cell_type=="code"]
    assert code and [c.execution_count for c in code]==list(range(1,len(code)+1))
    assert not any(o.output_type=="error" for cell in code for o in cell.outputs)
    return {
        "timestamp":datetime.now(timezone.utc).isoformat(), "git":git_context(),
        "status":"pass" if tests.returncode == deps.returncode == 0 else "incomplete",
        "build":expected, "historical_preparation":verify_f3_context(), "historical_experiments":verify_experiments(),
        "dataset":verify_data(), "inference":inferred, "health":ready.json(),
        "phase6_documents_sha256":phase_hashes,"notebook_execution_counts":[c.execution_count for c in code],
        "pytest":{"returncode":tests.returncode,"stdout":tests.stdout,"stderr":tests.stderr},
        "dependency_check":{"returncode":deps.returncode,"stdout":deps.stdout},
        "browser":{"sha256":digest(browser_path),"identity":browser["build"]["identity"],"modules":browser["modules"],
                   "viewports":browser["viewports"],"flows":browser["flows"],"static_modules":browser["static_modules"]},
        "limits":["Evaluación académica local.","Clasificadores experimentales.","Confirmación externa pendiente."],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Elige una ruta nueva para no sobrescribir evidencia.")
    result = verify(args.browser)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(result["pytest"]["stdout"])
    print(f'Verificación {result["status"]} · {result["build"]["identity"]} · {args.output}')
    sys.exit(0 if result["status"]=="pass" else 1)
