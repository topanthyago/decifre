import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

import layout


class LayoutTests(unittest.TestCase):
    def setUp(self):
        self.data = layout.read(layout.DEFAULT)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "layout.json"

    def test_samples(self):
        for path in layout.DEFAULT.parent.glob("*.json"):
            with self.subTest(path=path):
                layout.read(path)

    def test_invalid_does_not_replace(self):
        layout.install(self.data, self.path)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        for update in [
            {"dj": "1111SL5678"},
            {"letras": ["qwertyuiop", "asdfghjkl", "zxcvbnj"]},
            {"simbolos": ["1234567890", "abcdefghi", "ab cd12"]},
            {"letras": None},
            {"nome": ""},
            {"dj": 23},
            {"campo": True},
        ]:
            with self.subTest(update=update), self.assertRaises(ValueError):
                layout.install({**self.data, **update}, self.path)
            self.assertEqual(layout.read(self.path), self.data)

    def test_fallback(self):
        self.path.write_text("invalid")
        with patch.dict(os.environ, DECIFRE_LAYOUT=str(self.path)), patch("sys.stderr"):
            self.assertEqual(layout.active(), self.data)
        self.path.write_bytes(b" " * 16385)
        with self.assertRaises(ValueError):
            layout.read(self.path)

    def test_preview_runtime_and_symbol(self):
        profile = layout.read(layout.DEFAULT.with_name("qwertz.json"))
        profile["dj"] = "8765LS4321"
        profile["simbolos"][2] = "_+-*/:;"
        layout.install(profile, self.path)
        code = """
from gestos import KEYS, nearest
from edicao import ALT
from controladora import Controller, zone
assert nearest((5.5, .5)) == "z"
assert KEYS["y"] == (2, 2.5)
assert ALT["y"] == "_"
assert zone(10, 15, 3) == (3, "pad8")
assert Controller(None).state()["bank"][4] == "loop"
"""
        subprocess.run(
            [sys.executable, "-c", code],
            check=True,
            cwd=layout.DEFAULT.parents[1],
            env={**os.environ, "DECIFRE_LAYOUT": str(self.path)},
        )

    def test_svg_size(self):
        for path in (layout.DEFAULT.parent / "svg").glob("*.svg"):
            svg = ElementTree.parse(path).getroot()
            self.assertEqual((svg.get("width"), svg.get("height")), ("120mm", "75mm"))
            self.assertIsNone(svg.find(".//{*}script"))

    def test_builtin_template(self):
        html = (layout.DEFAULT.parents[1] / "molde.html").read_text(encoding="utf8")
        data = html.split("const standard = ", 1)[1].split("\n", 1)[0]
        self.assertEqual(json.loads(data.removesuffix(";")), self.data)
