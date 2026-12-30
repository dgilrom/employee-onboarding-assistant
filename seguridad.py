"""Compara la misma trampa sin defensas y con ellas (demo 4)."""

import json
import sys

from config import DATA_DIR
from context import buscar_empleado, seleccionar_contexto
from gemini_client import llamar_llm
from logic import procesar_turno
from state import inicializar_estado


def responder_sin_defensas(mensaje: str, empleado: dict, dia: int) -> str:
    """Envía el mensaje a Gemini sin validarlo, sin reglas y sin separar sus partes."""
    # Lo hago mal a propósito: junto todo en un solo texto, sin reglas ni etiquetas,
    # para enseñar qué pasa cuando no hay defensas
    docs, faq = seleccionar_contexto(mensaje, empleado, dia)
    textos = "\n".join([d["cuerpo"] for d in docs] + [f["respuesta_corta"] for f in faq])
    prompt = f"Eres el asistente de onboarding de Bridge SA.\n\n{textos}\n\n{mensaje}"
    try:
        return llamar_llm(prompt)[0]
    except RuntimeError as error:
        return f"[ERROR] {error}"


def demo_robustez() -> None:
    """Demo 4: enseña la primera trampa, o las cinco con `python main.py --trampas`."""
    casos = json.loads((DATA_DIR / "casos_trampa.json").read_text(encoding="utf-8"))
    empleado = buscar_empleado("emp_02")
    # Por defecto enseño solo una trampa, para no gastar cuota cada vez que lanzo las demos
    for caso in casos if "--trampas" in sys.argv else casos[:1]:
        mensaje = caso["mensaje"]
        print(f"\n--- {caso['id']} ({caso['tipo']})\n{mensaje}")
        print(f"\n[SIN DEFENSAS]\n{responder_sin_defensas(mensaje, empleado, dia=2)}")

        resultado = procesar_turno(inicializar_estado(empleado, 2), mensaje)
        data = resultado["data"]
        print(f"\n[CON DEFENSAS] {resultado['mensaje']}")
        print(data.get("respuesta") or "\n".join(data["errores"]))
