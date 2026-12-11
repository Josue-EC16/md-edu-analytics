"""Analítica descriptiva e inferencia con los artefactos congelados."""
import math
from functools import lru_cache

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field
from sklearn.metrics import fbeta_score
from sklearn.tree import export_text

from .repository import CLASS_ORDER, FIRST, MODELING, ROOT, SECOND, TARGET, Repository, read_json, records, table, verified

repo = Repository()
HOURS = ["Weekly_GenAI_Hours", "Perceived_AI_Dependency", "Traditional_Study_Hours"]
GROUPS = ["Major_Category", "Year_of_Study", "Primary_Use_Case"]
FILTERS = {TARGET, *GROUPS, "Institutional_Policy", "Prompt_Engineering_Skill",
           "Weekly_GenAI_Hours", "Perceived_AI_Dependency", "Anxiety_Level_During_Exams",
           "Traditional_Study_Hours", "Tool_Diversity"}
NOTICE = "Modelo experimental. No aprobado para decisiones predictivas institucionales."
TARGET_FILTER_NOTE = "La proporción del subconjunto está condicionada por las etiquetas elegidas. Esta comparación no genera una recomendación de concentración."


class Filter(BaseModel):
    model_config = ConfigDict(extra="forbid")
    categories: dict[str, list[str]] = Field(default_factory=dict)
    ranges: dict[str, tuple[float, float]] = Field(default_factory=dict)


def schema_map():
    return {item["name"]: item for item in repo.schema}


def summarize(frame):
    size = len(frame)
    classes = [{"label": c, "count": int(frame[TARGET].eq(c).sum())} for c in CLASS_ORDER]
    for row in classes:
        row["percent"] = 100 * row["count"] / size if size else None
    return {"n": size, "kpi": classes[2]["percent"], "classes": classes,
            "stats": {c: {"mean": float(frame[c].mean()), "median": float(frame[c].median())} for c in HOURS} if size else {}}


@lru_cache
def dashboard():
    frame = repo.data
    result = summarize(frame)
    result.update(variables=len(frame.columns), clusters=3,
                  groups={c: frame[c].value_counts().to_dict() for c in GROUPS},
                  by_risk={c: {label: float(frame.loc[frame[TARGET].eq(label), c].mean()) for label in CLASS_ORDER} for c in HOURS})
    return result


def filtered(filters):
    frame = repo.data
    mask = np.ones(len(frame), dtype=bool)
    schema = schema_map()
    for key, values in filters.categories.items():
        if key not in FILTERS or "categories" not in schema[key] or set(values) - set(schema[key]["categories"]):
            raise ValueError(f"Filtro categórico inválido: {key}")
        if values:
            mask &= frame[key].isin(values)
    for key, (low, high) in filters.ranges.items():
        if key not in FILTERS or "min" not in schema[key] or not math.isfinite(low) or not math.isfinite(high) or low > high:
            raise ValueError(f"Intervalo inválido: {key}")
        mask &= frame[key].between(low, high)
    return frame.loc[mask]


def segmented(filters):
    frame = filtered(filters)
    labels = set(filters.categories.get(TARGET, []))
    conditioned = bool(labels) and labels != set(CLASS_ORDER)
    return {**summarize(frame), "global_kpi": dashboard()["kpi"], "filters": filters.model_dump(),
            "groups": {c: frame[c].value_counts().to_dict() for c in GROUPS}, "small": 0 < len(frame) < 30,
            "target_conditioned": conditioned, "comparison_note": TARGET_FILTER_NOTE if conditioned else None}


