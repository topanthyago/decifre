import math
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import Mock, patch

from acoes import DEFAULTS
from controladora import CC, EXPRESSION, NOTES, Controller, zone
from gestos import KEYS
from superficie import Surface
from teclado import Keyboard


def sensor(x, y):
    return x - 1.5, y - 1.5


class TestController(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.dj = Controller(lambda *msg: self.events.append(msg))

    def test_paper(self):
        for k, key in zip(
            "qwertyuiop",
            (
                "pad1",
                "pad2",
                "pad3",
                "pad4",
                "sync",
                "loop",
                "pad5",
                "pad6",
                "pad7",
                "pad8",
            ),
        ):
            x, y = KEYS[k]
            self.assertEqual(
                zone(
                    1.5 + 117 * (0.04 + 0.092 * x), 1.5 + 72 * (0.04 + 0.92 * y / 3), 2
                ),
                (2, key),
            )
        for i, x in enumerate((17, 51, 85, 111)):
            self.assertEqual(zone(x, 5, 0), (i, "select"))
            self.assertEqual(zone(92, 29 + i * 10.5, 2), (i, "play"))
            self.assertEqual(zone(110, 29 + i * 10.5, 2), (i, "cue"))

    def test_deck_switch_during_contact(self):
        pad = sensor(11, 10)
        self.dj.feed({0: pad, 1: sensor(111, 4)}, False)
        self.assertEqual(self.events[0], (0x93, 36, 127))
        self.dj.feed({0: pad, 2: sensor(51, 4), 3: sensor(90, 29)}, False)
        self.assertEqual(self.dj.selected, 1)
        self.assertIn((0x90, 44, 127), self.events)
        self.dj.feed({4: pad}, False)
        self.assertIn((0x93, 36, 0), self.events)
        self.assertIn((0x91, 36, 127), self.events)
        self.dj.cancel()
        self.assertEqual(self.dj.state()["down"], [])
        self.assertEqual(self.events[-2:], [(0x91, 36, 0), (0xB1, 20, 0)])

    def test_expression_without_retrigger(self):
        self.dj.feed({3: sensor(115, 22)}, False)
        self.dj.feed({3: sensor(115, 22)}, True)
        self.dj.feed({3: sensor(50, 15)}, False)
        self.dj.feed({3: sensor(50, 15), 4: sensor(115, 15)}, False)
        self.dj.feed({4: sensor(115, 15)}, False)
        self.dj.cancel()
        notes = [e for e in self.events if e[0] == 144]
        self.assertEqual(notes, [(144, 43, 18), (144, 43, 0)])
        self.assertIn((176, 27, 127), self.events)

    def test_spin(self):
        for angle in range(0, 361, 5):
            a = math.radians(angle)
            self.dj.feed(
                {1: sensor(35 + 16 * math.cos(a), 45 + 16 * math.sin(a))}, False
            )
        self.dj.cancel()
        self.assertEqual(self.events[0], (144, 48, 127))
        self.assertEqual(self.events[-1], (144, 48, 0))
        self.assertAlmostEqual(sum(e[2] - 64 for e in self.events[1:-1]), 360, delta=1)
        self.assertTrue(all(0 < e[2] <= 127 for e in self.events[1:-1]))

    def test_mixer(self):
        self.dj.feed(
            {
                1: sensor(51, 5),
                2: sensor(5, 45),
                3: sensor(64, 25),
                4: sensor(74, 45),
                5: sensor(60, 70),
            },
            False,
        )
        self.assertCountEqual(
            self.events, [(177, 16, 64), (177, 7, 127), (177, 18, 64), (176, 8, 64)]
        )
        self.dj.feed({3: sensor(100, 70)}, False)
        self.assertEqual(self.events[-1], (177, 7, 0))

    def test_lock_releases_midi(self):
        view, keyboard, pointer, midi = Mock(mode="dj"), Mock(), Mock(), Mock()
        s = Surface(
            keyboard,
            pointer,
            DEFAULTS,
            view,
            Mock(side_effect=[True, False]),
            Mock(),
            midi,
        )
        s.feed(1, {0: sensor(20, 35)}, False)
        s.feed(1.5, {0: sensor(35, 55)}, False)
        midi.send.assert_called_with(144, 48, 0)
        keyboard.feed.assert_not_called()
        pointer.move.assert_not_called()

    def test_bindings(self):
        self.assertTrue(
            set(EXPRESSION.values()).isdisjoint(set(CC.values()) | set(NOTES.values()))
        )
        controls = ET.parse(
            Path(__file__).parent / "midi" / "Decifre DJ.midi.xml"
        ).findall(".//control")
        bindings = {
            (int(c.findtext("status"), 0), int(c.findtext("midino"), 0)): c
            for c in controls
        }
        self.assertEqual(len(bindings), len(controls))
        for deck in range(4):
            for name, note in NOTES.items():
                self.assertIn(
                    f"[Channel{deck + 1}]",
                    bindings[(144 + deck, note)].findtext("group"),
                )
            for name, cc in CC.items():
                if name != "cross":
                    self.assertIn(
                        f"[Channel{deck + 1}]",
                        bindings[(176 + deck, cc)].findtext("group"),
                    )
        self.assertEqual(bindings[176, 8].findtext("key"), "crossfader")

    @patch("teclado.send_keys")
    @patch("teclado.type_text")
    @patch("teclado.unlocked", return_value=True)
    @patch("teclado.focus", return_value=(100, None))
    @patch("teclado.time.monotonic")
    def test_correction_time(self, clock, focus, allowed, typed, sent):
        k = Keyboard(Mock())
        k.dictionary.recognize.return_value = (["olá", "olha"], False)
        for key in [".", "1"]:
            clock.return_value = 100
            k.feed("point", (1, 1))
            k.feed("end", None)
            self.assertEqual(k.expires, 118)
            clock.return_value = 115
            k.target = k.owner
            k.edit(key)
            if key == ".":
                typed.assert_called_with(".", (100, None))
                sent.assert_not_called()
            else:
                sent.assert_called_once_with("BackSpace", 4, (100, None), "olha ")
