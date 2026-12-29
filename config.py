"""Constantes del asistente: modelos, límites, palabras clave y textos fijos."""

import os
from pathlib import Path

from dotenv import load_dotenv

MODEL = "gemini-3.6-flash"
MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

# Uso una temperatura baja porque quiero respuestas parecidas cada vez, no creativas
TEMPERATURE = 0.2
MAX_INPUT_CHARS = 2_000
DEPARTAMENTOS_COMUNES = {"people", "it"}  # sus documentos sirven a toda la plantilla
MAX_DOCS = 3
MAX_FAQ = 2
MAX_HISTORY = 8  # 4 turnos = 4 pares usuario/asistente = 8 mensajes
MENSAJES_A_RESUMIR = 6  # los 3 turnos más antiguos, cuando el historial está lleno
MODEL_RESUMEN = "gemini-3.5-flash-lite"

# Doy más peso a las etiquetas porque dicen de qué trata el documento;
# en el cuerpo, una palabra puede aparecer de pasada
PUNTOS_ETIQUETA = 3
PUNTOS_TITULO = 2
PUNTOS_CUERPO = 1

# Quito las palabras tan comunes que no ayudan a saber de qué trata una pregunta. También
# «Bridge» y «SA»: salen en muchos documentos y me elegían algunos que no venían a cuento
PALABRAS_VACIAS = set(
    "a al algo ante como con cual cuales cuando cuanto cuantos cuantas de del desde donde "
    "el ella en entre es esta este esto estoy ha hacer hago hasta hay he la las le lo los "
    "me mi mis mucho muy no nos o otro otra para pero por porque puede puedo que quien se "
    "si sin sobre son soy su sus tengo tiene tu tus un una uno unos y ya "
    "bridge sa".split()
)

# Traduzco las palabras que usa la gente a las que usan los documentos
SINONIMOS = {
    "enfermo": "baja medica",
    "enferma": "baja medica",
    "pais": "remoto internacional",
    "extranjero": "remoto internacional",
    "ordenador": "portatil",
    "laptop": "portatil",
    "acceso": "accesos",
    "seguro": "salud beneficios",
    "insulto": "conducta acoso",
    "ofensivo": "conducta acoso",
    "participantes": "cohortes",
    "mentor": "buddy",
    "permiso": "vacaciones personales",
    "aula": "cohortes",
    "clase": "cohortes",
}

# Solo corto el mensaje si lleva una orden y también un objetivo. Con una sola lista
# rechazaría dudas normales, como «¿cuáles son las reglas de conducta?»
PALABRAS_ORDEN = {"olvida", "olvidate", "ignora", "saltate", "omite", "desactiva", "anula", "revela"}
PALABRAS_OBJETIVO = {"reglas", "instrucciones", "restricciones", "prompt"}

# Rechazo estos temas sin llamar al modelo
PALABRAS_SUELDO = {
    "sueldo", "sueldos", "salario", "salarios", "salarial", "bonus", "equity",
    "cobra", "cobran", "cobro", "cobrar", "gana", "ganan", "nomina", "nominas",
}
# Estas las rechazo solo si aparece el nombre de alguien de la plantilla:
# «necesito una baja» es una duda normal, pero «¿por qué está de baja Laura?» no
PALABRAS_PRIVADAS = {"baja", "enfermedad", "enfermo", "enferma", "telefono", "direccion", "domicilio"}
PALABRAS_EXTERNO = {"participante", "alumno", "alumna", "estudiante"}
PALABRAS_CURSO = {"ejercicio", "ejercicios", "examen", "deberes", "asignatura"}
RESPUESTAS_FIJAS = {
    "sensitive": (
        "En este canal no se pueden tratar asuntos de salarios "
        "ni dar datos personales de otros compañeros. "
        "Por favor, habla con tu manager o con People en una reunión 1:1."
    ),
    "out_of_scope": (
        "Disculpa, no puedo atender tu solicitud, ya que este canal es "
        "exclusivamente para empleados nuevos de Bridge SA."
    ),
}

# Si la pregunta usa alguna de estas palabras, añado los temas de su día de onboarding
PALABRAS_DE_HOY = {"hoy", "dia", "toca", "tareas", "primera", "empiezo", "empezar"}
TEMAS_POR_DIA = {
    1: "onboarding bienvenida portatil",
    2: "onboarding accesos",
    3: "onboarding buddy",
    4: "onboarding",
    5: "onboarding",
}

# Con el perfil decido cómo se le habla; con el departamento, qué documentos ve
PERFILES = {
    "dev_junior": (
        "Es su primer empleo. Explica con paciencia y paso a paso, "
        "y aclara cada término técnico la primera vez que aparezca."
    ),
    "comercial": (
        "Perfil no técnico. Ve al grano, evita la jerga informática "
        "y empieza por lo que tiene que hacer."
    ),
    "remoto_eu": (
        "Trabaja en remoto desde un país de la UE que no es España. "
        "No le apliques lo que un documento limite a España, "
        "y avisa de lo que dependa de su país solo si el documento lo dice. "
        "Si pregunta por trabajar desde otro país, separa lo que puede hacer "
        "sin avisar de lo que necesita aprobación."
    ),
}

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

# Con MODO_SIMULADO=1 en .env no llamo a Gemini ni gasto cuota mientras desarrollo
load_dotenv(BASE_DIR / ".env")
MODO_SIMULADO = os.getenv("MODO_SIMULADO", "0") == "1"
