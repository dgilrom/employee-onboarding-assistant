# Employee Onboarding Assistant

Asistente para los empleados nuevos de Bridge SA, una empresa ficticia, durante sus primeros cinco días. Responde dudas con la documentación interna, genera la lista de tareas de cada día y deriva a la persona adecuada cuando falta información.

No atiende a participantes externos de los programas formativos ni da datos salariales.

> **Estado:** en construcción. Las respuestas son de prueba y todavía no se llama a ningún modelo.

## Cómo ejecutarlo

Requisito: Python 3.10 o superior.

```bash
git clone https://github.com/dgilrom/employee-onboarding-assistant.git
cd employee-onboarding-assistant
python main.py
```

| Demo | Qué muestra |
|---|---|
| 0 | Carga de datos |
| 1 | Conversación de un turno con una desarrolladora junior |
| 2 | Lista de tareas del día 1 en JSON |
| 3 | El mismo mensaje con dos empleados distintos |
| 4 | Modo vulnerable frente a modo seguro (pendiente) |

## Sobre el proyecto

Proyecto individual del bootcamp de AI Engineering de The Bridge. El reto está pensado para equipos de 3 o 4 personas; aquí, una sola persona se encarga de todas las partes.

Cada bloque de trabajo entra en `develop` mediante una pull request con autorrevisión escrita.
