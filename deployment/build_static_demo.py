"""Genera una demostración con agregados, recursos locales y rutas relativas."""
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def build(output):
    from app.main import WEB, project, quality
    from app.methodology import SOURCES, methodology
    from app import services as s
    from plotly.offline import get_plotlyjs

    output = output.resolve()
    if output.exists() and any(output.iterdir()):
        raise ValueError("Usa un directorio de salida vacío para evitar reemplazar archivos.")
    ui = output / "ui"
    ui.mkdir(parents=True, exist_ok=True)
    for f in ("app.js", "style.css", "assets/brand.webp"):
        target = ui / f
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(WEB / f, target)
    shutil.copyfile(WEB / "index.html", output / "index.html")
    (ui / "config.js").write_text('window.EDU_CONFIG = {apiBase:null,snapshot:"./snapshot.json"};\n', encoding="utf-8")
    vendor = output / "vendor"
    vendor.mkdir(exist_ok=True)
    (vendor / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")
    sources = output / "fuentes"
    sources.mkdir()
    for name, path in SOURCES.items():
        shutil.copyfile(path, sources / name)
    models = [s.model_details(key) for key in ("tree", "logistic")]
    data = {
        "dashboard": s.dashboard(), "dataset/schema": s.repo.schema, "dataset/quality": quality(),
        "dataset/options": [x for x in s.repo.schema if x["name"] in s.FILTERS], "clusters": s.clusters(),
        "evaluation": {"models": models}, "evaluation/history": s.history(),
        "models/tree": models[0], "models/logistic": models[1],
        "recommendations": s.recommendations(s.dashboard()), "methodology": methodology(), "project": project()
    }
    (output / "snapshot.json").write_text(json.dumps(data, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / ".cache/eduanalytics-static")
    print(build(parser.parse_args().output))
