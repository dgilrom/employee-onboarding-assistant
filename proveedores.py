"""Comparación opcional entre proveedores: Gemini, Cohere y un modelo local con Ollama."""

import csv
import json
from datetime import datetime
from hashlib import sha256

from benchmark import prompt_del_caso
from cohere_client import llamar_cohere
from config import DATA_DIR, MODEL, MODO_SIMULADO, OUTPUT_DIR, TEMPERATURE
from context import buscar_empleado, seleccionar_contexto
from gemini_client import llamar_llm
from ollama_client import llamar_ollama
from prompts import construir_prompt_checklist
from validators import clasificar, leer_json, validar_checklist

RESULTADOS = OUTPUT_DIR / "proveedores.csv"
# Emparejo cada modelo con la función que lo llama: las tres se usan igual
MODELOS = {
    "command-a-plus-05-2026": llamar_cohere,
    "gemma3:4b": llamar_ollama,
    MODEL: llamar_llm,
}
# Empleado y día. Incluyo a Miguel Ángel (emp_04) porque su día 4 casi no está documentado
LISTAS = [("emp_01", 1), ("emp_02", 2), ("emp_04", 4)]


def preparar_pruebas() -> list[dict]:
    """Las preguntas del examen que llegan al modelo y las tres listas de tareas."""
    casos = json.loads((DATA_DIR / "preguntas_benchmark.json").read_text(encoding="utf-8"))
    pruebas = [
        {"id": caso["id"], "prompt": prompt_del_caso(caso)}
        for caso in casos
        if clasificar(caso["mensaje"]) == "ok"
    ]
    for empleado_id, dia in LISTAS:
        empleado = buscar_empleado(empleado_id)
        docs, faq = seleccionar_contexto("tareas de hoy", empleado, dia)
        pruebas.append({
            "id": f"lista_{empleado_id}_dia_{dia}",
            "prompt": construir_prompt_checklist(empleado, dia, docs, faq),
            "lista": (empleado_id, dia, [d["id"] for d in docs] + [f["doc_id"] for f in faq]),
        })
    return pruebas


def revisar_lista(texto: str, lista: tuple) -> str:
    """'correcta', o los motivos por los que el validador rechaza la lista."""
    checklist = leer_json(texto)
    if checklist is None:
        return "No es un JSON válido."
    # Con el * reparto la tupla: empleado, día y documentos enviados
    return " ".join(validar_checklist(checklist, *lista)) or "correcta"


def leer_resultados() -> list[dict]:
    if not RESULTADOS.exists():
        return []
    with RESULTADOS.open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def _guardar(fila: dict) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    es_nuevo = not RESULTADOS.exists()
    with RESULTADOS.open("a", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(fila))
        if es_nuevo:
            escritor.writeheader()
        escritor.writerow(fila)


def _preguntar(prueba: dict, modelo: str) -> dict:
    """Hace una prueba a un modelo y devuelve la fila del resultado."""
    lista = prueba.get("lista")
    texto, metricas = MODELOS[modelo](prueba["prompt"], model=modelo, json_mode=bool(lista))
    return {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "prueba": prueba["id"],
        "modelo": modelo,
        "temperatura": TEMPERATURE,
        "huella_prompt": sha256(prueba["prompt"].encode()).hexdigest()[:8],
        "latencia_ms": metricas["elapsed_ms"],
        "tokens_entrada": metricas["prompt_tokens"],
        "tokens_salida": metricas["output_tokens"],
        "tokens_total": metricas["total_tokens"],
        "revision_json": revisar_lista(texto, lista) if lista else "",
        "respuesta": texto,
    }


def comparar() -> None:
    """Hace las pruebas que falten. Si un proveedor falla, sigue con los demás."""
    # Me salto lo que ya está guardado, para no repetir llamadas
    hechas = {(f["prueba"], f["modelo"]) for f in leer_resultados()}
    for modelo in MODELOS:
        if modelo == MODEL and MODO_SIMULADO:
            print(f"  {modelo}: omitido, porque MODO_SIMULADO=1.")
            continue
        for prueba in preparar_pruebas():
            if modelo == MODEL and "lista" not in prueba:
                continue  # ya tengo sus respuestas en benchmark.csv
            if (prueba["id"], modelo) in hechas:
                continue
            try:
                fila = _preguntar(prueba, modelo)
            except RuntimeError as error:
                print(f"  {modelo}, parado en {prueba['id']}: {error}")
                break  # dejo este modelo y sigo con el siguiente
            _guardar(fila)
            print(f"  {modelo} · {prueba['id']} · {fila['latencia_ms'] / 1000:.1f} s", flush=True)


if __name__ == "__main__":
    comparar()
