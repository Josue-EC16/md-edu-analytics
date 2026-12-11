"""Verifica datos, artefactos y referencias históricas sin ajustes ni escrituras."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.repository import CLASS_ORDER, FIRST, PHASE, PREP, SECOND, SOURCE, TARGET, digest, read_json, table

F3_REVISION = "e7d0cf0a"
KMEANS_REVISION = "fa714b73"
F4 = ROOT / "wrangler/04_MODELADO/artefactos/3db94eb69df3c875"
ARCHIVE = ROOT / "wrangler/06_DESPLIEGUE/historico"
DOCUMENT = "docs/INFORMACION_GENERAL_PROYECTO_EDUANALYTICS.md"
CLASS_COUNTS = dict(zip(CLASS_ORDER, [16369, 21144, 12487]))


def require_hash(path, expected):
    if not path.is_file() or digest(path) != expected:
        raise ValueError(f"Huella incorrecta: {path}")


def history_blob(revision, name):
    return subprocess.check_output(["git", "show", f"{revision}:{name}"], cwd=ROOT)


def verify_f3_context():
    manifest = read_json(PREP / "manifest.json")
    historical_manifest = history_blob(F3_REVISION, (PREP / "manifest.json").relative_to(ROOT).as_posix())
    if historical_manifest != (PREP / "manifest.json").read_bytes():
        raise ValueError("El manifiesto de Fase 3 difiere del registrado en Git.")
    sources = {}
    for name, expected in manifest["references"].items():
        if hashlib.sha256(history_blob(F3_REVISION, name)).hexdigest() != expected:
            raise ValueError(f"Referencia histórica incompatible: {name}")
        sources[name] = expected
    return {"revision": F3_REVISION, "references": sources}


def verify_experiments():
    snapshots = read_json(PHASE / "historico/4eed4b60785c35d4/indice.json")["snapshots"]
    summary = {}
    for folder, name in ((F4, "manifest.json"), (FIRST, "manifiesto.json"), (SECOND, "manifiesto.json")):
        manifest = folder / name
        entries = read_json(manifest)["artifacts"]
        used = {}
        for rel, record in entries.items():
            expected = record["sha256"]
            live = ROOT / rel
            if live.is_file() and digest(live) == expected:
                continue
            # Solo las referencias documentales identificadas pueden resolverse en otro corte.
            alternate = None
            if rel in snapshots:
                alternate = ROOT / snapshots[rel]["snapshot"]
            if folder == SECOND and rel in {"README.md", DOCUMENT}:
                alternate = ARCHIVE / folder.name / rel
            if alternate is None:
                raise ValueError(f"Artefacto incompatible ({folder.name}): {rel}")
            require_hash(alternate, expected)
            used[rel] = alternate.relative_to(ROOT).as_posix()
        summary[folder.name] = {"entries": len(entries), "manifest_sha256": digest(manifest), "snapshots": used}
    name = "edu_analitycs_clusterizacion_kmeans.ipynb"
    recorded = read_json(FIRST / "kmeans/evaluacion.json")["source_notebook_sha256"]
    if hashlib.sha256(history_blob(KMEANS_REVISION, name)).hexdigest() != recorded:
        raise ValueError("El notebook de origen histórico de K-means no coincide.")
    return summary


def verify_data():
    manifest = read_json(PREP / "manifest.json")
    require_hash(SOURCE, manifest["input"]["sha256"])
    require_hash(ROOT / "ENTREGABLES" / SOURCE.name, manifest["input"]["sha256"])
    for name, record in manifest["artifacts"].items():
        require_hash(PREP / name, record["sha256"])
        assert (PREP / name).stat().st_size == record["bytes"], name
    frame = table(SOURCE)
    assert frame.shape == (50000, 16) and frame.Student_ID.is_unique
    assert not frame.isna().any().any() and not frame.duplicated().any()
    assert frame[TARGET].value_counts().to_dict() == CLASS_COUNTS
    predictors = manifest["schema"]["predictors"]
    assert len(predictors) == 14 and set(predictors) == set(frame) - {TARGET, "Student_ID"}
    assert manifest["split"]["seed"] == 42
    assert not manifest["preprocessing"]["learned_parameters_exported"]
    sizes = {"train":35000, "validation":7500, "test":7500}
    parts = {name: table(PREP / f"{name}.csv") for name in sizes}
    spec = spec_from_file_location("preparacion_verificada", PREP/"preprocesamiento.py")
    prep = module_from_spec(spec)
    spec.loader.exec_module(prep)
    assert prep.PREDICTORES == predictors
    for name, part in parts.items():
        assert len(part) == sizes[name], name
        expected_members = manifest["split"]["membership_sha256"][name]
        assert prep.huella_pertenencia(part) == expected_members, name
    merged = pd.concat(parts.values(), ignore_index=True).sort_values("_row_id")
    assert merged._row_id.tolist() == list(range(len(frame))) and merged.Student_ID.is_unique
    pd.testing.assert_frame_equal(merged[frame.columns].reset_index(drop=True), frame, check_exact=True)
    key = {
        "Horas de IA por semana":"Weekly_GenAI_Hours",
        "Dependencia percibida de IA":"Perceived_AI_Dependency",
        "Ansiedad durante exámenes":"Anxiety_Level_During_Exams",
        "Horas de estudio tradicional":"Traditional_Study_Hours",
        "GPA final":"Post_Semester_GPA",
        "Retención de habilidades":"Skill_Retention_Score",
    }
    section = re.search(r"^## 18\..*?(?=^## 19\.)", (ROOT / DOCUMENT).read_text(encoding="utf-8"), re.M | re.S)[0]
    means = frame.groupby(TARGET)[list(key.values())].mean()
    counted = 0
    for row in [x.strip("|").split("|") for x in section.splitlines() if x.startswith("|")]:
        labels = [item.strip() for item in row]
        if labels[0] in key:
            assert len(labels) == 4
            for level, number in zip(CLASS_ORDER, labels[1:]):
                assert round(means.loc[level, key[labels[0]]], 2) == float(number.replace(",", "."))
                counted += 1
    assert counted == 18
    return {"rows":len(frame), "columns":len(frame.columns), "sha256":manifest["input"]["sha256"],
            "classes":CLASS_COUNTS, "kpi":100 * CLASS_COUNTS["High"] / len(frame), "nulos":0,
            "duplicados":0, "identificadores_unicos":len(frame), "reference_means":counted,
            "high_mean_ai":float(means.loc["High","Weekly_GenAI_Hours"]),
            "partitions":sizes, "membership":manifest["split"]["membership_sha256"], "overlap":0,
            "predictors":predictors}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["historico", "vigente"])
    mode = parser.parse_args().mode
    results = {"historico_fase3":verify_f3_context(), "experimentos":verify_experiments()}
    if mode == "vigente":
        results["datos"] = verify_data()
    print(json.dumps(results, ensure_ascii=False, indent=2))
