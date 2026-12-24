"""Construye el texto que se envía al modelo."""

from config import PERFILES

QUIEN = {"user": "Empleado", "assistant": "Asistente"}


def _sin_etiquetas(texto: str) -> str:
    return texto.replace("<", "(").replace(">", ")")


def _bloque_empleado(empleado: dict, dia: int) -> str:
    return (
        "<empleado>\n"
        f"Nombre: {empleado['nombre']}\n"
        f"Departamento: {empleado['departamento']}\n"
        f"Rol: {empleado['rol']}\n"
        f"Manager: {empleado['manager']}\n"
        f"Modalidad: {empleado['modalidad']}\n"
        f"Ubicación: {empleado['ubicacion']}\n"
        f"Día de onboarding: {dia}\n"
        f"Cómo hablarle: {PERFILES[empleado['perfil']]}\n"
        "</empleado>"
    )


def _bloque_docs(docs: list[dict], faq: list[dict]) -> str:
    lineas = [f"[{d['id']}] {d['titulo']}: {d['cuerpo']}" for d in docs]
    lineas += [f"[{f['doc_id']}] {f['pregunta']} {f['respuesta_corta']}" for f in faq]
    if not lineas:
        lineas = ["Ningún documento trata este tema."]
    return "<docs>\n" + "\n".join(lineas) + "\n</docs>"


def _bloque_historial(messages: list[dict]) -> str:
    lineas = [f"{QUIEN[m['role']]}: {_sin_etiquetas(m['text'])}" for m in messages]
    if not lineas:
        lineas = ["Es el primer mensaje de la conversación."]
    return "<historial>\n" + "\n".join(lineas) + "\n</historial>"


def _bloque_pregunta(mensaje: str) -> str:
    return f"<pregunta>\n{_sin_etiquetas(mensaje)}\n</pregunta>"
