"""Orquestación: turno de chat y lista de tareas."""

from config import (
    MAX_HISTORY,
    MENSAJES_A_RESUMIR,
    MODEL,
    MODEL_RESUMEN,
    RESPUESTAS_FIJAS,
    TEMAS_POR_DIA,
)
from context import seleccionar_contexto
from gemini_client import llamar_llm
from prompts import construir_prompt, construir_prompt_checklist, construir_prompt_resumen
from state import guardar_turno
from validators import clasificar, leer_json, validar, validar_checklist


def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    return {"status": "ok", "mensaje": mensaje, "data": data or {}}


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    return {"status": "error", "mensaje": mensaje, "data": {"errores": errores}}


def _resumir_antiguos(state: dict) -> None:
    """Con el historial lleno, cambia los turnos más antiguos por un resumen."""
    # Resumo tres turnos de golpe, y no uno cada vez, para gastar menos llamadas
    if len(state["messages"]) < MAX_HISTORY:
        return
    antiguos = state["messages"][:MENSAJES_A_RESUMIR]
    prompt = construir_prompt_resumen(antiguos, state.get("resumen", ""))
    try:
        resumen, _ = llamar_llm(prompt, model=MODEL_RESUMEN)
    except RuntimeError:
        resumen = ""
    # Solo borro los mensajes si tengo resumen. Si ha fallado, no toco nada
    # y guardar_turno descarta el turno más antiguo, como siempre
    if resumen:
        state["resumen"] = resumen
        state["messages"] = state["messages"][MENSAJES_A_RESUMIR:]


def procesar_turno(state: dict, mensaje: str) -> dict:
    """Procesa un turno de chat. Fail-closed: valida y clasifica antes de llamar al modelo."""
    # Pongo los dos controles antes que nada: lo que se corta aquí no gasta ninguna llamada
    errores = validar(mensaje)
    if errores:
        return respuesta_error("Input rechazado", errores)

    categoria = clasificar(mensaje)
    if categoria != "ok":
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": RESPUESTAS_FIJAS[categoria],
                "docs_usados": [],
                "metricas": None,
            },
        )

    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)

    prompt = construir_prompt(
        empleado, dia, docs, faq, state["messages"], mensaje, state.get("resumen", "")
    )
    # El benchmark guarda en state["model"] el modelo que quiere probar; el chat usa MODEL
    try:
        texto, metricas = llamar_llm(prompt, model=state.get("model", MODEL))
    except RuntimeError as error:
        return respuesta_error("No he podido responder", [str(error)])

    # Resumo cuando ya tengo la respuesta: si el resumen falla, el empleado no se queda sin ella
    _resumir_antiguos(state)
    guardar_turno(state, mensaje, texto)
    return respuesta_ok(
        "Turno completado",
        {"respuesta": texto, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera la lista de tareas del día (1 a 5). Si algo no cuadra, devuelve un error y ninguna lista."""
    if dia not in TEMAS_POR_DIA:
        return respuesta_error("Día no válido", ["El día de onboarding va de 1 a 5."])

    docs, faq = seleccionar_contexto("tareas de hoy", empleado, dia)
    prompt = construir_prompt_checklist(empleado, dia, docs, faq)
    try:
        texto, metricas = llamar_llm(prompt, json_mode=True)
    except RuntimeError as error:
        return respuesta_error("No he podido preparar la lista", [str(error)])

    checklist = leer_json(texto)
    if checklist is None:
        return respuesta_error("Lista rechazada", ["El modelo no ha devuelto un JSON válido."])
    # Acepto también los documentos que citan las FAQ, porque su código va en el prompt
    ids_enviados = [d["id"] for d in docs] + [f["doc_id"] for f in faq]
    errores = validar_checklist(checklist, empleado["id"], dia, ids_enviados)
    # Con un solo error rechazo la lista entera: prefiero ninguna a una a medias
    if errores:
        return respuesta_error("Lista rechazada", errores)
    return respuesta_ok(
        "Lista de tareas generada",
        {"checklist": checklist, "docs_usados": [d["id"] for d in docs], "metricas": metricas},
    )
