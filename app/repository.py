"""Entradas autorizadas de la aplicación local."""
import hashlib
import json
import sys
from functools import cached_property
from pathlib import Path

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PHASE = ROOT / "wrangler/05_EVALUACION"
FIRST = PHASE / "artefactos/4eed4b60785c35d4"
SECOND = PHASE / "artefactos/ac56acd954f89171"
MODELING = ROOT / "wrangler/04_MODELADO/artefactos/3db94eb69df3c875"
PREP = ROOT / "wrangler/03_PREPARACION_DATOS/artefactos"
SOURCE = ROOT / "dataset/ai_student_impact_dataset (1).csv"
CLASS_ORDER = ["Low", "Medium", "High"]
TARGET = "Burnout_Risk_Level"


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else _digest(source)


def _digest(source):
    result = hashlib.sha256()
    for block in iter(lambda: source.read(1024 * 1024), b""):
        result.update(block)
    return result.hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def table(path):
    return pd.read_csv(path, sep=";", float_precision="round_trip")


def records(frame):
    return json.loads(frame.to_json(orient="records", double_precision=15))


def verified(path):
    if path.is_relative_to(MODELING):
        manifest = MODELING / "manifest.json"
    else:
        folder = SECOND if path.is_relative_to(SECOND) else FIRST
        manifest = folder / "manifiesto.json"
    expected = read_json(manifest)["artifacts"][path.relative_to(ROOT).as_posix()]["sha256"]
    if digest(path) != expected:
        raise ValueError(f"Huella incompatible: {path.name}")
    return path


class Repository:
    @cached_property
    def data(self):
        if digest(SOURCE) != read_json(PREP / "manifest.json")["input"]["sha256"]:
            raise ValueError("Huella del dataset incompatible")
        return table(SOURCE)

    @cached_property
    def schema(self):
        frame = self.data
        lines = (ROOT / "docs/DICCIONARIO_DATOS.md").read_text(encoding="utf-8").splitlines()
        docs = {}
        for line in lines:
            if line.startswith("| `"):
                parts = [v.strip() for v in line.strip("|").split("|")]
                docs.setdefault(parts[0].strip("`"), parts[2] if len(parts) >= 5 else "")
        labels = ["Identificador", "Área académica", "Año de estudios", "GPA inicial", "Uso semanal de IA",
                  "Finalidad de IA", "Habilidad con prompts", "Diversidad de herramientas", "Suscripción pagada",
                  "Estudio tradicional", "Dependencia percibida", "Política institucional", "Ansiedad en exámenes",
                  "GPA final", "Retención de habilidades", "Nivel de riesgo"]
        result = []
        for name, label in zip(frame.columns, labels):
            values = frame[name]
            dtype = ("boolean" if pd.api.types.is_bool_dtype(values) else "integer" if pd.api.types.is_integer_dtype(values)
                     else "number" if pd.api.types.is_numeric_dtype(values) else "category")
            item = {"name": name, "label": label, "kind": dtype, "description": docs.get(name, ""),
                    "predictor": name not in {"Student_ID", TARGET},
                    "unit": "h/semana" if "Hours" in name else "GPA" if "GPA" in name else "puntos" if name in {"Perceived_AI_Dependency", "Anxiety_Level_During_Exams", "Skill_Retention_Score"} else ""}
            if dtype in {"integer", "number"}:
                item.update(min=float(values.min()), max=float(values.max()))
            else:
                item["categories"] = values.sort_values().unique().tolist()
            result.append(item)
        return result

    @cached_property
    def predictors(self):
        return read_json(PREP / "manifest.json")["schema"]["predictors"]

    @cached_property
    def models(self):
        import sklearn

        output = {}
        for key, family, threshold in [("tree", "arbol", None), ("logistic", "logistica", .55)]:
            try:
                if sklearn.__version__ != "1.7.2" or sys.version_info[:3] != (3, 10, 6):
                    raise ValueError("Se requiere Python 3.10.6 y scikit-learn 1.7.2")
                sys.path.insert(0, str(PHASE)) if str(PHASE) not in sys.path else None
                model = joblib.load(verified(FIRST / "confirmacion" / f"principal_{family}.joblib"))
                if list(model.feature_names_in_) != self.predictors or list(model.classes_) != CLASS_ORDER or model.threshold != threshold:
                    raise ValueError("Contrato del modelo incompatible")
                output[key] = model
            except (OSError, ValueError, ImportError, AttributeError, EOFError, KeyError) as exc:
                output[key] = str(exc)
        return output

    @cached_property
    def examples(self):
        frame = table(PREP / "validation.csv")
        expected = read_json(PREP / "manifest.json")["artifacts"]["validation.csv"]["sha256"]
        if digest(PREP / "validation.csv") != expected:
            raise ValueError("Validación histórica alterada")
        return frame.groupby(TARGET, sort=False).head(2)[self.predictors + [TARGET]].reset_index(drop=True)
