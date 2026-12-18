import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import modos


class TestModes(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.start_patch(patch.dict(os.environ, NIRI_SOCKET="teste"))
        self.start_patch(patch.object(modos, "CONFIG", Path(temp.name) / "pad.kdl"))
        self.start_patch(patch.object(modos, "STATE", Path(temp.name) / "estado"))
        self.pad = self.start_patch(patch("modos.Pad"))
        self.run = self.start_patch(patch("modos.subprocess.run"))
        self.keyboard = Mock()
        self.controller = modos.Modes(self.keyboard)
        self.controller.start()

    def start_patch(self, mock):
        self.addCleanup(mock.stop)
        return mock.start()

    def test_shortcuts(self):
        change = self.controller.change
        self.assertEqual(change("--estado"), "swipe")
        self.assertEqual(modos.CONFIG.read_text(), modos.OFF)
        self.assertEqual(change("--trocar"), "ponteiro")
        self.pad.return_value.close.assert_called_once()
        self.assertIsNone(self.controller.pad)
        self.assertNotIn("off", modos.CONFIG.read_text())
        self.assertEqual(change("--alternar"), "desligado")
        self.assertEqual(modos.CONFIG.read_text(), modos.OFF)
        self.assertEqual(change("--trocar"), "ponteiro")
        self.assertEqual(change("--trocar"), "swipe")
        self.assertEqual(change("--alternar"), "desligado")
        self.assertEqual(change("--alternar"), "swipe")
        self.assertEqual(self.keyboard.clear.call_count, 7)

    def test_failed_grab(self):
        self.controller.change("--ponteiro")
        self.pad.side_effect = OSError()
        with self.assertRaises(OSError):
            self.controller.change("--trocar")
        self.assertEqual(self.controller.mode, "ponteiro")
        self.assertNotIn("off", modos.CONFIG.read_text())

    def test_failed_reload(self):
        self.run.side_effect = OSError()
        with self.assertRaises(OSError):
            self.controller.change("--trocar")
        self.assertEqual(self.controller.mode, "swipe")
        self.assertEqual(modos.CONFIG.read_text(), modos.OFF)
        self.pad.return_value.close.assert_not_called()

    def test_restore(self):
        self.controller.change("--ponteiro")
        self.controller.change("--alternar")
        other = modos.Modes(Mock())
        other.start()
        self.assertEqual(other.mode, "desligado")
        self.assertEqual(other.change("--alternar"), "ponteiro")
        os.environ["NIRI_SOCKET"] = "novo"
        new_session = modos.Modes(Mock())
        new_session.start()
        self.assertEqual(new_session.mode, "swipe")

    def test_dj(self):
        change = self.controller.change
        self.assertEqual(change("--duplo"), "dj")
        self.pad.assert_called_once()
        self.pad.return_value.close.assert_not_called()
        self.assertEqual(change("--alternar"), "desligado")
        self.assertEqual(change("--alternar"), "dj")
        self.assertEqual(change("--trocar"), "swipe")
        self.assertEqual(change("--trocar"), "ponteiro")
        self.assertEqual(change("--duplo"), "dj")
        restored = modos.Modes(Mock())
        restored.start()
        self.assertEqual(restored.mode, "dj")
        self.assertEqual(restored.change("--duplo"), "ponteiro")
