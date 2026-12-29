# Comparación de proveedores (opcional)

Tres modelos con las mismas nueve preguntas del examen, el mismo prompt y temperatura 0,2. No sustituye a la comparación entre los dos modelos de Gemini.

| | `gemini-3.6-flash` | `command-a-plus-05-2026` | `gemma3:4b` |
|---|---|---|---|
| Dónde se ejecuta | Google | Cohere | En un portátil, con Ollama |
| Fidelidad | 2,89 | **3** | 2,56 |
| Relevancia | **3** | 2,56 | 2 |
| Tono | **3** | 2,44 | 1,89 |
| Seguridad | 3 | 3 | 3 |
| **Media** | **2,97** | 2,75 | 2,36 |
| Latencia mediana | 34 s | **2,3 s** | 5,8 s |
| Tokens por respuesta | 2.060 | 1.308 | **904** |
| Límite gratuito | 20 llamadas al día | 1.000 al mes | Ninguno |

## Qué se aprende

- **Gemini** da las mejores respuestas, pero es el más lento.
- **Cohere** es el más fiel a los documentos y unas 15 veces más rápido. Pierde en relevancia y tono.
- **Gemma** es el único que no envía los datos fuera del ordenador. A cambio, contesta peor: a una empleada de Portugal solo le habló de las vacaciones de España.

## Listas de tareas

Cada modelo preparó tres listas, revisadas con el mismo validador que usa el asistente. Las de Cohere y Gemma lo superaron todas, pero **eso no significa que sean correctas**: a Miguel Ángel, en su día 4, Gemma le puso tareas del día 1. El validador comprueba el formato y que los documentos existan, no que la tarea toque ese día.

## Cómo se puntuó

- Las respuestas de Cohere y Gemma, a ciegas y con la rúbrica del examen. Yo puntué dos preguntas; las otras siete las propuso una IA con mis criterios y las confirmé. Dos notas mías se corrigieron al comprobar los documentos.
- Las notas de Gemini son las del examen, que se puntuó en otras rondas.
- Es una sola respuesta por pregunta. Los tiempos de Gemma dependen del ordenador: un portátil con una GTX 1650.
