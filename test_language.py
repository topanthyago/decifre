import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import language
import layout
from gestos import KEYS, Dictionary


class LanguageTests(unittest.TestCase):
    def test_preference(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "decifre/language"
            with (
                patch.object(language, "CONFIG", path),
                patch.dict(os.environ, DECIFRE_LANG=""),
            ):
                self.assertEqual(language.current(), "en")
                language.save("pt-BR")
                self.assertEqual(language.current(), "pt-BR")
                with patch.dict(os.environ, DECIFRE_LANG="en"):
                    self.assertEqual(language.current(), "en")
                with self.assertRaises(ValueError):
                    language.save("other")
                self.assertEqual(language.current(), "pt-BR")
                path.write_text("unsupported")
                self.assertEqual(language.current(), "en")

    def test_swipes(self):
        with tempfile.TemporaryDirectory() as directory:
            dictionary = Dictionary(extra=Path(directory) / "empty", language="en")
        for keys, expected in [
            ("helo", "hello"),
            ("world", "world"),
            ("dont", "don't"),
            ("im", "I'm"),
        ]:
            with self.subTest(word=expected):
                choices, _ = dictionary.recognize([KEYS[c] for c in keys])
                self.assertEqual(choices[0], expected)

    def test_legacy_layout(self):
        p = layout.read(layout.DEFAULT)
        legacy = {
            "nome": p["name"],
            "letras": p["letters"],
            "simbolos": p["symbols"],
            "dj": p["dj"],
        }
        self.assertEqual(layout.validate(legacy), p)
        self.assertIn("nome", legacy)
        with self.assertRaises(ValueError):
            layout.validate({**legacy, "name": "mixed"})
