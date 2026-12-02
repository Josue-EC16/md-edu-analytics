"""Relato de CRISP-DM y catálogo cerrado de fuentes canónicas."""
from pathlib import Path

from .repository import ROOT

PHASES = [
    {
        "name":"Entendimiento del negocio", "question":"¿Qué hábitos ayudan a reconocer perfiles en los datos?",
        "objective":"Estudiar asociaciones entre uso de IA, hábitos académicos y etiquetas de burnout.",
        "work":"Precisamos problema, población y alcance retrospectivo.", "method":"Contamos High sobre todos los registros y definimos qué puede medirse.",
        "result":"24,974 % de etiquetas High en la línea base. El criterio de esta fase fue documentar alcance y KPI reproducible.",
        "decision":"Interpretar High como etiqueta observada y preservar el indicador descriptivo.",
        "handoff":"Estas definiciones guiaron la revisión de integridad y asociaciones.",
        "sources":{"01-negocio.ipynb":"wrangler/01_ENTENDIMIENTO_NEGOCIO/01_entendimiento_negocio.ipynb"},
    },
    {
        "name":"Comprensión de los datos", "question":"¿Qué muestran los registros?",
        "objective":"Conocer el dataset y sus límites antes de ajustar modelos.",
        "work":"Verificamos categorías, calidad y hábitos por etiqueta.", "method":"Aplicamos estadística descriptiva, IQR y asociaciones exploratorias según la escala.",
        "result":"50.000 registros, 16 variables, cero nulos y duplicados completos. High promedia más horas de IA que Low. Las horas se asocian con la dependencia percibida.",
        "decision":"Conservar extremos plausibles y limitar la interpretación a asociaciones.",
        "handoff":"La calidad observada y la temporalidad definieron las transformaciones y los dos escenarios.",
        "sources":{"02-datos.ipynb":"wrangler/02_COMPRENSION_DATOS/02_comprension_datos_eda.ipynb",
                   "procedencia.md":"docs/PROCEDENCIA_DATASET.md"},
    },
    {
        "name":"Preparación de los datos", "question":"¿Cómo comparamos modelos en las mismas condiciones?",
        "objective":"Congelar particiones y prevenir fugas.",
        "work":"Excluimos identificadores y etiqueta de los predictores. Definimos 14 variables principales y 12 en sensibilidad.",
        "method":"Estratificamos con semilla 42. Ajustamos one-hot y escalado dentro del entrenamiento o del pliegue correspondiente.",
        "result":"70 % entrenamiento, 15 % validación y 15 % prueba histórica. Sin cruces por identificador.",
        "decision":"Mantener orden, pertenencia y preprocesamiento reproducible.",
        "handoff":"Los mismos datos y pliegues permitieron comparar candidatos.",
        "sources":{"03-preparacion.ipynb":"wrangler/03_PREPARACION_DATOS/03_preparacion_datos.ipynb"},
    },
    {
        "name":"Modelado", "question":"¿Qué patrones aprenden los algoritmos?",
        "objective":"Comparar clasificadores con un escenario y una línea base comunes.",
        "work":"Comparamos Dummy, árbol, logística y Random Forest. K-means se desarrolló como apoyo descriptivo.",
        "method":"Comparamos Macro F1 en validación e inspeccionamos una prueba interna reservada para el modelo elegido.",
        "result":"La logística C=100 quedó primera en validación. En la prueba interna omitió 1.025 High.",
        "decision":"Investigar en Evaluación las pérdidas al detectar High.",
        "handoff":"Los falsos negativos motivaron dos regresos a Modelado.",
        "sources":{"04-modelado.md":"wrangler/04_MODELADO/INFORME_FASE4_MODELADO.md"},
    },
    {
        "name":"Evaluación", "question":"¿Qué se gana y qué se pierde al detectar más High?",
        "objective":"Evaluar si más cobertura de High conserva la precisión y el desempeño global.",
        "work":"Ajustamos ponderaciones y umbrales en dos iteraciones y registramos los dictámenes.",
        "method":"Usamos evaluación exterior OOF y confirmación interna fija. La segunda iteración incorporó F2 High y margen de Macro F1 de 0,005.",
        "result":"En confirmación, el árbol de la segunda iteración perdió más Macro F1 que lo permitido y la logística quedó debajo de 60 % de Precision High.",
        "decision":"Mantener ambos clasificadores experimentales y K-means como apoyo descriptivo con restricciones.",
        "handoff":"Seleccionar artefactos existentes para explicar resultados en la demostración.",
        "sources":{"05-evaluacion.md":"wrangler/05_EVALUACION/INFORME_FINAL_FASE_5.md"},
    },
    {
        "name":"Despliegue", "question":"¿Cómo puede el equipo explorar y explicar los hallazgos?",
        "objective":"Poner la evidencia al alcance del público académico.",
        "work":"Integramos 12 módulos, reportes y una demo estática. El árbol y la logística conservan el dictamen experimental.",
        "method":"FastAPI consulta el CSV y artefactos congelados. Se verifican integridad, inferencia y recorridos de navegador.",
        "result":"Aplicación operativa en localhost y demo estática sin simulación.",
        "decision":"Usar los módulos para estudio y demostración. Mantener seguimiento del entorno y los artefactos.",
        "handoff":"Una cohorte nueva permitiría volver a Comprensión de los datos y evaluar generalización.",
        "sources":{"06-despliegue.md":"wrangler/06_DESPLIEGUE/INFORME_FINAL_PROYECTO.md",
                   "pruebas.md":"wrangler/06_DESPLIEGUE/INFORME_PRUEBAS.md",
                   "mantenimiento.md":"wrangler/06_DESPLIEGUE/PLAN_MANTENIMIENTO.md"},
    },
]

SOURCES = {name: ROOT / path for phase in PHASES for name, path in phase["sources"].items()}


def methodology():
    return [{**phase, "sources":[{"url":f"./fuentes/{name}", "label":Path(path).stem}
                                 for name, path in phase["sources"].items()]} for phase in PHASES]
