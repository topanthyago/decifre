import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from acoes import DEFAULTS, adjust, preferences
from contatos import Contacts, keypoint
from superficie import Surface
from touchpad import BTN_TOUCH, Frames


class TestContacts(unittest.TestCase):
    def test_multitouch(self):
        with (
            patch("contatos.axis", side_effect=[(0, 0, 4), (0, 0, 3675), (0, 0, 2261)]),
            patch("contatos.fcntl.ioctl"),
        ):
            c = Contacts(1)
        for code, val in [
            (57, 10),
            (53, 3675),
            (54, 2261),
            (47, 1),
            (57, 11),
            (53, 0),
            (54, 0),
        ]:
            c.feed(3, code, val)
        self.assertEqual(c.feed(0, 0, 0), ({10: (117, 72), 11: (0, 0)}, False))
        c.feed(3, 57, -1)
        self.assertEqual(c.feed(0, 0, 0)[0], {10: (117, 72)})
        with self.assertRaises(OSError):
            c.feed(0, 3, 0)

    def test_equivalence(self):
        f = Frames([(0, 0, 3675), (0, 0, 2261)])
        f.feed(1, BTN_TOUCH, 1)
        for x, y in [(0, 0), (122, 333), (1837, 1130), (3675, 2261)]:
            f.feed(3, 0, x)
            f.feed(3, 1, y)
            old = f.feed(0, 0, 0)[1]
            for a, b in zip(old, keypoint((x * 117 / 3675, y * 72 / 2261))):
                self.assertAlmostEqual(a, b)


class TestSurface(unittest.TestCase):
    def setUp(self):
        self.k, self.p, self.v, self.a = Mock(), Mock(), Mock(), Mock()
        self.allowed = Mock(return_value=True)
        self.s = Surface(self.k, self.p, DEFAULTS.copy(), self.v, self.allowed, self.a)
        self.p.reset_mock()

    def send(self, t, x=40, y=35, gap=32, down=False):
        self.s.feed(t, {2: (x - gap / 2, y), 7: (x + gap / 2, y)}, down)

    def lift(self, t=0.23):
        self.s.feed(t, {}, False)

    def test_switch_once(self):
        self.s.feed(0, {2: (25, 32)}, False)
        self.send(0.04)
        self.send(0.11, x=64)
        self.a.assert_not_called()
        self.s.feed(0.16, {7: (80, 35)}, False)
        self.s.feed(0.20, {7: (88, 35)}, False)
        self.lift()
        self.a.assert_called_once_with("right")
        self.assertFalse(any(c.args[0] == "end" for c in self.k.feed.call_args_list))

    def test_directions(self):
        for dx, dy, action in [
            (-18, 0, "left"),
            (0, -20, "up"),
            (0, 20, "down"),
            (20, 20, "center"),
            (20, -20, "apps"),
            (-20, 20, "clip"),
            (-20, -20, "overview"),
        ]:
            self.send(0)
            self.send(0.1, 40 + dx, 35 + dy)
            self.lift()
            self.a.assert_called_once_with(action)
            self.a.reset_mock()

    def test_pinch(self):
        for gap, action in [(15, "overview"), (56, "apps")]:
            self.send(0)
            self.send(0.1, gap=gap)
            self.lift()
            self.a.assert_called_once_with(action)
            self.a.reset_mock()
        self.p.move.assert_not_called()
        self.p.scroll.assert_not_called()

    def test_pointer(self):
        self.send(0, gap=18)
        self.send(0.05, x=45, gap=28, down=True)
        self.lift()
        self.p.move.assert_called_once_with(80, 0)
        self.p.click.assert_not_called()
        self.p.drag.assert_any_call(True)
        self.p.drag.assert_called_with(False)
        self.a.assert_not_called()

    def test_click(self):
        self.send(0, gap=19)
        self.lift()
        self.p.click.assert_called_once_with()
        self.p.click.reset_mock()
        self.send(0)
        self.lift()
        self.p.click.assert_called_once_with(right=True)

    def test_late_second(self):
        self.s.feed(0, {2: (25, 32)}, False)
        self.send(0.32, gap=18)
        self.lift(0.4)
        self.p.click.assert_not_called()

    def test_scroll(self):
        self.send(0, gap=54)
        self.send(0.08, y=21, gap=45)
        self.lift()
        self.p.scroll.assert_called_once_with(0, 84)
        self.p.scroll_end.assert_called_once()
        self.a.assert_not_called()

    def test_cancel(self):
        self.send(0)
        self.send(0.12, x=60)
        self.s.feed(0.18, {1: (2, 3), 2: (2, 3), 7: (4, 5)}, False)
        self.lift()
        self.a.assert_not_called()
        self.k.feed.assert_not_called()

    def test_lock(self):
        self.send(0)
        self.send(0.1, x=22)
        self.allowed.return_value = False
        self.lift()
        self.a.assert_not_called()

    def test_training(self):
        self.s.training = True
        self.s.feed(0, {2: (25, 32)}, False)
        self.lift()
        for gap in [17, 36, 60]:
            self.send(0, gap=gap)
            self.send(0.1, x=65, gap=gap, down=True)
            self.lift()
        self.a.assert_not_called()
        self.k.feed.assert_not_called()
        self.p.move.assert_not_called()
        self.p.scroll.assert_not_called()
        self.p.click.assert_not_called()
        self.v.show.assert_called()

    def test_disabled(self):
        self.s.settings["gestures"] = False
        self.send(0, gap=18)
        self.send(0.1, x=65, gap=18)
        self.lift()
        self.p.move.assert_not_called()
        self.s.feed(1, {7: (23, 32)}, False)
        self.lift(1.2)
        self.k.feed.assert_called_with("end", None)

    def test_preferences(self):
        with (
            tempfile.TemporaryDirectory() as root,
            patch("acoes.PREFS", Path(root) / "gestos.json"),
        ):
            s = preferences()
            adjust(s, "--ajuste:near:+")
            adjust(s, "--ajuste:n:+")
            self.assertEqual(preferences()["near"], 25)
            self.assertNotEqual(preferences()["n"], "up")
            with self.assertRaises(ValueError):
                adjust(s, "--ajuste:unknown:+")
            adjust(s, "--padrao")
            self.assertEqual(preferences(), DEFAULTS)
