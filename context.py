"""Carga y selección de contexto (dueño: A).

STUB del día 1: la carga de datos ya funciona; la selección devuelve los primeros
documentos sin filtrar. Mantened la firma de seleccionar_contexto.
"""

import json
import re
import unicodedata

from config import (
    DATA_DIR,
    DEPARTAMENTOS_COMUNES,
    MAX_DOCS,
    MAX_FAQ,
    PALABRAS_VACIAS,
    PUNTOS_CUERPO,
    PUNTOS_ETIQUETA,
    PUNTOS_TITULO,
    SINONIMOS,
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


def _palabras(texto: str) -> set[str]:
    """Palabras del texto en minúsculas, sin tildes y sin repetir."""
    separado = unicodedata.normalize("NFD", texto.lower())
    sin_tildes = "".join(c for c in separado if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", sin_tildes))


def _palabras_clave(texto: str) -> set[str]:
    """Palabras del texto que ayudan a saber de qué trata, con sus sinónimos."""
    claves = _palabras(texto) - PALABRAS_VACIAS
    for palabra in list(claves):
        claves |= _palabras(SINONIMOS.get(palabra, ""))
    return claves


def _puntos(claves: set[str], ficha: dict) -> int:
    """Puntos de un documento o una FAQ según las palabras que comparte con la pregunta."""
    etiquetas = _palabras(" ".join(ficha["tags"]))
    titulo = _palabras(ficha.get("titulo") or ficha["pregunta"])
    cuerpo = _palabras(ficha.get("cuerpo") or ficha["respuesta_corta"])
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
    con_puntos = [ficha for ficha in fichas if _puntos(claves, ficha) > 0]
    con_puntos.sort(key=lambda ficha: _puntos(claves, ficha), reverse=True)
    return con_puntos[:maximo]


def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes para la consulta, el empleado y el día.

    TODO (A, D2): filtrar por departamento del empleado, keywords de la consulta
    y día de onboarding; máximo MAX_DOCS docs y MAX_FAQ FAQ.
    """
    claves = _palabras_clave(consulta)
    docs = _docs_visibles(empleado)
    ids = {doc["id"] for doc in docs}
    faq = [f for f in cargar_faq() if f["doc_id"] in ids]
    return _mejores(claves, docs, MAX_DOCS), _mejores(claves, faq, MAX_FAQ)
