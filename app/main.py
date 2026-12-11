"""API REST y recursos de la aplicación local."""
import csv
import base64
import html
import io
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from plotly.offline import get_plotlyjs
from pydantic import BaseModel, ConfigDict, StrictBool, field_validator
from starlette.concurrency import run_in_threadpool

from . import services as s
from .methodology import SOURCES, methodology
from .repository import ROOT, SOURCE, TARGET, records

WEB = Path(__file__).with_name("frontend")
PREFIX = "/api/v1"
LOG = logging.getLogger("eduanalytics")
MAX_BYTES = int(os.getenv("EDU_MAX_CSV_BYTES", "5000000"))
MAX_ROWS = int(os.getenv("EDU_MAX_CSV_ROWS", "10000"))
DISCLAIMER = "Simulación académica basada en modelos experimentales. Utilizar exclusivamente datos ficticios o ejemplos autorizados del dataset. Los resultados no constituyen diagnósticos ni evaluaciones personales válidas."


class Explore(BaseModel):
    model_config = ConfigDict(extra="forbid")
    x: str
    y: str | None = None
    chart: Literal["histogram", "bar", "box", "scatter", "heatmap", "group", "stack", "table"]
    filters: s.Filter = s.Filter()


class Simulation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    features: dict[str, str | int | float | bool] | None = None
    example: int | None = None
    acknowledged: StrictBool

    @field_validator("acknowledged")
    @classmethod
    def confirm_academic_use(cls, acknowledged):
        if not acknowledged:
            raise ValueError("Confirma el alcance académico con el valor booleano true.")
        return acknowledged


class Export(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["dashboard", "filtered", "clusters", "evaluation"]
    format: Literal["csv", "json", "html"]
    filters: s.Filter = s.Filter()


class RecommendationRequest(s.Filter):
    profile: Literal[0, 1, 2] | None = None


class Health(BaseModel):
    status: Literal["ok", "degraded"]
    models: dict[str, bool]
    mode: Literal["academic"]


class Readiness(Health):
    components: dict[str, bool]


def quality():
    frame = s.repo.data
    return {"rows": len(frame), "columns": len(frame.columns), "missing": int(frame.isna().sum().sum()),
            "duplicates": int(frame.duplicated().sum()), "unique_ids": int(frame.Student_ID.nunique()),
            "missing_by_column": frame.isna().sum().to_dict()}


def project():
    return {"name": "EduAnalytics", "title": "EduAnalytics: Análisis de patrones de uso de IA generativa y riesgo de burnout estudiantil",
            "university": "Universidad Privada Franz Tamayo — UNIFRANZ", "course": "Minería de Datos", "group": "Grupo 5",
            "teacher": None, "team": ["Milenka Melody Chuquimia Osco", "Edson Teddy Tito Chuquimia",
                                      "Carlos Daniel Valverde Mendoza", "Álvaro Luis Carlos del Carpio Blanco",
                                      "Marcelo Josué Escobar Chipana"],
            "repository": "https://github.com/Josue-EC16/md-edu-analytics",
            "objective": "Identificar patrones de uso de IA generativa y hábitos académicos asociados con niveles elevados de riesgo de burnout, para apoyar la detección de perfiles de mayor riesgo y futuras estrategias de uso responsable de IA en estudiantes.",
            "dataset": "https://www.kaggle.com/datasets/ranaghulamnabi/ai-usage-and-student-academic-performance-analysis",
            "source": SOURCE.name, "license": "CC0 declarada por el publicador",
            "limitation": "Fórmula de la etiqueta y origen sintético sin confirmar. Confirmación externa independiente pendiente."}


def safe_csv(rows):
    output = io.StringIO(newline="")
    if rows:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: "'" + v if isinstance(v, str) and (v.lstrip().startswith(("=", "+", "-", "@")) or v.startswith(("\t", "\r", "\n"))) else v for k, v in row.items()})
    return output.getvalue()


