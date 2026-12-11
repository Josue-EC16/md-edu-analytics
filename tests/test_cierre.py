import csv
import io
import json
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from fastapi.testclient import TestClient

from app import main, services
from app.repository import CLASS_ORDER, ROOT, TARGET, digest
from tools.evidencia_despliegue import validate_browser
from tools.verificar_integridad import require_hash


@pytest.fixture(scope="module")
def client():
    with TestClient(main.app) as client:
        yield client


@pytest.mark.parametrize("payload", [
    {}, {"acknowledged":False}, {"acknowledged":1}, {"acknowledged":0},
    {"acknowledged":"true"}, {"acknowledged":"false"}, {"acknowledged":None},
])
def test_acknowledgement_requires_true_boolean(client, payload):
    response = client.post("/api/v1/simulation",json={"example":1,**payload})
    assert response.status_code == 422
    assert response.json()["detail"][0]["field"] == "body.acknowledged"


def template_csv(client):
    return client.get("/api/v1/simulation/template?example=true").text


@pytest.mark.parametrize("case, message", [
    ("unclosed_header","línea 1"), ("empty","Añade la cabecera"), ("missing","14 predictores"),
    ("additional","14 predictores"), ("encoding","UTF-8"), ("unclosed_row","línea 2"),
    ("short_row","Cantidad de columnas"),
])
def test_batch_handles_invalid_csv(client,case,message):
    header, data = template_csv(client).splitlines()
    raw = {
        "unclosed_header":b'"pendiente', "empty":b"", "missing":header.rsplit(",",1)[0].encode(),
        "additional":(header+",extra").encode(), "encoding":b"\xff\xfe\x01",
        "unclosed_row":(header+'\n"sin cierre').encode(), "short_row":(header+"\n"+data.rsplit(",",1)[0]).encode(),
    }[case]
    r = client.post("/api/v1/simulation/batch",content=raw,headers={
        "Content-Type":"text/csv","X-Academic-Acknowledged":"true"})
    assert r.status_code == 422 and message in r.text
    assert "Traceback" not in r.text


def test_readiness_and_liveness(client, monkeypatch):
    assert client.get("/api/v1/health/live").json() == {"status":"alive"}
    ready = client.get("/api/v1/health/ready")
    assert ready.status_code == 200 and all(ready.json()["components"].values())
    monkeypatch.setitem(services.repo.__dict__,"models",{"tree":"fallo de prueba", "logistic":services.classifier("logistic")})
    assert client.get("/api/v1/health/live").status_code == 200
    failed = client.get("/api/v1/health/ready")
    assert failed.status_code == 503 and failed.json()["models"] == {"tree":False,"logistic":True}
    assert client.get("/api/v1/health").json()["status"] == "degraded"
    assert client.get("/api/v1/dashboard").json()["kpi"] == 24.974
    result = client.post("/api/v1/simulation",json={"example":1,"acknowledged":True}).json()
    assert not result["tree"]["available"] and result["logistic"]["available"] and result["agreement"] is None


@pytest.mark.parametrize("labels,ranges,expected", [
    (["High"],{}, "conditioned"),
    (["Low"],{}, "conditioned"),
    (["High","Medium"],{}, "conditioned"),
    (CLASS_ORDER,{}, None),
    ([],{"Weekly_GenAI_Hours":[20,40]}, "segment"),
    (["High"],{"Weekly_GenAI_Hours":[20,40]}, "conditioned"),
    ([],{"Weekly_GenAI_Hours":[-5,-4]}, None),
    ([],{"Weekly_GenAI_Hours":[10.0001,10.002]}, None),
    ([],{}, None),
])
def test_recommendations_follow_filter_context(client,labels,ranges,expected):
    filters = {"categories":{TARGET:labels},"ranges":ranges}
    data = client.post("/api/v1/analytics/filter",json=filters).json()
    result = client.post("/api/v1/recommendations",json=filters).json()
    actual = {x["id"] for x in result}
    assert actual == {"literacy","research"} | ({expected} if expected else set())
    assert data["target_conditioned"] == (expected == "conditioned")
    if data["target_conditioned"]:
        assert "condicionada" in data["comparison_note"]
    if ranges.get("Weekly_GenAI_Hours") == [-5,-4]:
        assert data["n"] == 0 and data["kpi"] is None


