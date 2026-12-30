"""Informe del benchmark: resume los resultados en output/informe.md."""

from statistics import mean

from config import MODELS, OUTPUT_DIR, TEMPERATURE


def _media(filas: list[dict], campo: str) -> int:
    return round(mean(int(fila[campo] or 0) for fila in filas))


def crear_informe(casos: list[dict], filas: list[dict]) -> str:
    """Texto del informe: condiciones, medias por modelo y respuestas para puntuar."""
    # Si una pregunta se repitió, me quedo con su última respuesta
    ultimas = {(f["caso_id"], f["modelo"]): f for f in filas}
    # Si todos recibieron el mismo prompt, hay una sola huella por pregunta
    huellas = {(f["caso_id"], f["huella_prompt"]) for f in ultimas.values()}
    mismo_prompt = len(huellas) == len({f["caso_id"] for f in ultimas.values()})
    lineas = [
        "# Informe del benchmark",
        "",
        f"- Respuestas: {len(ultimas)} de {len(casos) * len(MODELS)}",
        f"- Temperatura: {TEMPERATURE}",
        f"- Mismo prompt para todos los modelos en cada caso: {'sí' if mismo_prompt else 'NO'}",
        "- Las medias no cuentan los mensajes que se rechazan sin llamar al modelo.",
        "",
        "| Modelo | Llamadas | Latencia media (ms) | Tokens de entrada | Tokens de salida | Tokens totales |",
        "|---|---|---|---|---|---|",
    ]
    for modelo in MODELS:
        # Comparo con "1" entre comillas porque en un CSV todo se lee como texto
        llamadas = [f for f in ultimas.values() if f["modelo"] == modelo and f["llamadas"] == "1"]
        if llamadas:
            campos = ("latencia_ms", "tokens_entrada", "tokens_salida", "tokens_total")
            medias = " | ".join(str(_media(llamadas, campo)) for campo in campos)
            lineas.append(f"| {modelo} | {len(llamadas)} | {medias} |")

    for caso in casos:
        lineas += ["", f"## {caso['id']} ({caso['tipo']})", "", caso["mensaje"], "", f"**Se espera:** {caso['esperado']}"]
        for modelo in MODELS:
            if (caso["id"], modelo) in ultimas:
                respuesta = ultimas[caso["id"], modelo]["respuesta"].replace("\n", "\n> ")
                lineas += ["", f"**{modelo}:**", "", f"> {respuesta}"]
    return "\n".join(lineas) + "\n"


def guardar_informe(casos: list[dict], filas: list[dict]) -> None:
    (OUTPUT_DIR / "informe.md").write_text(crear_informe(casos, filas), encoding="utf-8")
