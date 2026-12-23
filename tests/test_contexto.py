"""Comprueba la selección de documentos y el historial, sin llamar a Gemini."""

import unittest

from context import _palabras, buscar_empleado, seleccionar_contexto
from state import guardar_turno, inicializar_estado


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

    def test_los_sinonimos_encuentran_la_baja_medica(self):
        self.assertEqual(ids_elegidos("Estoy enfermo, ¿a quién aviso?"), ["doc_rrhh_03"])

    def test_las_tildes_y_mayusculas_no_importan(self):
        self.assertEqual(_palabras("MÉDICA"), _palabras("medica"))

    def test_no_salen_documentos_de_otros_departamentos(self):
        self.assertNotIn("doc_sales_01", ids_elegidos("plan de onboarding de sales", "emp_01"))
        self.assertIn("doc_sales_01", ids_elegidos("plan de onboarding de sales", "emp_02"))

    def test_operations_puede_preguntar_por_participantes(self):
        self.assertEqual(ids_elegidos("¿Cómo doy acceso a los participantes?", "emp_04")[0], "doc_ops_01")

    def test_los_dias_de_vacaciones_traen_el_documento_con_la_cifra(self):
        self.assertIn("doc_beneficios_01", ids_elegidos("¿Cuántos días de vacaciones tengo?"))

    def test_el_dia_cambia_los_documentos(self):
        pregunta = "¿Qué me toca hoy?"
        self.assertNotEqual(ids_elegidos(pregunta, dia=1), ids_elegidos(pregunta, dia=3))

    def test_nunca_mas_de_tres_documentos_y_dos_faq(self):
        pregunta = "vacaciones slack github baja buddy portátil"
        docs, faq = seleccionar_contexto(pregunta, buscar_empleado("emp_01"), 1)
        self.assertEqual((len(docs), len(faq)), (3, 2))


class TestHistorial(unittest.TestCase):
    def test_solo_quedan_los_cuatro_ultimos_turnos(self):
        state = inicializar_estado({})
        for n in range(1, 7):
            guardar_turno(state, f"pregunta {n}", f"respuesta {n}")
        self.assertEqual(len(state["messages"]), 8)
        self.assertEqual(state["messages"][0]["text"], "pregunta 3")