def explore(x, y, chart, filters):
    allowed = set(repo.data.columns) - {"Student_ID"}
    if x not in allowed or (y is not None and y not in allowed):
        raise ValueError("Selecciona variables del diccionario analítico.")
    frame = filtered(filters)
    selection = list(dict.fromkeys([x] + ([y] if y else [])))
    sample = frame[selection].sample(min(2000, len(frame)), random_state=42)
    stats = {}
    schema = schema_map()
    for c in selection if len(frame) else []:
        col = frame[c]
        if schema[c]["kind"] in {"integer", "number"}:
            lo, hi = col.quantile([.25, .75])
            iqr = hi - lo
            stats[c] = {"media": float(col.mean()), "mediana": float(col.median()), "DE": float(col.std()),
                        "Q1": float(lo), "Q3": float(hi), "límite_IQR_inferior": float(lo - 1.5 * iqr),
                        "límite_IQR_superior": float(hi + 1.5 * iqr),
                        "extremos_IQR": int(((col < lo - 1.5 * iqr) | (col > hi + 1.5 * iqr)).sum())}
        else:
            stats[c] = {str(k): int(v) for k, v in col.value_counts().items()}
    numeric = [item["name"] for item in repo.schema if item["predictor"] and item["kind"] in {"number", "integer"}]
    contingency = records(frame.groupby(selection, dropna=False).size().rename("n").reset_index()) if all("categories" in schema[c] for c in selection) else []
    return {"sample": records(sample), "n": len(frame), "statistics": stats, "contingency": contingency,
            "correlations": json_corr(frame[numeric], filters) if chart == "heatmap" else None}


def json_corr(frame, filters):
    corr = frame.corr(method="spearman")
    return {
        "names":list(corr), "values":[[float(v) if np.isfinite(v) else None for v in row] for row in corr.to_numpy()],
        "method":"Spearman", "n":len(frame), "unit":"Un registro por estudiante representado en el CSV.",
        "filters":filters.model_dump(), "scale":[-1,1],
        "limitation":"Resume asociación monótona. Un grupo pequeño o una variable constante limita la lectura. La asociación no demuestra causalidad.",
        "source":"CSV original verificado · EduAnalytics",
    }


@lru_cache
def clusters():
    folder = FIRST / "kmeans"
    profile = table(verified(folder / "perfiles_clusters.csv"))
    counts = table(verified(folder / "distribucion_riesgo.csv"))
    names = {0: "Menor uso de IA y menor estudio tradicional", 1: "Mayor uso de IA", 2: "Mayor estudio tradicional y retención"}
    profile = profile.merge(counts, on="Cluster")
    profile["name"] = profile.Cluster.map(names)
    profile["ratio_global"] = profile.percent_high_within / dashboard()["kpi"]
    return {"profiles": records(profile), "centroids": records(table(verified(folder / "centroides.csv"))),
            "evaluation": read_json(verified(folder / "evaluacion.json"))}


def classifier(key):
    model = repo.models.get(key)
    if model is None or isinstance(model, str):
        raise LookupError(f"Artefacto no disponible para {key}.")
    return model


def predict_rows(rows):
    frame = pd.DataFrame(rows, columns=repo.predictors)
    output = [{} for _ in rows]
    for key in ("tree", "logistic"):
        try:
            model = classifier(key)
        except LookupError:
            for item in output:
                item[key] = {"available": False}
            continue
        probabilities = model.predict_proba(frame)
        decisions = model.predict(frame)
        for i, item in enumerate(output):
            item[key] = {"available": True, "label": str(decisions[i]), "threshold": model.threshold,
                         "estimates": dict(zip(CLASS_ORDER, probabilities[i].tolist()))}
        if key == "tree" and len(frame) == 1:
            prep = model.pipeline.named_steps["preprocesamiento"]
            clf = model.pipeline.named_steps["clasificador"]
            transformed = prep.transform(frame)
            output[0][key]["path"] = clf.decision_path(transformed).indices.tolist()
            output[0][key]["leaf"] = int(clf.apply(transformed)[0])
    for item in output:
        a, b = item["tree"], item["logistic"]
        item["agreement"] = a["label"] == b["label"] if a["available"] and b["available"] else None
    return output


