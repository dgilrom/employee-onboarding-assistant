"""Comprueba el cliente de Cohere con un servidor y una clave fingidos."""

import io
import json
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from cohere_client import llamar_cohere

RESPUESTA = {
    "message": {
        "content": [
            {"type": "thinking", "thinking": "Es su primer día."},
            {"type": "text", "text": "Hola, Laura."},
        ]
    },
    "usage": {"tokens": {"input_tokens": 20.0, "output_tokens": 5.0}},
}


class TestCohere(unittest.TestCase):
    def llamar(self, clave="clave-fingida", fallo=None, **opciones) -> tuple[tuple[str, dict], dict]:
        """Llama al cliente; devuelve su resultado y los datos que envió a Cohere."""
        self.urlopen = Mock(
            return_value=io.BytesIO(json.dumps(RESPUESTA).encode()), side_effect=fallo
        )
        with (
            # Pongo una clave fingida para que el test nunca use la mía
            patch.dict("os.environ", {"COHERE_API_KEY": clave}),
            patch("cohere_client.request.urlopen", self.urlopen),
        ):
            resultado = llamar_cohere("Saluda a Laura", model="command", **opciones)
        return resultado, json.loads(self.urlopen.call_args.args[0].data)

    def test_devuelve_solo_el_texto_final_y_las_metricas(self):
        (texto, metricas), _ = self.llamar()
        self.assertEqual(texto, "Hola, Laura.")
        self.assertEqual(metricas["total_tokens"], 25)

    def test_usa_la_temperatura_del_examen(self):
        _, enviado = self.llamar()
        self.assertEqual(enviado["temperature"], 0.2)

    def test_solo_pide_json_si_se_le_indica(self):
        self.assertNotIn("response_format", self.llamar()[1])
        self.assertEqual(self.llamar(json_mode=True)[1]["response_format"], {"type": "json_object"})

    def test_sin_clave_no_llama(self):
        with self.assertRaisesRegex(RuntimeError, "Falta COHERE_API_KEY"):
            self.llamar(clave="")
        self.urlopen.assert_not_called()

    def test_avisa_si_se_alcanza_el_limite(self):
        fallo = HTTPError("", 429, "", {}, None)
        self.addCleanup(fallo.close)
        with self.assertRaisesRegex(RuntimeError, "límite de Cohere"):
            self.llamar(fallo=fallo)
