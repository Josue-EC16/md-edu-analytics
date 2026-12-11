import csv
import io

import numpy as np
import pytest
from fastapi.testclient import TestClient
from threadpoolctl import threadpool_limits

from app import main, services
from app.repository import CLASS_ORDER, FIRST, PREP, TARGET, table


@pytest.fixture(scope="module")
def client():
    return TestClient(main.app)


@pytest.mark.parametrize("path", ["health","dashboard","dataset/schema","dataset/quality","dataset/options",
    "models","models/tree","models/logistic","evaluation","evaluation/history","clusters","project","methodology"])
def test_get(client,path):
    assert client.get("/api/v1/"+path).status_code == 200


def test_data(client):
    d = client.get("/api/v1/dashboard").json()
    assert d["n"] == 50000 and d["variables"] == 16
    assert [x["count"] for x in d["classes"]] == [16369,21144,12487]
    assert d["kpi"] == 24.974
    q = client.get("/api/v1/dataset/quality").json()
    assert q["missing"] == q["duplicates"] == 0 and q["unique_ids"] == 50000


@pytest.mark.parametrize("key,family,threshold", [("tree","arbol",None),("logistic","logistica",.55)])
def test_frozen_models(key,family,threshold):
    model = services.classifier(key)
    assert list(model.classes_) == CLASS_ORDER and model.threshold == threshold
    X = table(PREP/"validation.csv")[services.repo.predictors]
    saved = table(FIRST/"confirmacion"/f"principal_{family}_predicciones.csv")
    with threadpool_limits(limits=1):
        assert np.array_equal(model.predict(X), saved.predicted)
        assert np.array_equal(model.predict_proba(X), saved[["prob_"+c for c in CLASS_ORDER]])
    if threshold:
        from scripts.umbrales import decide
        assert decide(np.array([[.3,.15,.55],[.3,.16,.54]]), threshold).tolist() == ["High","Low"]


def test_filters_and_exploration(client):
    f = client.post("/api/v1/analytics/filter",json={"categories":{TARGET:["High"]}}).json()
    assert f["n"] == 12487 and f["kpi"] == 100 and f["global_kpi"] == 24.974
    empty = client.post("/api/v1/analytics/filter",json={"ranges":{"Weekly_GenAI_Hours":[-5,-3]}}).json()
    assert empty["n"] == 0 and empty["kpi"] is None
    assert client.post("/api/v1/analytics/filter",json={"categories":{"Student_ID":["100001"]}}).status_code == 422
    x = client.post("/api/v1/analytics/explore",json={"x":"Weekly_GenAI_Hours","chart":"heatmap"}).json()
    assert len(x["sample"]) == 2000 and "Student_ID" not in x["correlations"]["names"]
    assert len(client.post("/api/v1/recommendations",json={"categories":{TARGET:["High"]}}).json()) == 3
    recommendation = client.post("/api/v1/recommendations",json={"profile":1}).json()[-1]
    assert recommendation["evidence"]["n"] == 9765 and recommendation["evidence"]["profile"] == "Mayor uso de IA"


def test_simulation(client):
    endpoint = "/api/v1/simulation"
    result = client.post(endpoint,json={"example":1,"acknowledged":True}).json()
    assert result["tree"]["path"][0] == 0 and result["logistic"]["threshold"] == .55
    assert set(result["features"]) == set(services.repo.predictors)
    assert client.post(endpoint,json={"features":result["features"],"acknowledged":True}).json()["tree"] == result["tree"]
    bad = {**result["features"],"Major_Category":"unknown"}
    assert client.post(endpoint,json={"features":bad,"acknowledged":True}).status_code == 422
    assert client.post(endpoint,json={"example":1,"acknowledged":False}).status_code == 422
    assert client.post(endpoint,json={"example":99,"acknowledged":True}).status_code == 404


def test_batch(client, monkeypatch):
    template = client.get("/api/v1/simulation/template?example=true").text
    endpoint = "/api/v1/simulation/batch"
    headers = {"Content-Type":"text/csv","X-Academic-Acknowledged":"true"}
    r = client.post(endpoint,content=template,headers=headers)
    assert r.status_code == 200 and r.json()["n"] == 1
    assert client.post(endpoint,content="email\nuser@example.test",headers=headers).status_code == 422
    bad = list(csv.reader(io.StringIO(template)))
    bad[1][bad[0].index("Weekly_GenAI_Hours")] = "nan"
    payload = "\n".join(",".join(row) for row in bad)
    assert client.post(endpoint,content=payload,headers=headers).json()["detail"]["rows"][0]["line"] == 2
    monkeypatch.setattr(main,"MAX_ROWS",1)
    assert client.post(endpoint,content=template+template.splitlines()[1]+"\n",headers=headers).status_code == 413
    monkeypatch.setattr(main,"MAX_BYTES",10)
    assert client.post(endpoint,content=template,headers=headers).status_code == 413


@pytest.mark.parametrize("kind",["dashboard","filtered","evaluation","clusters"])
@pytest.mark.parametrize("fmt",["csv","json","html"])
def test_exports(client,kind,fmt):
    response = client.post("/api/v1/reports/export",json={"kind":kind,"format":fmt})
    assert response.status_code == 200 and response.content
    assert "Student_ID" not in response.text
    assert "'=SUM" in main.safe_csv([{"a":"=SUM(1,2)"}])
