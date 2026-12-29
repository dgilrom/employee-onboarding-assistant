"""Comprueba la comparación de proveedores con modelos fingidos y una carpeta temporal."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import benchmark
import proveedores
from config import MODEL

METRICAS = {"elapsed_ms": 100, "prompt_tokens": 10, "output_tokens": 5, "total_tokens": 15}


class TestProveedores(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        # Cambio los tres modelos por imitaciones que solo cuentan cuántas veces los llaman
        self.modelos = {m: Mock(return_value=("{}", METRICAS)) for m in ("cohere", "gemma", MODEL)}
        for nombre, valor in {
            "OUTPUT_DIR": Path(temporal.name),
            "RESULTADOS": Path(temporal.name) / "proveedores.csv",
            "MODELOS": self.modelos,
            "MODO_SIMULADO": False,
        }.items():
            parche = patch.object(proveedores, nombre, valor)
            parche.start()
            self.addCleanup(parche.stop)

    def comparar(self) -> list[int]:
        """Lanza la comparación; devuelve cuántas veces se ha llamado a cada modelo."""
        with patch("builtins.print"):
            proveedores.comparar()
        return [modelo.call_count for modelo in self.modelos.values()]

    def test_a_gemini_solo_le_pide_las_listas(self):
        self.assertEqual(self.comparar(), [12, 12, 3])
        self.assertEqual(len(proveedores.leer_resultados()), 27)

    def test_en_modo_simulado_se_salta_gemini(self):
        with patch.object(proveedores, "MODO_SIMULADO", True):
            self.assertEqual(self.comparar(), [12, 12, 0])

    def test_si_uno_falla_siguen_los_demas_y_luego_lo_completa(self):
        self.modelos["cohere"].side_effect = [("{}", METRICAS)] * 4 + [RuntimeError("límite")]
        self.assertEqual(self.comparar(), [5, 12, 3])
        self.modelos["cohere"].side_effect = None
        self.assertEqual(self.comparar(), [5 + 8, 12, 3])

    def test_usa_los_mismos_prompts_que_el_examen(self):
        self.comparar()
        examen = {f["caso_id"]: f["huella_prompt"] for f in benchmark.leer_resultados()}
        filas = [f for f in proveedores.leer_resultados() if f["prueba"].startswith("bench")]
        self.assertEqual(len(filas), 18)
        for fila in filas:
            self.assertEqual(fila["huella_prompt"], examen[fila["prueba"]])

    def test_anota_por_que_una_lista_no_vale(self):
        lista = ("emp_01", 1, ["doc_eng_01"])
        self.assertEqual(proveedores.revisar_lista("hola", lista), "No es un JSON válido.")
        self.assertIn("Falta la lista de tareas", proveedores.revisar_lista("{}", lista))
