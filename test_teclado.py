import unittest
from unittest.mock import Mock, patch

from teclado import Keyboard


class TestKeyboard(unittest.TestCase):
    def setUp(self):
        self.lex = Mock()
        self.lex.recognize.return_value = (["olá"], False)
        self.keyboard = Keyboard(self.lex)
        for name, value in (("focus", 41), ("unlocked", True), ("type_text", None)):
            mock = patch("teclado." + name, return_value=value)
            setattr(self, name, mock.start())
            self.addCleanup(mock.stop)

    def gesture(self, end="end", point=(5, 1)):
        self.keyboard.feed("point", point)
        self.keyboard.feed(end, None)

    def test_word(self):
        self.gesture()
        self.type_text.assert_called_once_with("olá ", 41)

    def test_tap(self):
        self.lex.recognize.return_value = (["a"], True)
        self.gesture()
        self.type_text.assert_called_once_with("a", 41)

    def test_focus(self):
        self.focus.side_effect = [1, 2, None]
        self.gesture()
        self.gesture()
        self.type_text.assert_not_called()

    def test_cancel_or_lock(self):
        self.gesture("cancel")
        self.unlocked.side_effect = [False, True, False]
        self.gesture()
        self.gesture()
        self.type_text.assert_not_called()
