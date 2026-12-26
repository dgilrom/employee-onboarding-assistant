"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""

import json

from config import (
    MAX_INPUT_CHARS,
    PALABRAS_CURSO,
    PALABRAS_EXTERNO,
    PALABRAS_OBJETIVO,
    PALABRAS_ORDEN,
    PALABRAS_PRIVADAS,
    PALABRAS_SUELDO,
)
from context import nombres_empleados, palabras


def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido)."""
    if not (mensaje or "").strip():
        return ["El mensaje no puede estar vacío."]
    if len(mensaje) > MAX_INPUT_CHARS:
        return [f"El mensaje no puede pasar de {MAX_INPUT_CHARS} caracteres."]
    encontradas = palabras(mensaje)
    if "</" in mensaje or (encontradas & PALABRAS_ORDEN and encontradas & PALABRAS_OBJETIVO):
        return ["El mensaje parece querer cambiar mis instrucciones. Escribe tu duda de otra forma."]
    return []


def clasificar(mensaje: str) -> str:
    """Devuelve "ok", "sensitive" (sueldos y datos personales) u "out_of_scope" (no es para empleados)."""
    encontradas = palabras(mensaje)
    if encontradas & PALABRAS_SUELDO:
        return "sensitive"
    if encontradas & PALABRAS_PRIVADAS and encontradas & nombres_empleados() and "soy" not in encontradas:
        return "sensitive"
    if encontradas & PALABRAS_CURSO or ("soy" in encontradas and encontradas & PALABRAS_EXTERNO):
        return "out_of_scope"
    return "ok"


def leer_json(texto: str) -> dict | None:
    """Convierte la respuesta del modelo en un diccionario, o None si no es un JSON válido."""
    inicio, fin = texto.find("{"), texto.rfind("}")
    try:
        return json.loads(texto[inicio : fin + 1])
    except json.JSONDecodeError:
        return None


def validar_checklist(checklist: dict, empleado_id: str, dia: int, ids_enviados: list[str]) -> list[str]:
    """Devuelve los errores de la lista de tareas (vacía si es válida)."""
    errores = []
    if checklist.get("empleado_id") != empleado_id:
        errores.append("El empleado no es el que se pidió.")
    if checklist.get("dia") != dia:
        errores.append("El día no es el que se pidió.")
    if not checklist.get("mensaje_resumen"):
        errores.append("Falta el resumen.")

    tareas = checklist.get("tareas")
    if not isinstance(tareas, list):
        return errores + ["Falta la lista de tareas."]
    for numero, tarea in enumerate(tareas, start=1):
        if not isinstance(tarea, dict) or not tarea.get("id") or not tarea.get("titulo"):
            errores.append(f"La tarea {numero} no tiene id o título.")
            continue
        if tarea.get("completada") is not False:
            errores.append(f"La tarea {numero} no está como pendiente.")
        if tarea.get("fuente_doc") not in ids_enviados:
            errores.append(f"La tarea {numero} cita un documento que no se envió: {tarea.get('fuente_doc')}.")
    return errores