def export_payload(body):
    if body.kind == "dashboard":
        data = s.dashboard()
    elif body.kind == "filtered":
        data = s.segmented(body.filters)
    elif body.kind == "clusters":
        data = s.clusters()
    else:
        data = {"models": [{k: v for k, v in s.model_details(name).items() if k in {"experiment", "protocol", "metrics", "model"}} for name in ("tree", "logistic")]}
    rows = data.get("classes") or data.get("profiles")
    if rows is None:
        rows = [{"model": m["model"], "protocol": m["protocol"], "f1_macro": m["metrics"]["macro_f1"],
                 **m["metrics"]["high"]} for m in data.get("models", [])]
    return data, rows


def aggregate_csv(data, kind, stamp, source):
    filters = data.get("filters", s.Filter().model_dump())
    context = {
        "report":kind, "n_total":s.dashboard()["n"], "n_subset":data["n"],
        "kpi_global_percent":s.dashboard()["kpi"], "kpi_subset_percent":data["kpi"],
        "filters":json.dumps(filters, ensure_ascii=False, sort_keys=True),
        "source":source, "generated_utc":stamp,
        "limitation":data.get("comparison_note") or "Etiquetas observadas. Asociaciones retrospectivas del CSV.",
    }
    rows = [
        {**context, "section":"distribution", "variable":TARGET, "category":row["label"],
         "statistic":key, "value":row[key], "unit":unit}
        for row in data["classes"] for key, unit in (("count", "registros"), ("percent", "%"))
    ]
    schema = s.schema_map()
    rows.extend(
        {**context, "section":"statistics", "variable":variable, "category":"",
         "statistic":key, "value":value, "unit":schema[variable]["unit"]}
        for variable, stats in data["stats"].items() for key, value in stats.items()
    )
    return rows


def export_report(body: Export):
    data, rows = export_payload(body)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    headers = {}
    if body.format != "html":
        headers["Content-Disposition"] = f'attachment; filename="eduanalytics-{body.kind}.{body.format}"'
    if body.format == "csv":
        if body.kind in {"dashboard", "filtered"}:
            rows = aggregate_csv(data, body.kind, stamp, project()["dataset"])
        return Response(safe_csv(rows), media_type="text/csv", headers=headers)
    if body.format == "json":
        return JSONResponse({"project": project()["name"], "source": project()["dataset"], "generated": stamp,
                             "kind": body.kind, "data": data}, headers=headers)
    columns = list(rows[0]) if rows else []
    esc = html.escape
    head = "".join(f"<th>{esc(k)}</th>" for k in columns)
    content = "".join("<tr>" + "".join(f"<td>{esc(str(row.get(k, '')))}</td>" for k in columns) + "</tr>" for row in rows)
    bars = ""
    interpretation = "Las proporciones y métricas se interpretan dentro de la muestra indicada."
    def meter(label, value, maximum):
        return f'<p>{esc(label)} <meter min="0" max="{max(maximum, 1)}" value="{value}"></meter> {value}</p>'
    if "classes" in data:
        bars = "".join(meter(r["label"],r["count"],data["n"]) for r in rows)
        stats = [{"variable":k, **v} for k,v in data["stats"].items()]
        if stats:
            bars += "<h2>Estadísticas del grupo</h2><ul>" + "".join(
                f"<li>{esc(r['variable'])} · media {r['mean']:.2f} · mediana {r['median']:.2f}</li>" for r in stats
            ) + "</ul>"
        interpretation = "El denominador del subconjunto es el número de registros seleccionados. La línea base utiliza todo el CSV."
        if data.get("comparison_note"):
            interpretation += " " + data["comparison_note"]
    elif "profiles" in data:
        bars = "".join(meter(r["name"], round(r["percent_high_within"],2),100) for r in rows)
        interpretation = "Las barras indican el porcentaje de High dentro de cada perfil. Su participación y concentración usan otros denominadores."
    elif rows:
        bars = "".join(meter(r["model"],round(r["f1_macro"],6),1) for r in rows)
        interpretation = "F1 macro en la confirmación interna de la primera iteración. Los clasificadores conservan su dictamen experimental."
    logo = base64.b64encode((WEB / "assets/brand.webp").read_bytes()).decode("ascii")
    return HTMLResponse(f"""<!doctype html><html lang="es"><meta charset="utf-8"><title>Informe EduAnalytics</title>
<style>body{{font:16px system-ui;color:#12304b;margin:2rem}}table{{border-collapse:collapse}}th,td{{border:1px solid #ccd6de;padding:.5rem}}img{{width:170px}}meter{{width:14rem}}@media print{{body{{margin:0}}}}</style>
<img src="data:image/webp;base64,{logo}" alt="EduAnalytics"><h1>Informe académico · {esc(body.kind)}</h1>
<p>{stamp} · <a href="{project()['dataset']}">Fuente Kaggle</a></p><p>Filtros {esc(json.dumps(data.get('filters', s.Filter().model_dump()), ensure_ascii=False))}</p>
{bars}<p>{esc(interpretation)}</p><table><thead><tr>{head}</tr></thead><tbody>{content}</tbody></table>
<p>KPI de referencia observado: {s.dashboard()['kpi']:.3f} %. Los resultados corresponden al protocolo indicado.</p>
<p>{esc(project()['limitation'])} {esc(s.NOTICE)}</p></html>""")


