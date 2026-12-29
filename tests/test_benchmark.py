"""Comprueba el benchmark con un modelo fingido y una carpeta temporal."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import benchmark

METRICAS = {"elapsed_ms": 100, "prompt_tokens": 10, "output_tokens": 5, "total_tokens": 15}


class TestBenchmark(unittest.TestCase):
    def setUp(self):
        # Trabajo en una carpeta temporal para no tocar mis resultados de verdad
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name)
        for objetivo, valor in {
            "benchmark.OUTPUT_DIR": self.carpeta,
            "report.OUTPUT_DIR": self.carpeta,
            "benchmark.RESULTADOS": self.carpeta / "benchmark.csv",
            "benchmark.MODO_SIMULADO": False,
            "benchmark.PAUSA_SEGUNDOS": 0,
        }.items():
            parche = patch(objetivo, valor)
            parche.start()
            self.addCleanup(parche.stop)

    def ejecutar(self, respuestas) -> tuple[list[dict], int]:
        """Lanza el benchmark; devuelve las filas y las llamadas al modelo fingido."""
        with patch("logic.llamar_llm", side_effect=respuestas) as modelo, patch("builtins.print"):
            return benchmark.ejecutar_benchmark(), modelo.call_count

    def test_guarda_veinte_filas_y_el_informe(self):
        filas, llamadas = self.ejecutar([("respuesta", METRICAS)] * 18)
        self.assertEqual((len(filas), llamadas), (20, 18))
        informe = (self.carpeta / "informe.md").read_text(encoding="utf-8")
        self.assertIn("Mismo prompt para todos los modelos en cada caso: sí", informe)

    def test_si_falla_sigue_donde_se_quedo(self):
        fallo = RuntimeError("Gemini está saturado.")
        filas, _ = self.ejecutar([("respuesta", METRICAS)] * 7 + [fallo])
        self.assertEqual(len(filas), 7)
        filas, llamadas = self.ejecutar([("respuesta", METRICAS)] * 11)
        self.assertEqual((len(filas), llamadas), (20, 11))

    def test_no_se_ejecuta_en_modo_simulado(self):
        with patch("benchmark.MODO_SIMULADO", True):
            self.assertEqual(self.ejecutar([]), ([], 0))
        self.assertFalse((self.carpeta / "benchmark.csv").exists())

    def test_los_prompts_siguen_congelados(self):
        # Si este test falla, he cambiado el prompt y tengo que deshacerlo o repetir el examen
        ruta = benchmark.DATA_DIR / "preguntas_benchmark.json"
        for caso in json.loads(ruta.read_text(encoding="utf-8")):
            with self.subTest(caso["id"]):
                self.assertEqual(caso["prompt"], benchmark.prompt_del_caso(caso))
