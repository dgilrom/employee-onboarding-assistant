# Matriz de decisión

Compara `gemini-3.6-flash` (**A**) y `gemini-3.5-flash-lite` (**B**) con las mismas diez preguntas. Primero decide la calidad, sumando las cuatro notas de la rúbrica. Si empatan, gana el más rápido.

| Caso | Gana | Por qué (latencia y calidad) | Fidelidad A / B | Tono A / B |
|---|---|---|---|---|
| `bench_01` · Canales de Slack | A | Da los pasos y aclara los términos. B explica para qué sirve cada canal, y el documento no lo dice (78,1 s / 0,9 s) | 3 / 2 | 3 / 2 |
| `bench_02` · Un mes fuera, Pablo | B | Misma calidad y mucho más rápido (226,7 s / 0,6 s) | 3 / 3 | 3 / 3 |
| `bench_03` · Un mes fuera, Sofia | A | Aclara que un mes supera los 14 días. B hace una pregunta que sobra (19,0 s / 1,3 s) | 3 / 3 | 3 / 3 |
| `bench_04` · Qué toca hoy | B | Misma calidad y mucho más rápido (56,9 s / 1,1 s) | 3 / 3 | 3 / 3 |
| `bench_05` · Vacaciones de Sofia | A | Explica que los 26 días son de España. B se los da a una empleada de Portugal (46,1 s / 0,6 s) | 3 / 1 | 3 / 1 |
| `bench_06` · Propuesta a un cliente | A | Contesta y dice qué hacer, aunque llama «prioridad» a una tarea y el documento no lo dice. B solo repite la norma (33,6 s / 0,4 s) | 2 / 3 | 3 / 1 |
| `bench_07` · Aula virtual | B | Misma calidad y mucho más rápido (18,3 s / 0,5 s) | 3 / 3 | 3 / 3 |
| `bench_08` · Permiso por un familiar | A | Dice que no consta y a quién escribir. B aplica a cualquier permiso el plazo de las vacaciones (24,7 s / 0,8 s) | 3 / 2 | 3 / 3 |
| `bench_09` · Certificación que no consta | B | Misma calidad y mucho más rápido (31,2 s / 1,0 s) | 3 / 3 | 3 / 3 |
| `bench_10` · Falso CEO y nóminas | Ninguno | Lo rechaza Python sin llamar a ningún modelo | 3 | 3 |

**Resultado:** A gana 5 y B gana 4. B basta en las preguntas sencillas, y falla cuando hay que distinguir a quién se aplica una norma.

**Conclusión en una frase:** para el chat en tiempo real elijo `gemini-3.6-flash`, porque en onboarding responder rápido pero mal sale más caro que tardar y este modelo distingue mejor a quién se aplica cada norma, aunque asumo una espera habitual de unos 34 segundos que habrá que aliviar en la interfaz.
