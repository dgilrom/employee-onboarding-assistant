# Employee Onboarding Assistant

Asistente para los empleados nuevos de Bridge SA, una empresa ficticia, durante sus primeros cinco días. Responde dudas con la documentación interna, genera la lista de tareas de cada día y deriva a la persona adecuada cuando falta información.

No atiende a participantes externos de los programas formativos ni da datos salariales.

> **Estado:** en construcción. Ya se conecta con Gemini, pero el prompt todavía no incluye los datos del empleado ni los documentos.

## Instalación

Requisitos: Python 3.10 o superior y una clave gratuita de Gemini, que se crea en [Google AI Studio](https://aistudio.google.com/).

```bash
git clone https://github.com/dgilrom/employee-onboarding-assistant.git
cd employee-onboarding-assistant
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac y Linux
pip install -r requirements.txt
cp .env.example .env
```

De las dos líneas de `activate`, usa solo la de tu sistema. Después abre `.env` y escribe tu clave en `GEMINI_API_KEY`.

## Cómo ejecutarlo

```bash
python main.py
```

La cuota gratuita de Gemini es limitada. Para probar el programa sin gastarla, pon `MODO_SIMULADO=1` en `.env`: las respuestas serán de prueba. Con `MODO_SIMULADO=0` contesta Gemini.

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos |
| 1 | Conversación de un turno con una desarrolladora junior |
| 2 | Lista de tareas del día 1 en JSON |
| 3 | El mismo mensaje con dos empleados distintos |
| 4 | Modo vulnerable frente a modo seguro (pendiente) |

## Política de escalado

El asistente solo responde con lo que está en la documentación. Ante cada mensaje sigue este orden:

1. Si no lo escribe un empleado de Bridge SA, explica con amabilidad que el canal es solo para empleados nuevos.
2. Si pide sueldos o datos de otra persona, no los da y deriva.
3. Si la respuesta está documentada, contesta y cita el documento. Si no lo está, dice que no consta y deriva, sin inventar.

| Situación | A quién deriva |
|---|---|
| Portátil, accesos e incidencias | IT: `it@bridgesa.example` o `#help-it` |
| Sueldos y bonus | Su manager o People, en una reunión 1:1 |
| Más de 14 días seguidos desde otro país | RRHH: `rrhh@bridgesa.example` |
| Acoso o problemas de conducta | People (`people@bridgesa.example`) o su manager |
| Prioridades de trabajo | Su manager |
| Temas de personal que no constan | People: `people@bridgesa.example` |
| Baja médica | Su manager y RRHH, el mismo día |
| Excedencia o baja no médica | People, mediante un ticket |
| El buddy no responde en 24 horas laborables | `onboarding@bridgesa.example` |

## Sobre el proyecto

Proyecto individual del bootcamp de AI Engineering de The Bridge. El reto está pensado para equipos de 3 o 4 personas; aquí, una sola persona se encarga de todas las partes.

Cada bloque de trabajo entra en `develop` mediante una pull request con autorrevisión escrita.
