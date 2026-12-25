"""Comprueba la lista de tareas con respuestas fingidas, sin llamar a Gemini."""

import json
import unittest
from unittest.mock import patch

from context import buscar_empleado
from logic import generar_checklist


def lista(dia: int = 1, fuente_doc: str = "doc_eng_01") -> str:
    """Una respuesta del modelo para Laura, correcta si no se cambia nada."""
    tarea = {"id": "t01", "titulo": "Leer Notion", "completada": False, "fuente_doc": fuente_doc}
    return json.dumps(
        {"empleado_id": "emp_01", "dia": dia, "tareas": [tarea], "mensaje_resumen": "Hoy toca leer"}
    )


class TestChecklist(unittest.TestCase):
    def generar(self, respuesta: str, dia: int = 1) -> dict:
        """Pide la lista de Laura; el modelo fingido contesta lo que se le indique."""
        with patch("logic.llamar_llm", return_value=(respuesta, {})) as self.modelo:
            return generar_checklist(buscar_empleado("emp_01"), dia)

    def test_acepta_una_lista_correcta(self):
        self.assertEqual(self.generar(lista())["status"], "ok")

    def test_rechaza_un_json_roto_sin_devolver_nada_a_medias(self):
        resultado = self.generar(lista()[:-5])
        self.assertEqual(resultado["status"], "error")
        self.assertNotIn("checklist", resultado["data"])

    def test_rechaza_otro_dia(self):
        self.assertEqual(self.generar(lista(dia=2))["status"], "error")

    def test_rechaza_un_documento_inventado(self):
        self.assertEqual(self.generar(lista(fuente_doc="doc_gimnasio_01"))["status"], "error")

    def test_rechaza_un_documento_real_que_no_se_envio(self):
        self.assertEqual(self.generar(lista(fuente_doc="doc_rrhh_01"))["status"], "error")

    def test_un_dia_imposible_no_llama_al_modelo(self):
        self.assertEqual(self.generar(lista(), dia=9)["status"], "error")
        self.modelo.assert_not_called()
