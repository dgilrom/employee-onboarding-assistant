# Recomendación — Employee Onboarding Assistant

## Caso de uso

Ayuda a los empleados nuevos de Bridge SA durante sus primeros cinco días. Responde a sus preguntas con la documentación interna, según su perfil y el día en que están, y les prepara la lista de tareas de cada día. Si la respuesta no está en la documentación, lo dice y deriva a quien corresponda. No atiende a alumnos de los cursos, no da información sobre sueldos ni datos personales de otros compañeros.

## ¿Por qué un LLM de texto y no otra familia de modelo?

Un LLM redacta una respuesta en lenguaje natural a partir de los documentos y la adapta a quien pregunta: con la misma duda, un comercial y una analista en remoto reciben explicaciones distintas. Un buscador solo entregaría el documento, y un clasificador, una etiqueta. A cambio, un LLM puede inventar cuando le falta información.

Por eso, lo que se puede resolver con reglas se hace en Python, sin modelo: elegir los documentos, rechazar los mensajes que no proceden y revisar la lista de tareas. Así el resultado es siempre el mismo y no cuesta ninguna llamada.

## Modelo recomendado para producción

`gemini-3.6-flash` para el chat en tiempo real. En un asistente de RRHH, responder rápido pero mal sale más caro que tardar. Cuando Sofia, que trabaja desde Portugal, preguntó por sus vacaciones, `gemini-3.5-flash-lite` le prometió los 26 días de España; `gemini-3.6-flash` distinguió a quién se aplica la norma. En calidad ganó 5 preguntas y empató 4.

## Modelo alternativo (opcional)

`command-a-plus-05-2026`, de Cohere, si la espera fuera un problema. En un estudio aparte, con las mismas nueve preguntas, sacó un 2,75 de media frente al 2,97 de `gemini-3.6-flash`, pero su espera habitual fue de 2,3 segundos en lugar de 34.

Antes de usarlo repetiría la comparación: es una sola respuesta por pregunta, los modelos se puntuaron en rondas distintas y una IA propuso parte de las notas. También comprobaría cómo trata Cohere los datos de los empleados. El detalle está en la [comparación de proveedores](comparacion_proveedores.md).

## Trade-off principal

Ganamos calidad y perdemos rapidez: una nota media de 2,97 frente a 2,58, a cambio de una espera habitual de 34 segundos frente a 0,8. También gasta más del doble de tokens por respuesta, 2.060 frente a 923. Para llevar mejor la espera, mostraría mensajes de progreso, como «consultando la documentación de RRHH», y enseñaría la respuesta según se escribe.

## ¿Qué pasaría si duplicáramos el tráfico?

Lo primero que se rompe es la cuota gratuita: unas 20 llamadas al día no bastan ni para el uso normal de una empresa, así que para producción hay que pagar. Con el doble de preguntas se duplican también los tokens y el gasto, y pagar no garantiza que la espera baje.

Para no depender solo de eso, guardaría las respuestas a preguntas repetidas. Solo se reutilizarían si coinciden el perfil, el departamento, la ubicación y el día. Se guardarían sin el nombre del empleado y se borrarían al cambiar un documento. Los mensajes que corta Python seguirían sin costar nada.

## Riesgo o condición

El riesgo principal es que el chat diga con seguridad algo que no consta en los documentos. Las reglas del prompt lo reducen, pero no lo impiden, y el texto del chat no se revisa de forma automática.

El segundo riesgo es que Gemini no conteste. Durante el desarrollo se saturó en tres días distintos (error 503). Ahora el chat avisa y no guarda ese turno. En producción añadiría reintentos automáticos y, si siguiera fallando, daría el contacto de People para que nadie se quede sin respuesta.

Antes de desplegarlo, repetiría el examen con más preguntas y con dos o tres personas puntuando, y comprobaría cómo trata el proveedor los datos de los empleados. Si los usuarios abandonaran por la espera, cambiaría a la alternativa de Cohere, pero solo después de repetir el examen.

## Bonus: resumen del historial

Antes, el chat solo recordaba los cuatro últimos turnos: al llegar el quinto, el más antiguo se perdía. Ahora `gemini-3.5-flash-lite` resume los tres más antiguos, y ese resumen acompaña a las preguntas siguientes.

**Qué se gana.** El asistente no olvida lo que le han contado. En una conversación real de seis turnos, Pablo volvió a su primera consulta, que su buddy no contestaba. Con el resumen, el asistente le repitió el contacto correcto. Sin él, le preguntó si hablaba de las vacaciones o de trabajar desde otro país.

**Qué se arriesga.** Si el resumen se equivoca, el error se arrastra: los mensajes originales ya no están y cada resumen parte del anterior. Por eso le pedimos que no copie normas, plazos ni cifras, que se consultan siempre en los documentos. Además, cuesta una llamada más cada tres turnos. Si esa llamada falla, el chat sigue funcionando y olvida el turno más antiguo, como antes.

Lo hemos probado con una sola conversación real: demuestra que funciona, no que resuma siempre bien. Lo activaría en producción, pero antes lo probaría con más conversaciones y revisaría los resúmenes a mano.
