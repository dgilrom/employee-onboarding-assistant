"""Comprueba los avisos del cliente de Gemini cuando algo falla, sin usar internet."""

import unittest
from unittest.mock import patch

import httpx2
from google.genai import errors

from gemini_client import llamar_llm


class TestGemini(unittest.TestCase):
    def aviso(self, fallo: Exception) -> str:
        """El aviso que da el cliente cuando la llamada a Google falla."""
        with (
            patch("gemini_client.MODO_SIMULADO", False),
            patch("gemini_client.cargar_api_key", return_value="clave-fingida"),
            patch("gemini_client.genai.Client") as cliente,
        ):
            cliente.return_value.models.generate_content.side_effect = fallo
            with self.assertRaises(RuntimeError) as capturado:
                llamar_llm("Hola")
        return str(capturado.exception)

    def test_avisa_si_no_hay_conexion(self):
        self.assertIn("No se puede conectar", self.aviso(httpx2.ConnectError("sin red")))

    def test_distingue_cuota_agotada_de_servidor_saturado(self):
        self.assertIn("cuota", self.aviso(errors.ClientError(429, {})))
        self.assertIn("saturado", self.aviso(errors.ServerError(503, {})))