def batch_rows(raw):
    try:
        data = raw.decode("utf-8-sig")
    except UnicodeError:
        raise HTTPException(422, "El CSV debe estar codificado en UTF-8.") from None
    if "\0" in data:
        raise HTTPException(422, "Contenido CSV inválido.")
    first = data.partition("\n")[0]
    reader = csv.reader(io.StringIO(data, newline=""), delimiter=";" if ";" in first else ",", strict=True)
    rows, warnings, issues = [], [], []
    try:
        header = next(reader, [])
        if not header:
            raise HTTPException(422, "Añade la cabecera de la plantilla con los 14 predictores.")
        if len(header) != len(s.repo.predictors) or set(header) != set(s.repo.predictors):
            raise HTTPException(422, "La cabecera debe contener solo los 14 predictores, sin columnas duplicadas ni adicionales.")
        for count, values in enumerate(reader, 1):
            if count > MAX_ROWS:
                raise HTTPException(413, "Se excedió el máximo de filas.")
            try:
                if len(values) != len(header):
                    raise ValueError("Cantidad de columnas incorrecta.")
                row, notes = s.validate_row(dict(zip(header, values)), csv=True)
                rows.append(row)
                warnings.append(notes)
            except ValueError as error:
                if len(issues) < 100:
                    issues.append({"line": reader.line_num, "message": str(error)})
    except csv.Error:
        raise HTTPException(422, f"Formato CSV inválido en línea {reader.line_num}.") from None
    if issues or not rows:
        raise HTTPException(422, {"message": "Corrige el archivo antes de ejecutar el lote.", "rows": issues})
    return {"n": len(rows), "notice": DISCLAIMER,
            "results": [dict(value, row=i, warnings=warnings[i-1]) for i, value in enumerate(s.predict_rows(rows), 1)]}


