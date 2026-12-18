import os
import unittest
from pathlib import Path
from unittest.mock import patch

from gestos import KEYS, Dictionary, fold
from modelo import bias
from touchpad import BTN_TOUCH, EVENT, Frames, Pad


def setUpModule():
    global dictionary
    dictionary = Dictionary(extra=Path(os.devnull))


class Recognition(unittest.TestCase):
    def test_paths(self):
        for word in [
            "olá",
            "meu",
            "nome",
            "bom",
            "qual",
            "seu",
            "você",
            "amanhã",
            "bem",
            "obrigado",
            "dia",
        ]:
            with self.subTest(word=word):
                points = [KEYS[c] for c in fold(word)]
                choices, tap = dictionary.recognize(points)
                self.assertFalse(tap)
                self.assertEqual(choices[0], word)
                self.assertEqual(
                    dictionary.recognize([pt for pt in points for _ in range(4)])[0],
                    choices,
                )

    def test_local_vocabulary(self):
        for word in (
            "ação",
            "regulamentação",
            "comunicação",
            "tmj",
            "blz",
            "tbm",
            "vc",
            "hj",
            "vlw",
        ):
            points = [KEYS[c] for c in fold(word)]
            self.assertEqual(dictionary.recognize(points)[0][0], word)

    def test_context_and_repeat(self):
        points = [KEYS[c] for c in "avo"]
        with patch.dict(dictionary.context, {"meu": bias({"avô": 10})}):
            self.assertEqual(dictionary.recognize(points)[0][0], "avó")
            self.assertEqual(dictionary.recognize(points, previous="meu")[0][0], "avô")
        points = [KEYS[c] for c in "presa"]
        self.assertEqual(dictionary.recognize(points, repeated="s")[0][0], "pressa")

    def test_taps(self):
        words, tap = dictionary.recognize([(2.5, 0.5), (2.55, 0.54)])
        self.assertTrue(tap)
        self.assertEqual(words[:2], ["e", "é"])
        self.assertIn("ç", dictionary.recognize([KEYS["c"]])[0])


class Events(unittest.TestCase):
    def setUp(self):
        self.frames = Frames([(0, 0, 3675), (0, 0, 2261)])

    def test_touch(self):
        f = self.frames.feed
        f(1, BTN_TOUCH, 1)
        f(3, 0, 1837)
        f(3, 1, 1130)
        kind, point = f(0, 0, 0)
        self.assertEqual(kind, "point")
        self.assertAlmostEqual(point[0], 5, places=2)
        self.assertAlmostEqual(point[1], 1.5, places=2)
        f(1, BTN_TOUCH, 0)
        self.assertEqual(f(0, 0, 0), ("end", None))
        self.assertIsNone(f(0, 0, 0))

    def test_cancel(self):
        f = self.frames.feed
        f(1, BTN_TOUCH, 1)
        f(0, 0, 0)
        f(1, 333, 1)
        self.assertIsNone(f(0, 0, 0))
        f(1, 333, 0)
        self.assertIsNone(f(0, 0, 0))
        f(1, BTN_TOUCH, 0)
        self.assertEqual(f(0, 0, 0), ("cancel", None))
        with self.assertRaises(OSError):
            f(0, 3, 0)


class PipePad(Pad):
    def __init__(self, grab):
        self.fd, self.writer = os.pipe2(os.O_NONBLOCK)
        self.frames = Frames([(0, 0, 10000), (0, 0, 3000)])

    def send(self, t, c, v):
        os.write(self.writer, EVENT.pack(0, 0, t, c, v))

    def close(self):
        os.close(self.writer)
        super().close()


@unittest.skipUnless(os.getenv("DISPLAY"), "Requer tela X ou Xvfb")
class Window(unittest.TestCase):
    def test_editor(self):
        import decifre

        with patch.object(decifre, "Pad", PipePad):
            root = decifre.tk.Tk()
            ui = decifre.App(root, dictionary)
            self.addCleanup(ui.close)
            root.update()
            root.focus_force()
            ui.editor.focus_set()
            root.update()
            ui.editor.event_generate("<F8>")
            pad = ui.pad
            for w in ["olá", "bom", "dia"]:
                pad.send(1, BTN_TOUCH, 1)
                for ch in fold(w):
                    x, y = KEYS[ch]
                    pad.send(3, 0, round(400 + x * 920))
                    pad.send(3, 1, round(120 + y * 920))
                    pad.send(0, 0, 0)
                pad.send(1, BTN_TOUCH, 0)
                pad.send(0, 0, 0)
                root.update()
            self.assertEqual(
                ui.editor.get("1.0", "end-1c"), "Olá bom dia"
            )
            ui.editor.event_generate("<Escape>")
            self.assertIsNone(pad.fd)
            ui.editor.event_generate("<F8>")
            pad = ui.pad
            root.event_generate("<FocusOut>")
            root.update()
            self.assertIsNone(pad.fd)
            ui.editor.edit_undo()
            self.assertEqual(ui.editor.get("1.0", "end-1c"), "Olá bom")


if __name__ == "__main__":
    unittest.main()
