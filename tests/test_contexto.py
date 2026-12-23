"""Comprueba que se eligen bien los documentos, sin llamar a Gemini."""

import unittest

from context import _palabras, buscar_empleado, seleccionar_contexto


def ids_elegidos(pregunta: str, empleado_id: str = "emp_01", dia: int = 1) -> list[str]:
    """Los id de los documentos elegidos para una pregunta."""
    docs, _ = seleccionar_contexto(pregunta, buscar_empleado(empleado_id), dia)
    return [doc["id"] for doc in docs]


class TestContexto(unittest.TestCase):
    def test_trabajar_no_contiene_la_palabra_baja(self):
        self.assertNotIn("baja", _palabras("trabajar"))

    def test_trabajar_en_otro_pais_elige_trabajo_remoto(self):
        self.assertEqual(ids_elegidos("¿Puedo trabajar un mes desde otro país?")[0], "doc_rrhh_02")

    def test_lo_que_no_consta_no_elige_documentos(self):
        self.assertEqual(ids_elegidos("¿Pagáis el gimnasio?"), [])
