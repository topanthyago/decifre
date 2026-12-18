"""Four decks on a 120 × 75 mm sheet. Each control stays assigned until release."""

import math
import sys
from dataclasses import dataclass

import rtmidi

from language import tr
from layout import PROFILE

BANK = tuple({"S": "sync", "L": "loop"}.get(c, "pad" + c) for c in PROFILE["dj"])

PORT = "Decifre DJ"
NOTES = {
    **{f"pad{i + 1}": 36 + i for i in range(8)},
    "play": 44,
    "cue": 45,
    "sync": 46,
    "fone": 47,
    "vinyl": 48,
    "loop": 49,
    "fx": 50,
}
# Keep CC and note numbers distinct for OpenDJ lookup.
EXPRESSION = {f"pad{i + 1}": 20 + i for i in range(8)}
CC = {"volume": 7, "pitch": 16, "vinyl": 17, "cross": 8, "filter": 18}


class Midi:
    def __init__(self, name=PORT):
        self.name = name
        self.out = None
        self.open()

    def open(self):
        if self.out is None:
            try:
                out = rtmidi.MidiOut(rtapi=rtmidi.API_LINUX_ALSA, name=self.name)
                out.open_virtual_port(self.name)
                self.out = out
            except (RuntimeError, rtmidi.RtMidiError) as error:
                print(
                    tr(f"MIDI unavailable: {error}", f"MIDI indisponível: {error}"),
                    file=sys.stderr,
                )
        return self.out is not None

    def send(self, status, number, value):
        if self.out:
            try:
                self.out.send_message([status, number, value])
            except (RuntimeError, rtmidi.RtMidiError) as error:
                self.close()
                raise OSError(tr("Lost MIDI output", "Saída MIDI perdida")) from error

    def close(self):
        if self.out:
            self.out.close_port()
            self.out = None


def zone(x, y, deck):
    """The four transport rows stay fixed across deck changes."""
    if y < 9:
        return min(3, int(x // 34)), "select"
    if y < 24:
        cuts = (17, 28, 39, 49, 60, 71, 81, 92, 103)
        return deck, BANK[sum(x >= edge for edge in cuts)]
    if y >= 66:
        if 20 <= x < 100:
            return 0, "cross"
        return deck, "fone" if x < 20 else "fx"
    if x >= 81:
        return int((y - 24) // 10.5), "play" if x < 100 else "cue"
    if x >= 60:
        return deck, "volume" if x < 71 else "filter"
    return deck, "pitch" if x < 10 else "vinyl"


def scale(v):
    return min(127, max(0, round(v * 127)))


@dataclass
class Touch:
    deck: int
    key: str
    angle: float | None = None
    residual: float = 0
    value: int = -1


class Controller:
    def __init__(self, send):
        self.send = send
        self.touches = {}
        self.values = {}
        self.rotation = [0] * 4
        self.selected = 0

    def state(self):
        return {
            "selected": self.selected,
            "bank": BANK,
            "values": self.values,
            "rotation": self.rotation,
            "down": [str(t.deck) + t.key for t in self.touches.values()],
        }

    def release(self, finger):
        touch = self.touches.pop(finger)
        deck, key = touch.deck, touch.key
        if key in NOTES:
            self.send(0x90 + deck, NOTES[key], 0)
        if key.startswith("pad"):
            self.send(0xB0 + deck, EXPRESSION[key], 0)
            self.values.pop(str(deck) + key, None)

    def cancel(self):
        for finger in list(self.touches):
            self.release(finger)

    def feed(self, points, pressed):
        for finger in self.touches.keys() - points.keys():
            self.release(finger)
        # Process selection first even when two fingers land in the same frame.
        for finger, (sx, sy) in points.items():
            if finger not in self.touches and sy + 1.5 < 9:
                self.selected, _ = zone(sx + 1.5, sy + 1.5, self.selected)
                self.touches[finger] = Touch(self.selected, "select")
        for finger, (sx, sy) in points.items():
            x, y = sx + 1.5, sy + 1.5
            if finger not in self.touches:
                deck, key = zone(x, y, self.selected)
                if any((v.deck, v.key) == (deck, key) for v in self.touches.values()):
                    # Never reassign the second finger when the first one lifts.
                    key = "ignore"
                self.touches[finger] = Touch(deck, key)
            touch = self.touches[finger]
            deck, key = touch.deck, touch.key
            if key in ("ignore", "select"):
                continue
            pad = key.startswith("pad")
            intensity = (
                127 if pressed and len(points) == 1 else max(1, scale((24 - y) / 14))
            )
            if touch.value < 0 and key in NOTES:
                self.send(0x90 + deck, NOTES[key], intensity if pad else 127)
            if key == "vinyl":
                touch.value = 1
                self.spin(touch, x, y)
                continue
            if pad:
                value = intensity
            elif key == "volume":
                value = scale((64 - y) / 38)
            elif key in ("pitch", "filter"):
                value = scale(((y - 26) if key == "pitch" else (64 - y)) / 38)
                if abs(value - 64) <= 4:
                    value = 64
            elif key == "cross":
                value = scale((x - 20) / 80)
                if abs(value - 64) <= 2:
                    value = 64
            else:
                touch.value = 1
                continue
            if value != touch.value:
                touch.value = value
                self.values[str(deck) + key] = value
                self.send(0xB0 + deck, EXPRESSION[key] if pad else CC[key], value)

    def spin(self, touch, x, y):
        dx, dy = x - 35, y - 45
        if math.hypot(dx, dy) < 3:
            touch.angle = None
            return
        angle = math.atan2(dy, dx)
        if touch.angle is not None:
            delta = math.remainder(angle - touch.angle, math.tau)
            touch.residual += delta * 360 / math.tau
            steps = math.trunc(touch.residual)
            touch.residual -= steps
            self.rotation[touch.deck] = (self.rotation[touch.deck] + steps) % 360
            while steps:
                chunk = max(-63, min(63, steps))
                self.send(0xB0 + touch.deck, CC["vinyl"], 64 + chunk)
                steps -= chunk
        touch.angle = angle
