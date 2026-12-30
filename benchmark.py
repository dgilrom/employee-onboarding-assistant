"""Benchmark: hace las mismas preguntas a cada modelo y guarda los resultados."""

import csv
import json
import time
from datetime import datetime
from hashlib import sha256

from config import DATA_DIR, MODELS, MODO_SIMULADO, OUTPUT_DIR, TEMPERATURE
from context import buscar_empleado, seleccionar_contexto
from logic import procesar_turno
from prompts import construir_prompt
from report import guardar_informe
from state import inicializar_estado

RESULTADOS = OUTPUT_DIR / "benchmark.csv"
PAUSA_SEGUNDOS = 13  # espero entre llamadas: el plan gratuito admite 5 por minuto


def prompt_del_caso(caso: dict) -> str:
    """Prompt completo que genera el programa para un caso."""
    empleado = buscar_empleado(caso["empleado_id"])
    docs, faq = seleccionar_contexto(caso["mensaje"], empleado, caso["dia"])
    return construir_prompt(empleado, caso["dia"], docs, faq, [], caso["mensaje"])


def _huella(caso: dict) -> str:
    """Código corto del prompt de un caso: si cambia una letra, cambia el código."""
    # Con esta huella demuestro que los dos modelos recibieron el mismo prompt
    return sha256(prompt_del_caso(caso).encode()).hexdigest()[:8]


def _preguntar(caso: dict, modelo: str) -> dict:
    """Hace una pregunta con el historial vacío y devuelve la fila del resultado."""
    # Empiezo cada pregunta de cero, para que una respuesta no influya en la siguiente
    state = inicializar_estado(buscar_empleado(caso["empleado_id"]), caso["dia"])
    state["model"] = modelo
    data = procesar_turno(state, caso["mensaje"])["data"]
    if "errores" in data:
        raise RuntimeError(data["errores"][0])

    metricas = data["metricas"] or {}  # vacío si se rechazó sin llamar al modelo
    return {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "caso_id": caso["id"],
        "tipo": caso["tipo"],
        "modelo": modelo,
        "temperatura": TEMPERATURE,
        "huella_prompt": _huella(caso),
        "llamadas": 1 if metricas else 0,
        "latencia_ms": metricas.get("elapsed_ms", 0),
        "tokens_entrada": metricas.get("prompt_tokens", 0),
        "tokens_salida": metricas.get("output_tokens", 0),
        "tokens_total": metricas.get("total_tokens", 0),
        "respuesta": data["respuesta"],
    }


def leer_resultados() -> list[dict]:
    """Filas guardadas hasta ahora, o ninguna si aún no hay archivo."""
    if not RESULTADOS.exists():
        return []
    with RESULTADOS.open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def _guardar(fila: dict) -> None:
    """Añade una fila al CSV; si es la primera, escribe también la cabecera."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    es_nuevo = not RESULTADOS.exists()
    # Con "a" añado al final sin borrar lo anterior: si algo se corta, no pierdo lo ya hecho
    with RESULTADOS.open("a", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(fila))
        if es_nuevo:
            escritor.writeheader()
        escritor.writerow(fila)


def ejecutar_benchmark() -> list[dict]:
    """Pregunta cada caso a cada modelo. Si se interrumpe, al relanzarlo sigue donde se quedó."""
    if MODO_SIMULADO:
        print("  El benchmark necesita respuestas reales: pon MODO_SIMULADO=0 en .env.")
        return []

    casos = json.loads((DATA_DIR / "preguntas_benchmark.json").read_text(encoding="utf-8"))
    # Incluyo la huella: si cambiara el prompt, volvería a hacer la pregunta
    hechas = {(f["caso_id"], f["modelo"], f["huella_prompt"]) for f in leer_resultados()}
    for caso in casos:
        for modelo in MODELS:
            if (caso["id"], modelo, _huella(caso)) in hechas:
                continue
            try:
                fila = _preguntar(caso, modelo)
            # Paro en el primer fallo: si es la cuota, seguir solo gastaría más llamadas
            except RuntimeError as error:
                print(f"  Parado en {caso['id']} con {modelo}: {error}")
                return leer_resultados()
            _guardar(fila)
            print(f"  {caso['id']} · {modelo} · {fila['latencia_ms']} ms")
            if fila["llamadas"]:
                time.sleep(PAUSA_SEGUNDOS)

    filas = leer_resultados()
    guardar_informe(casos, filas)
    print("  Informe guardado en output/informe.md")
    return filas


if __name__ == "__main__":
    ejecutar_benchmark()