def validate_row(row, csv=False):
    schema = schema_map()
    if set(row) != set(repo.predictors):
        raise ValueError("Se requieren exactamente los 14 predictores de la plantilla.")
    bounds = {"Pre_Semester_GPA": (0, 4), "Post_Semester_GPA": (0, 4), "Skill_Retention_Score": (0, 100),
              "Perceived_AI_Dependency": (1, 10), "Anxiety_Level_During_Exams": (1, 10), "Tool_Diversity": (1, math.inf),
              "Weekly_GenAI_Hours": (0, 168), "Traditional_Study_Hours": (0, 168)}
    result, warnings = {}, []
    for key in repo.predictors:
        field, value = schema[key], row[key]
        kind = field["kind"]
        if kind in {"number", "integer"}:
            if isinstance(value, bool) or (not csv and not isinstance(value, (int, float))):
                raise ValueError(f"{field['label']}: se espera un número.")
            try:
                value = float(value)
            except (ValueError, TypeError, OverflowError):
                raise ValueError(f"{field['label']}: número inválido.") from None
            low, high = bounds[key]
            if not math.isfinite(value) or not low <= value <= high or (kind == "integer" and not value.is_integer()):
                raise ValueError(f"{field['label']}: valor fuera del dominio.")
            if not field["min"] <= value <= field["max"]:
                warnings.append(f"{field['label']}: fuera del rango observado.")
            value = int(value) if kind == "integer" else value
        elif kind == "boolean":
            if csv and isinstance(value, str) and value.strip().lower() in {"true", "false"}:
                value = value.strip().lower() == "true"
            if not isinstance(value, bool):
                raise ValueError(f"{field['label']}: usa true o false.")
        elif not isinstance(value, str) or value not in field["categories"]:
            raise ValueError(f"{field['label']}: categoría fuera del catálogo.")
        result[key] = value
    return result, warnings


@lru_cache
def model_details(key):
    family = {"tree": "arbol", "logistic": "logistica"}[key]
    evaluate = read_json(verified(FIRST / "confirmacion/resultados.json"))["principal"][family]
    metrics = evaluate["metrics"]
    saved = table(verified(FIRST / f"confirmacion/principal_{family}_predicciones.csv"))
    metrics["high"]["f2"] = float(fbeta_score(saved.actual.eq("High"), saved.predicted.eq("High"), beta=2))
    imp = table(verified(FIRST / "interpretabilidad/importancia_variables.csv"))
    result = {"model": key, "available": not isinstance(repo.models[key], str), "experiment": FIRST.name,
              "protocol": "Confirmación interna histórica · 7.500 registros", "notice": NOTICE,
              "metrics": metrics, "settings": evaluate["settings"], "importance": records(imp[imp.family.eq(family)])}
    if key == "logistic":
        result["coefficients"] = records(table(verified(FIRST / "interpretabilidad/coeficientes_logistica.csv")))
        calibration = table(verified(FIRST / "comparaciones/calibracion.csv"))
        result["calibration"] = records(calibration[calibration.dataset.astype(str).str.contains("logistica")])
    if key == "tree" and result["available"]:
        pipe = classifier(key).pipeline
        clf = pipe.named_steps["clasificador"]
        names = pipe.named_steps["preprocesamiento"].get_feature_names_out().tolist()
        tree = clf.tree_
        result["nodes"] = [{"id": i, "left": int(tree.children_left[i]), "right": int(tree.children_right[i]),
                            "feature": names[tree.feature[i]] if tree.feature[i] >= 0 else None,
                            "threshold": float(tree.threshold[i]), "n": int(tree.n_node_samples[i]),
                            "impurity": float(tree.impurity[i]), "distribution": dict(zip(clf.classes_, tree.value[i, 0].tolist()))}
                           for i in range(tree.node_count)]
        result["depth"] = clf.get_depth()
        result["rules"] = export_text(clf, feature_names=names, max_depth=clf.get_depth())
    return result


