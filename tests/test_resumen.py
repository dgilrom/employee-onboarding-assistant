"""Comprueba el resumen de los turnos antiguos con un modelo fingido."""

import unittest
from unittest.mock import patch

from config import MODEL, MODEL_RESUMEN
from context import buscar_empleado
from logic import procesar_turno
from state import inicializar_estado


class TestResumen(unittest.TestCase):
    def conversar(self, turnos: int, falla_resumen: bool = False) -> dict:
        """Tiene una conversación; apunta en self.llamadas cada modelo con su prompt."""
        self.llamadas = []

        # Finjo los dos modelos con una sola función y los distingo por su nombre
        def modelo_fingido(prompt, *, model):
            self.llamadas.append((model, prompt))
            if model == MODEL_RESUMEN and falla_resumen:
                raise RuntimeError("Gemini está saturado.")
            return ("RESUMEN" if model == MODEL_RESUMEN else "respuesta"), {}

        state = inicializar_estado(buscar_empleado("emp_02"), 2)
        with patch("logic.llamar_llm", side_effect=modelo_fingido):
            for n in range(1, turnos + 1):
                self.resultado = procesar_turno(state, f"¿Cómo pido vacaciones? {n}")
        return state

    def test_con_cuatro_turnos_no_se_resume(self):
        state = self.conversar(4)
        self.assertNotIn("resumen", state)
        self.assertEqual(len(self.llamadas), 4)

    def test_en_ocho_turnos_solo_hay_dos_resumenes(self):
        self.conversar(8)
        modelos = [modelo for modelo, _ in self.llamadas]
        self.assertEqual((modelos.count(MODEL), modelos.count(MODEL_RESUMEN)), (8, 2))

    def test_el_resumen_llega_al_siguiente_turno(self):
        self.conversar(6)
        _, prompt = self.llamadas[-1]
        self.assertIn("Resumen de lo anterior: RESUMEN", prompt)
        self.assertNotIn("vacaciones? 3", prompt)
        self.assertIn("vacaciones? 4", prompt)

    def test_si_falla_el_resumen_no_se_pierde_la_respuesta(self):
        state = self.conversar(5, falla_resumen=True)
        self.assertEqual(self.resultado["data"]["respuesta"], "respuesta")
        self.assertNotIn("resumen", state)
        self.assertEqual(state["messages"][0]["text"], "¿Cómo pido vacaciones? 2")
