"""Carga los datos y elige qué documentos y FAQ entran en cada pregunta."""

import json
import re
import unicodedata

from config import (
    DATA_DIR,
    DEPARTAMENTOS_COMUNES,
    MAX_DOCS,
    MAX_FAQ,
    PALABRAS_DE_HOY,
    PALABRAS_VACIAS,
    PUNTOS_CUERPO,
    PUNTOS_ETIQUETA,
    PUNTOS_TITULO,
    SINONIMOS,
    TEMAS_POR_DIA,
)


def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


def palabras(texto: str) -> set[str]:
    """Palabras del texto en minúsculas, sin tildes y sin repetir."""
    # Con NFD separo cada letra de su tilde («é» pasa a ser «e» + tilde) y así puedo quitarla
    separado = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(c for c in separado if not unicodedata.combining(c))
    # Comparo palabras completas: si buscara trozos, «trabajar» contendría «baja»
    return set(re.findall(r"[a-z0-9]+", sin_tildes))


def nombres_empleados() -> set[str]:
    """Nombres y apellidos de los empleados y de sus managers."""
    nombres = set()
    for emp in _cargar("empleados_demo.json"):
        nombres |= palabras(emp["nombre"] + " " + emp["manager"])
    return nombres


def _palabras_clave(texto: str) -> set[str]:
    """Palabras del texto que ayudan a saber de qué trata, con sus sinónimos."""
    claves = palabras(texto) - PALABRAS_VACIAS
    # Recorro una copia, porque Python no deja añadir palabras a un conjunto mientras lo recorro
    for palabra in list(claves):
        claves |= palabras(SINONIMOS.get(palabra, ""))
    return claves


def _puntos(claves: set[str], ficha: dict) -> int:
    """Puntos de un documento o una FAQ según las palabras que comparte con la pregunta."""
    # Los documentos y las FAQ llaman distinto a sus campos: pruebo uno y, si no está, el otro
    etiquetas = palabras(" ".join(ficha["tags"]))
    titulo = palabras(ficha.get("titulo") or ficha["pregunta"])
    cuerpo = palabras(ficha.get("cuerpo") or ficha["respuesta_corta"])
    # Con & me quedo con las palabras que están en los dos conjuntos
    return (
        PUNTOS_ETIQUETA * len(claves & etiquetas)
        + PUNTOS_TITULO * len(claves & titulo)
        + PUNTOS_CUERPO * len(claves & cuerpo)
    )


def _docs_visibles(empleado: dict) -> list[dict]:
    """Documentos comunes y los del departamento del empleado."""
    permitidos = DEPARTAMENTOS_COMUNES | {empleado["departamento"]}
    return [doc for doc in cargar_docs() if doc["departamento"] in permitidos]


def _mejores(claves: set[str], fichas: list[dict], maximo: int) -> list[dict]:
    """Las fichas con más puntos, sin pasar del máximo."""
    # Descarto las de 0 puntos: prefiero no enviar nada antes que un documento que no viene a cuento
    con_puntos = [ficha for ficha in fichas if _puntos(claves, ficha) > 0]
    con_puntos.sort(key=lambda ficha: _puntos(claves, ficha), reverse=True)
    return con_puntos[:maximo]


def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día."""
    claves = _palabras_clave(consulta)
    if claves & PALABRAS_DE_HOY:
        claves |= palabras(TEMAS_POR_DIA.get(dia, ""))
    docs = _docs_visibles(empleado)
    # Dejo solo las FAQ de documentos que esta persona puede ver
    ids = {doc["id"] for doc in docs}
    faq = [f for f in cargar_faq() if f["doc_id"] in ids]
    return _mejores(claves, docs, MAX_DOCS), _mejores(claves, faq, MAX_FAQ)