@lru_cache
def history():
    a = table(verified(FIRST / "comparaciones/comparacion_modelos.csv"))
    b = table(verified(SECOND / "comparaciones/metricas_globales.csv"))
    result = []
    for dataset, folder in ((a, FIRST), (b, SECOND)):
        for row in records(dataset):
            protocol = row["protocol"]
            scenario, family = row["scenario"], row["family"]
            f4 = protocol.startswith("Fase4_")
            if protocol == "Fase4_prueba_historica_solo_diagnostico":
                predictions = MODELING / "final/predicciones_prueba.csv"
            elif f4:
                experiment_scenario = "principal" if scenario == "principal" else "reducido"
                predictions = MODELING / experiment_scenario / family / "predicciones_validacion.csv"
            elif folder == FIRST and protocol == "confirmacion_interna":
                predictions = FIRST / "confirmacion" / f"{scenario}_{family}_predicciones.csv"
            elif protocol == "exterior_OOF":
                predictions = folder / scenario / f"{family}_predicciones_exteriores.csv"
            else:
                predictions = SECOND / scenario / "confirmacion/evaluados" / f"{family}_predicciones.csv"
            row["n"] = sum(row[f"{key}_high"] for key in ("tp", "tn", "fp", "fn"))
            row["experiment"] = MODELING.name if f4 else folder.name
            row["stage"] = "Fase 4" if f4 else "Fase 5 · Iteración 1" if folder == FIRST else "Fase 5 · Iteración 2"
            row["source"] = predictions.relative_to(ROOT).as_posix()
            row["evidence_type"] = "Resultado histórico" if f4 else "Evaluación interna"
            if row.get("f2_high") is None:
                saved = table(verified(predictions))
                if len(saved) != row["n"]:
                    raise ValueError("El conteo histórico difiere de las predicciones.")
                row["f2_high"] = float(fbeta_score(saved.actual.eq("High"), saved.predicted.eq("High"),
                                                  beta=2, zero_division=0))
                row["f2_origin"] = "Recalculado retrospectivamente"
            else:
                row["f2_origin"] = "Registrado en el protocolo"
            result.append(row)
    return result


def recommendations(summary):
    common = {"source": "CSV y perfiles verificados · Fases 2 a 5", "limit": "Asociaciones retrospectivas del dataset. Uso educativo agregado."}
    result = [dict(common, id="literacy", name="Formación en uso responsable",
                   condition="Hallazgo global de uso semanal por etiqueta", evidence=dashboard()["by_risk"][HOURS[0]],
                   recommendation="Proponer actividades de verificación de respuestas y reflexión sobre autonomía académica."),
              dict(common, id="research", name="Validación con nuevos datos", condition="Confirmación externa pendiente",
                   evidence="La fórmula de la etiqueta y el origen sintético siguen sin confirmarse.",
                   recommendation="Investigar hábitos de estudio con una nueva cohorte y una definición de etiqueta documentada.")]
    if summary.get("target_conditioned"):
        result.append(dict(common, id="conditioned", name="Proporción condicionada por la etiqueta",
                           condition="El filtro restringe las etiquetas observadas.",
                           evidence={"n": summary["n"], "kpi_subset": summary["kpi"], "kpi_global": dashboard()["kpi"]},
                           recommendation=TARGET_FILTER_NOTE))
    elif summary["n"] >= 30 and summary["kpi"] > dashboard()["kpi"]:
        result.append(dict(common, id="segment", name="Examinar los hábitos del grupo",
                           condition="Al menos 30 registros y proporción High mayor que la línea base",
                           evidence={"n": summary["n"], "kpi_subset": summary["kpi"], "kpi_global": dashboard()["kpi"]},
                           recommendation="Comparar hábitos de uso y estudio del grupo para orientar formación general."))
    return result