def create_app(serve_frontend=True):
    api = FastAPI(title="EduAnalytics", version="1.0.0", docs_url=None, redoc_url=None)
    cors = [v.strip() for v in os.getenv("EDU_CORS_ORIGINS", "").split(",") if v.strip()]
    if cors:
        api.add_middleware(CORSMiddleware, allow_origins=cors, allow_methods=["GET", "POST"],
                           allow_headers=["Content-Type", "X-Academic-Acknowledged"])

    @api.exception_handler(ValueError)
    async def values(_, error):
        return JSONResponse({"detail": str(error)}, status_code=422)

    @api.exception_handler(RequestValidationError)
    async def validation(_, error):
        return JSONResponse({"detail": [{"field": ".".join(map(str, item["loc"])), "message": item["msg"]} for item in error.errors()]}, status_code=422)

    @api.exception_handler(Exception)
    async def internal(request, error):
        LOG.error("Error interno %s %s (%s)", request.method, request.url.path, type(error).__name__)
        return JSONResponse({"detail": "No se pudo completar la operación."}, status_code=500)

    def readiness():
        components = {}
        for key, load in (
            ("dataset", lambda: s.dashboard()),
            ("profiles", lambda: s.clusters()),
            ("evaluation", lambda: s.history()),
            ("simulation_examples", lambda: s.repo.examples),
        ):
            try:
                load()
                components[key] = True
            except (OSError, ValueError, KeyError, LookupError):
                components[key] = False
        if serve_frontend:
            components["frontend"] = all((WEB / name).is_file() for name in (
                "index.html", "app.js", "style.css", "config.js", "assets/brand.webp",
                "vendor/swagger-ui-bundle.js", "vendor/swagger-ui.css",
            ))
        models = {key: key in s.repo.models and not isinstance(s.repo.models[key], str)
                  for key in ("tree", "logistic")}
        return Readiness(status="ok" if all(components.values()) and all(models.values()) else "degraded",
                         components=components, models=models, mode="academic")

    @api.get(PREFIX + "/health/live")
    def live():
        return {"status": "alive"}

    @api.get(PREFIX + "/health/ready", response_model=Readiness, responses={503: {"model": Readiness}})
    def ready(response: Response):
        result = readiness()
        response.status_code = 200 if result.status == "ok" else 503
        return result

    @api.get(PREFIX + "/health", response_model=Health)
    def health():
        result = readiness()
        return Health(status=result.status, models=result.models, mode=result.mode)

    api.get(PREFIX + "/dashboard")(s.dashboard)
    api.get(PREFIX + "/dataset/quality")(quality)
    api.get(PREFIX + "/dataset/schema")(lambda: s.repo.schema)
    api.get(PREFIX + "/dataset/options")(lambda: [x for x in s.repo.schema if x["name"] in s.FILTERS])
    api.get(PREFIX + "/clusters")(s.clusters)
    api.get(PREFIX + "/evaluation/history")(s.history)
    api.get(PREFIX + "/methodology")(methodology)
    api.get(PREFIX + "/project")(project)
    api.post(PREFIX + "/reports/export")(export_report)

    @api.post(PREFIX + "/analytics/filter")
    def filter_data(filters: s.Filter = Body(...)):
        return s.segmented(filters)

    @api.post(PREFIX + "/analytics/explore")
    def explore(body: Explore):
        return s.explore(body.x, body.y, body.chart, body.filters)

    @api.get(PREFIX + "/models/{key}")
    def model(key: Literal["tree", "logistic"]):
        return s.model_details(key)

    @api.get(PREFIX + "/models")
    @api.get(PREFIX + "/evaluation")
    def evaluation():
        return {"models": [s.model_details(key) for key in ("tree", "logistic")], "criteria": {
            "first_macro_f1_loss": 0, "second_macro_f1_loss": .005, "precision_high_minimum": .60,
            "recall_high": "superior a la referencia comparable", "dictum": "Clasificadores experimentales en ambas iteraciones"}}

    @api.post(PREFIX + "/recommendations")
    def recommend(filters: RecommendationRequest):
        if filters.profile is None:
            return s.recommendations(s.segmented(filters))
        profile = next(p for p in s.clusters()["profiles"] if p["Cluster"] == filters.profile)
        rules = s.recommendations({"n": profile["n"], "kpi": profile["percent_high_within"]})
        for rule in rules:
            if rule["id"] == "segment":
                rule["evidence"]["profile"] = profile["name"]
                rule["source"] = "Asignaciones verificadas de K-means · Fase 5"
        return rules

    @api.get(PREFIX + "/simulation/examples")
    def examples():
        return [{"code": i + 1, "label": row[TARGET]} for i, row in enumerate(records(s.repo.examples))]

    @api.get(PREFIX + "/simulation/template")
    def template(example: bool = False):
        row = {}
        for item in s.repo.schema:
            if item["predictor"]:
                row[item["name"]] = item["categories"][0] if "categories" in item else (item["min"] + item["max"]) / 2
                if item["kind"] == "integer":
                    row[item["name"]] = int(row[item["name"]])
        text = safe_csv([row]) if example else ",".join(s.repo.predictors) + "\r\n"
        return Response(text, media_type="text/csv", headers={"Content-Disposition": 'attachment; filename="eduanalytics-plantilla.csv"'})

    @api.post(PREFIX + "/simulation")
    def simulation(body: Simulation):
        if (body.features is None) == (body.example is None):
            raise HTTPException(422, "Elige un ejemplo o proporciona las características.")
        label = None
        if body.example is not None:
            if not 1 <= body.example <= len(s.repo.examples):
                raise HTTPException(404, "Ejemplo no disponible.")
            profile = records(s.repo.examples.iloc[[body.example - 1]])[0]
            label = profile.pop(TARGET)
        else:
            profile = body.features
        row, warnings = s.validate_row(profile)
        return {**s.predict_rows([row])[0], "features": row, "original_label": label,
                "warnings": warnings, "notice": DISCLAIMER}

    @api.post(PREFIX + "/simulation/batch")
    async def batch(request: Request):
        if request.headers.get("content-type", "").split(";")[0] != "text/csv":
            raise HTTPException(415, "Envía un archivo CSV con Content-Type text/csv.")
        if request.headers.get("x-academic-acknowledged") != "true":
            raise HTTPException(422, "Confirma el alcance académico.")
        raw = bytearray()
        async for part in request.stream():
            if len(raw) + len(part) > MAX_BYTES:
                raise HTTPException(413, "El archivo supera el límite configurado.")
            raw.extend(part)
        return await run_in_threadpool(batch_rows, raw)

    @api.get("/docs", include_in_schema=False)
    def docs():
        if (WEB / "vendor/swagger-ui-bundle.js").is_file():
            return HTMLResponse("""<!doctype html><html lang="es"><title>API · EduAnalytics</title>
<link rel="stylesheet" href="/ui/vendor/swagger-ui.css"><div id="swagger-ui"></div>
<script src="/ui/vendor/swagger-ui-bundle.js"></script><script>SwaggerUIBundle({url:"/openapi.json",dom_id:"#swagger-ui",validatorUrl:null,supportedSubmitMethods:["get","post"]})</script></html>""")
        items = "".join(f"<li><code>{html.escape(method.upper())} {html.escape(path)}</code></li>" for path, operations in api.openapi()["paths"].items() for method in operations)
        return HTMLResponse(f'<!doctype html><html lang="es"><title>API · EduAnalytics</title><h1>API EduAnalytics</h1><p><a href="/openapi.json">Esquema OpenAPI</a></p><ul>{items}</ul></html>')

    @api.get("/vendor/plotly.min.js", include_in_schema=False)
    def plotly_js():
        return Response(get_plotlyjs(), media_type="application/javascript")

    @api.get("/logo.webp", include_in_schema=False)
    def logo():
        return FileResponse(ROOT / "LogoTipo_EduAnalytics.webp")

    @api.get("/fuentes/{name}", include_in_schema=False)
    def source_document(name: str):
        path = SOURCES.get(name)
        if path is None or not path.is_file():
            raise HTTPException(404, "Fuente no disponible.")
        return FileResponse(path, filename=path.name)

    if serve_frontend:
        api.mount("/ui", StaticFiles(directory=WEB, check_dir=False), name="ui")

        @api.get("/", include_in_schema=False)
        def index():
            return FileResponse(WEB / "index.html")
    return api


app = create_app(os.getenv("EDU_SERVE_FRONTEND", "1") == "1")
