"""Identidad reproducible del código, entradas y configuración de los recorridos."""
import hashlib
import json
import os
import subprocess
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.methodology import SOURCES
from app.repository import FIRST, MODELING, PREP, ROOT, SECOND, SOURCE, digest
from app.services import history
from tools.verificar_integridad import require_hash

MODULES = ["inicio","explorar","segmentos","arbol","logistica","simulador","perfiles","evaluacion",
           "recomendaciones","exportar","metodologia","acerca"]
WIDTHS = [1920,1366,1024,768,390]
SNAPSHOT_PAGES = ["inicio","perfiles","evaluacion","metodologia","recomendaciones","acerca","simulador"]
CONFIGURATION = {"EDU_SERVE_FRONTEND":"1","EDU_CORS_ORIGINS":"","EDU_MAX_CSV_BYTES":"5000000","EDU_MAX_CSV_ROWS":"10000"}


def hash_payload(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


def runtime_files():
    files = {
        SOURCE, ROOT/"LogoTipo_EduAnalytics.webp", ROOT/"requirements.txt", ROOT/"requirements-lock.txt",
        ROOT/"docs/DICCIONARIO_DATOS.md", ROOT/".env.example",
        PREP/"manifest.json", PREP/"validation.csv", PREP/"preprocesamiento.py",
        MODELING/"manifest.json", SECOND/"manifiesto.json", SECOND/"comparaciones/metricas_globales.csv",
        FIRST/"manifiesto.json", FIRST/"comparaciones/comparacion_modelos.csv", FIRST/"comparaciones/calibracion.csv",
        ROOT/"tools/evidencia_despliegue.py", ROOT/"tools/probar_navegador_despliegue.py",
        ROOT/"tools/verificar_integridad.py", ROOT/"tools/verificar_despliegue.py",
    }
    files.update(SOURCES.values())
    for folder in [
        ROOT/"app", ROOT/"deployment", ROOT/"scripts", ROOT/"tests", FIRST/"kmeans", FIRST/"interpretabilidad",
        FIRST/"confirmacion", ROOT/"wrangler/05_EVALUACION/scripts",
    ]:
        files.update(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    files.update(ROOT / row["source"] for row in history())
    return sorted(files)


def identity():
    files = {p.relative_to(ROOT).as_posix():digest(p) for p in runtime_files()}
    config = {key:os.environ.get(key, default) for key, default in CONFIGURATION.items()}
    versions = {name:metadata.version(name) for name in (
        "numpy","pandas","scikit-learn","joblib","fastapi","starlette","uvicorn","pydantic","plotly","playwright","httpx","pytest"
    )}
    versions["python"] = sys.version.split()[0]
    payload = {"files":files,"configuration_sha256":hash_payload(config),"versions":versions}
    return {**payload,"identity":hash_payload(payload)}


def git_context():
    revision = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    status = subprocess.check_output(["git","status","--porcelain=v1","-uall"],cwd=ROOT)
    return {"revision":revision,"dirty":bool(status),"changed_entries":len(status.splitlines()),
            "porcelain_sha256":hashlib.sha256(status).hexdigest()}


def validate_browser(report, folder, current):
    if report.get("status") != "pass" or report.get("build") != current:
        raise ValueError("Evidencia de navegador inexistente, fallida o desactualizada.")
    if (report.get("viewports") != WIDTHS or report.get("modules") != MODULES
            or report.get("static_modules") != SNAPSHOT_PAGES or not report.get("browser_version")
            or not report.get("timestamp") or not report.get("git",{}).get("revision")
            or report.get("external_requests") != [] or report.get("console_errors") != []
            or report.get("responsive") != {str(width): MODULES for width in WIDTHS}):
        raise ValueError("La evidencia de navegador no cubre los recorridos requeridos.")
    if not report.get("captures"):
        raise ValueError("La evidencia no contiene capturas.")
    for name, expected in report["captures"].items():
        if Path(name).name != name:
            raise ValueError("Ruta de captura inválida.")
        require_hash(folder / name, expected)
