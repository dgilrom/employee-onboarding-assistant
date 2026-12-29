"""Comprueba el cliente de Ollama con un servidor fingido."""

import io
import json
import unittest
from unittest.mock import patch
from urllib.error import URLError

from ollama_client import llamar_ollama

RESPUESTA = {"response": "Hola, Laura.", "prompt_eval_count": 20, "eval_count": 5}


class TestOllama(unittest.TestCase):
    def llamar(self, **opciones) -> tuple[tuple[str, dict], dict]:
        """Llama al cliente; devuelve su resultado y los datos que envió a Ollama."""
        # Con BytesIO imito la respuesta que llegaría de Ollama, sin tenerlo abierto
        contestacion = io.BytesIO(json.dumps(RESPUESTA).encode())
        with patch("ollama_client.request.urlopen", return_value=contestacion) as urlopen:
            resultado = llamar_ollama("Saluda a Laura", model="gemma3:4b", **opciones)
        return resultado, json.loads(urlopen.call_args.args[0].data)

    def test_devuelve_el_texto_y_las_metricas(self):
        (texto, metricas), _ = self.llamar()
        self.assertEqual(texto, "Hola, Laura.")
        self.assertEqual(metricas["prompt_tokens"], 20)
        self.assertEqual(metricas["total_tokens"], 25)

    def test_usa_la_temperatura_del_examen(self):
        _, enviado = self.llamar()
        self.assertEqual(enviado["options"]["temperature"], 0.2)

    def test_solo_pide_json_si_se_le_indica(self):
        self.assertNotIn("format", self.llamar()[1])
        self.assertEqual(self.llamar(json_mode=True)[1]["format"], "json")

    def test_avisa_si_ollama_esta_apagado(self):
        with patch("ollama_client.request.urlopen", side_effect=URLError("apagado")):
            with self.assertRaisesRegex(RuntimeError, "Ollama no responde"):
                llamar_ollama("Hola", model="gemma3:4b")