def test_nonempty_small_group_does_not_trigger(client):
    first = services.repo.data.iloc[0]
    hours = ["Weekly_GenAI_Hours","Traditional_Study_Hours"]
    filters = {"ranges":{name:[float(first[name])]*2 for name in hours}}
    data = client.post("/api/v1/analytics/filter",json=filters).json()
    assert 0 < data["n"] < 30 and data["small"]
    assert all(x["id"] != "segment" for x in client.post("/api/v1/recommendations",json=filters).json())


@pytest.mark.parametrize("kind,filters",[
    ("dashboard",{}),
    ("filtered",{"categories":{"Major_Category":["STEM"],TARGET:["High"]},"ranges":{"Weekly_GenAI_Hours":[20,40]}}),
    ("filtered",{"ranges":{"Weekly_GenAI_Hours":[-5,-4]}}),
])
def test_aggregate_csv_exports_context(client,kind,filters):
    expected = client.get("/api/v1/dashboard").json() if kind=="dashboard" else client.post(
        "/api/v1/analytics/filter",json=filters).json()
    r = client.post("/api/v1/reports/export",json={"kind":kind,"format":"csv","filters":filters})
    assert r.status_code == 200
    rows = list(csv.DictReader(io.StringIO(r.text)))
    assert set(row["section"] for row in rows) == ({"distribution","statistics"} if expected["n"] else {"distribution"})
    assert {row["category"] for row in rows if row["section"]=="distribution"} == set(CLASS_ORDER)
    assert sum(int(row["value"]) for row in rows if row["statistic"]=="count") == expected["n"]
    for row in rows:
        assert row["n_total"] == "50000" and int(row["n_subset"]) == expected["n"]
        assert float(row["kpi_global_percent"]) == 24.974 and row["source"].startswith("https://www.kaggle.com/")
        assert datetime.fromisoformat(row["generated_utc"]).tzinfo is not None
        assert json.loads(row["filters"]) == expected.get("filters",{"categories":{},"ranges":{}})
        if row["section"]=="statistics":
            assert row["unit"] and float(row["value"]) == expected["stats"][row["variable"]][row["statistic"]]
    assert (rows[0]["kpi_subset_percent"] == "") == (not expected["n"])
    assert "Student_ID" not in r.text
    assert "' @op" in main.safe_csv([{"label":" @op","value":-2}])


def test_spearman_scope_and_filtered_empty_group(client):
    query = {"x":"Weekly_GenAI_Hours","chart":"heatmap","filters":{"categories":{TARGET:["High"]}}}
    heat = client.post("/api/v1/analytics/explore",json=query).json()["correlations"]
    assert heat["method"] == "Spearman" and heat["n"] == 12487 and heat["scale"] == [-1,1]
    assert heat["filters"]["categories"][TARGET] == ["High"]
    query["filters"]["ranges"] = {"Weekly_GenAI_Hours":[-5,-4]}
    empty = client.post("/api/v1/analytics/explore",json=query).json()
    assert empty["n"] == 0 and all(v is None for row in empty["correlations"]["values"] for v in row)


def test_history_and_methodology_sources(client):
    result = client.get("/api/v1/evaluation/history").json()
    assert len(result) == 32
    assert {row["stage"] for row in result} == {"Fase 4","Fase 5 · Iteración 1","Fase 5 · Iteración 2"}
    for row in result:
        assert row["n"] in {7500,35000} and row["source"].endswith(".csv")
        assert 0 <= row["f2_high"] <= 1 and 0 <= row["balanced_accuracy"] <= 1
        assert row["f2_origin"].startswith("Registrado" if row["stage"].endswith("2") else "Recalculado")
    phases = client.get("/api/v1/methodology").json()
    assert len(phases) == 6
    for phase in phases:
        assert all(phase[x] for x in ("question","objective","work","method","result","decision","handoff"))
        for src in phase["sources"]:
            assert client.get(src["url"].removeprefix(".")).status_code == 200
    assert client.get("/fuentes/manifest.json").status_code == 404


def test_verifier_detects_artifact_tamper():
    cache = ROOT/".cache"
    cache.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="integridad-",dir=cache) as isolated:
        artifact = Path(isolated)/"particion.csv"
        artifact.write_bytes(b"original")
        expected = digest(artifact)
        require_hash(artifact,expected)
        artifact.write_bytes(b"modificado")
        with pytest.raises(ValueError,match="Huella incorrecta"):
            require_hash(artifact,expected)


def test_verifier_rejects_stale_browser_evidence():
    with pytest.raises(ValueError,match="desactualizada"):
        validate_browser({"status":"pass","build":{"identity":"anterior"}},ROOT,{"identity":"nuevo"})
