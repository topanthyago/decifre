import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch

from acoes import DEFAULTS
from edicao import ALT, zone
from gestos import KEYS
from modelo import load, save
from modos import Modes
from superficie import Surface
from teclado import Keyboard


def sensor(point):
    if isinstance(point, str):
        x, y = KEYS[point]
        return 117 * (0.04 + 0.092 * x), 72 * (0.04 + 0.92 * y / 3)
    return tuple(c - 1.5 for c in point)


class Editing(unittest.TestCase):
    def setUp(self):
        self.d = Mock()
        self.d.recognize.return_value = (["olá", "olha", "ola", "olga"], False)
        self.k = Keyboard(self.d)
        self.view, self.mouse = Mock(), Mock()
        self.s = Surface(
            self.k, self.mouse, DEFAULTS.copy(), self.view, lambda: True, Mock()
        )
        for name, result in [
            ("type_text", None),
            ("send_keys", None),
            ("focus", 41),
            ("unlocked", True),
        ]:
            obj = patch("teclado." + name, return_value=result)
            setattr(self, name, obj.start())
            self.addCleanup(obj.stop)

    def touch(self, *pts, duration=0.12, click=False):
        for i, p in enumerate(pts):
            self.s.feed(0.02 * i, {1: sensor(p)}, click)
        self.s.feed(duration, {}, False)

    def test_centers(self):
        for letter in KEYS:
            self.assertIsNone(zone(sensor(letter)))
        for x, key in [(17, "1"), (34, "2"), (68, "3"), (102, "back")]:
            self.assertEqual(zone(sensor((x, 9))), key)
        for x, key in [(10, ","), (20, "space"), (99, "space"), (100, ".")]:
            self.assertEqual(zone(sensor((x, 66))), key)

    def test_keys(self):
        for x, y, name in [
            (5, 41, "Tab"),
            (115, 41, "Shift+Return"),
            (109, 58, "Return"),
            (111, 5, "BackSpace"),
        ]:
            self.touch((x, y))
            self.send_keys.assert_called_with(name, 1, 41)
        for x, text in [(10, ","), (60, " "), (109, ".")]:
            self.touch((x, 70))
            self.type_text.assert_called_with(text, 41)

    def test_escape_corner_and_tab(self):
        self.assertEqual(zone(sensor((11.99, 9))), "escape")
        self.assertEqual(zone(sensor((12, 9))), "1")
        self.assertIsNone(zone(sensor((6, 9.01))))
        for click, duration in [(False, 0.1), (True, 0.1), (False, 0.7)]:
            self.touch((6, 4.5), click=click, duration=duration)
            self.touch((5, 41), click=click, duration=duration)
        self.assertEqual(
            self.send_keys.call_args_list,
            [call("Escape", 1, 41), call("Tab", 1, 41)] * 3,
        )
        self.type_text.assert_not_called()

    def test_tab_cycles_and_preserves_expiry(self):
        self.touch("o", "l", "a")
        deadline = self.k.expires
        self.k.context_until = 0
        for previous, replacement in [
            ("olá ", "olha "),
            ("olha ", "ola "),
            ("ola ", "olga "),
            ("olga ", "olá "),
        ]:
            old_ticket = self.k.ticket
            self.touch((5, 41))
            self.send_keys.assert_called_with(
                "BackSpace", len(previous), 41, replacement
            )
            self.assertEqual(self.k.previous, replacement)
            self.assertEqual(self.k.expires, deadline)
            self.assertNotEqual(self.k.ticket, old_ticket)
        self.assertEqual(self.k.alternatives, ["olha ", "ola ", "olga "])
        self.touch((5, 41))
        self.touch((17, 5))
        self.send_keys.assert_called_with("BackSpace", 5, 41, "ola ")

    def test_tab_app_completion(self):
        for change in ["click", "expiry", "focus"]:
            self.focus.return_value = 41
            self.touch("o", "l", "a")
            if change == "expiry":
                self.k.expires = 0
            if change == "focus":
                self.focus.return_value = 42
            self.touch((5, 41), click=change == "click")
            self.send_keys.assert_called_once_with("Tab", 1, self.focus.return_value)
            self.assertFalse(self.k.alternatives)
            self.send_keys.reset_mock()

    def test_tab_accent_and_escape(self):
        self.d.recognize.return_value = (["a", "á"], True)
        self.touch("a")
        self.touch((5, 41))
        self.send_keys.assert_called_once_with("BackSpace", 1, 41, "á")
        self.touch((6, 4.5))
        self.assertFalse(self.k.alternatives)
        self.send_keys.assert_called_with("Escape", 1, 41)

    def test_escape_respects_focus(self):
        self.s.feed(0, {1: sensor((6, 4.5))}, False)
        self.focus.return_value = 42
        self.s.feed(0.7, {}, False)
        self.send_keys.assert_not_called()

    def test_back_hold(self):
        with patch("superficie.time.monotonic", return_value=10) as clock:
            self.s.feed(0, {1: sensor((111, 5))}, False)
            clock.return_value = 10.44
            self.s.tick()
            self.send_keys.assert_not_called()
            for moment in [10.46, 10.57, 10.68]:
                clock.return_value = moment
                self.s.tick()
                self.s.tick()
            self.s.feed(0.72, {}, False)
            clock.return_value = 12
            self.s.tick()
        self.assertEqual(self.send_keys.call_args_list, [call("BackSpace", 1, 41)] * 3)

    def test_back_click_only_once(self):
        for i, pressed in enumerate((False, True, True, False)):
            self.s.feed(0.04 * i, {1: sensor((111, 5))}, pressed)
        self.s.feed(0.7, {}, False)
        self.s.tick()
        self.send_keys.assert_called_once_with("Ctrl+BackSpace", 1, 41)

    def test_back_cancel(self):
        for change in ("focus", "lock", "finger", "move", "click", "training"):
            self.s.training = change == "training"
            self.focus.return_value = 41
            self.unlocked.return_value = True
            self.send_keys.reset_mock()
            contact = {1: sensor((111, 5))}
            self.s.feed(0, contact, False)
            self.s.deadline = 1
            self.s.tick()
            if change == "focus":
                self.focus.return_value = 42
            elif change == "lock":
                self.unlocked.return_value = False
            elif change == "finger":
                self.s.feed(0.51, {**contact, 2: sensor("e")}, False)
            elif change == "move":
                self.s.feed(0.51, {1: sensor("p")}, False)
            elif change == "click":
                self.s.feed(0.51, contact, True)
            if self.s.deadline:
                self.s.deadline = 1
            self.s.tick()
            self.s.feed(0.72, {}, False)
            expected = [] if change == "training" else [call("BackSpace", 1, 41)]
            if change == "click":
                expected.append(call("Ctrl+BackSpace", 1, 41))
            self.assertEqual(self.send_keys.call_args_list, expected, change)

    def test_case(self):
        self.touch((11, 58))
        self.touch("o", "l", "a")
        self.type_text.assert_called_with("Olá ", 41)
        self.assertEqual(self.k.case, "")
        self.touch((11, 58), duration=0.55)
        for _ in range(2):
            self.touch("o", "l", "a")
            self.type_text.assert_called_with("OLÁ ", 41)
        self.touch((11, 58))
        self.assertEqual(self.k.case, "")

    def test_turns_without_lifting(self):
        self.touch((110, 70), (98, 70), (98, 51), (98, 57), (106, 57))
        self.assertEqual(
            self.send_keys.call_args_list,
            [
                call("Left", 3, 41),
                call("Up", 3, 41),
                call("Down", 1, 41),
                call("Right", 2, 41),
            ],
        )
        self.type_text.assert_not_called()

    def test_correction(self):
        for i, x in enumerate([17, 51, 85]):
            self.touch("o", "l", "a")
            self.touch((x, 4))
            self.send_keys.assert_called_with(
                "BackSpace", 4, 41, ["olha ", "ola ", "olga "][i]
            )
            self.touch((110, 70))
            self.send_keys.assert_called_with("BackSpace", 1, 41, ". ")

    def test_focus_and_expiry(self):
        self.touch("o", "l", "a")
        self.focus.return_value = 44
        self.touch((17, 5))
        self.touch("o", "l", "a")
        self.k.expires = 1
        self.touch((17, 5))
        self.send_keys.assert_not_called()

    def test_noctalia(self):
        c = Modes(self.k, self.s)
        c.mode = "swipe"
        self.touch("o", "l", "a")
        c.change("--escolher:2:obsoleto")
        self.send_keys.assert_not_called()
        command = "--escolher:2:" + self.k.ticket
        c.change(command)
        c.change(command)
        self.send_keys.assert_called_once_with("BackSpace", 4, 41, "ola ")

    def test_secondary(self):
        for key, value in ALT.items():
            for click in (True, False):
                self.touch(key, duration=0.65, click=click)
                self.type_text.assert_called_with(value, 41)
        self.assertEqual(self.type_text.call_count, 52)
        self.d.recognize.assert_not_called()

    def test_click_space(self):
        self.touch((52, 70), click=True)
        self.type_text.assert_not_called()
        self.touch("o", "l", "a")
        for pressed in [False, True, True, False]:
            self.s.feed(0.12, {1: sensor((60, 71))}, pressed)
        self.s.feed(0.2, {}, False)
        self.type_text.assert_called_once_with("olá ", 41)
        self.send_keys.assert_called_once_with("BackSpace", 4, 41, "ola ")

    def test_space_chord(self):
        a = {1: sensor((60, 70))}
        self.s.feed(0, a, False)
        self.s.tick()
        for i, key in enumerate("qpxc"):
            self.s.feed(0.4 + i, {**a, 2: sensor(key)}, False)
            self.s.feed(0.6 + i, a, False)
        self.s.feed(5, {}, False)
        self.assertEqual(self.type_text.call_args_list, [call(c, 41) for c in "10?/"])
        self.mouse.move.assert_not_called()
        self.mouse.scroll.assert_not_called()
        self.touch("q")
        self.d.recognize.assert_called_once()

    def test_training(self):
        self.s.training = True
        self.touch((6, 4.5))
        self.touch((5, 41), click=True)
        self.touch((5, 41), duration=0.6)
        self.touch("c", click=True)
        self.touch((51, 70), click=True)
        self.touch((60, 70), (40, 70), (40, 20))
        self.touch((110, 58))
        self.send_keys.assert_not_called()
        self.type_text.assert_not_called()

    def test_repeat(self):
        for t, c in [(0, "p"), (0.09, "r"), (0.14, "e"), (0.2, "s"), (0.45, "a")]:
            self.s.feed(t, {1: sensor(c)}, False)
        self.s.feed(0.50, {}, False)
        self.assertEqual(self.d.recognize.call_args.args[1], {"s"})

    def test_training_files(self):
        with tempfile.TemporaryDirectory() as name:
            p = Path(name) / "texto.txt"
            f = Path(name) / "model.json"
            p.write_text("meu avô\n" * 5 + "avulso\n")
            save([p], f)
            self.assertEqual(load(f), ({"meu": 5, "avô": 5}, {"meu": {"avô": 5}}))
            self.assertEqual(f.stat().st_mode & 0o777, 0o600)
