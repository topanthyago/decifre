"""One gesture per contact sequence. Navigation waits for release."""

import math
import time

from acoes import ACTIONS, DIRECTIONS
from contatos import keypoint
from controladora import Controller
from edicao import ALT, HOLD_LETTER, HOLD_SPACE, LABEL, Stroke, zone
from gestos import nearest
from language import tr

HOLD_BACK = 0.45
REPEAT_BACK = 0.10


def center(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


class Surface:
    def __init__(self, keyboard, pointer, settings, view, allowed, execute, midi=None):
        self.keyboard, self.pointer = keyboard, pointer
        self.settings, self.view = settings, view
        self.allowed, self.execute = allowed, execute
        self.midi = midi
        self.controller = Controller(midi.send) if midi else None
        if midi:
            self.view.controller = self.controller
        self.training = False
        self.reset()

    def reset(self, wait=False):
        self.keyboard.clear()
        self.deadline = 0
        self.stroke = None
        self.erasing = False
        self.kind = "wait" if wait else "idle"
        self.contacts = set()
        self.action = None
        self.dragged = self.scrolling = False
        self.pointer.drag(False)
        self.view.show("idle", [])

    def cancel(self):
        if self.controller:
            self.controller.cancel()
        self.keyboard.forget()
        if self.scrolling:
            self.pointer.scroll_end()
        self.reset(True)

    def _pair(self, points, t):
        self.keyboard.clear()
        self.keyboard.forget()
        self.deadline = 0
        self.contacts = set(points)
        a, b = points.values()
        self.gap = math.dist(a, b)
        self.origin = self.previous = center(a, b)
        self.started = t
        self.moved = 0
        self.tap_ok = t - self.first <= 0.20
        self.kind = (
            "mouse"
            if self.gap <= self.settings["near"]
            else "scroll"
            if self.gap >= self.settings["wide"]
            else "nav"
        )

    def _direction(self, dx, dy, gap):
        distance, spread = math.hypot(dx, dy), gap - self.gap
        limit = self.settings["travel"]
        if abs(spread) > max(limit, 1.6 * distance):
            return "in" if spread < 0 else "out"
        if distance >= limit:
            return DIRECTIONS[round(math.atan2(dy, dx) * 4 / math.pi) % 8]
        return None

    def _update(self, points, pressed, t):
        a, b = points.values()
        x, y = center(a, b)
        dx, dy = x - self.origin[0], y - self.origin[1]
        gap = math.dist(a, b)
        self.moved = max(self.moved, math.hypot(dx, dy), abs(gap - self.gap) / 2)
        mx, my = x - self.previous[0], y - self.previous[1]
        self.previous = (x, y)
        label = ""
        if self.kind == "mouse":
            self.dragged |= pressed
            if not self.training:
                self.pointer.drag(pressed)
                if self.moved > 0.65 and (mx or my):
                    gain = self.settings["gain"]
                    self.pointer.move(mx * gain, my * gain)
            label = (
                tr("Dragging", "Arrastando") if pressed else tr("Pointer", "Ponteiro")
            )
        elif self.kind == "scroll":
            if not self.training and self.moved > 1 and (mx or my):
                self.scrolling = True
                self.pointer.scroll(-mx * 6, -my * 6)
            label = tr("Scroll", "Rolagem")
        else:
            direction = self._direction(dx, dy, gap)
            self.action = self.settings[direction] if direction else None
            label = (
                ACTIONS[self.action][0]
                if self.action
                else tr("Navigation", "Navegação")
            )
        self.view.show(self.kind, list(points.values()), label, round(gap))

    def _finish(self, t):
        tap = self.tap_ok and self.moved < 1.6 and t - self.started <= 0.26
        if self.kind == "mouse":
            self.pointer.drag(False)
            if tap and not self.dragged:
                self.view.show("mouse", [], tr("Click", "Clique"))
                if not self.training and self.allowed():
                    self.pointer.click()
        elif self.kind == "scroll" and self.scrolling:
            self.pointer.scroll_end()
        elif self.kind == "nav":
            if tap:
                self.view.show("nav", [], tr("Right click", "Clique direito"))
            if not self.training and self.allowed():
                if self.action:
                    self.execute(self.action)
                elif tap:
                    self.pointer.click(right=True)
        self.kind = "wait"

    def feed(self, t, points, pressed):
        count = len(points)
        if self.kind == "wait":
            if not count:
                self.reset()
            return
        if self.kind == "idle":
            if not count:
                return
            if not self.allowed():
                self.cancel()
                return
            self.checked = self.first = t
        elif t - self.checked > 0.35:
            if not self.allowed():
                self.cancel()
                return
            self.checked = t
        if self.view.mode == "dj":
            self.controller.feed(points, pressed)
            self.kind = "dj" if count else "idle"
            self.view.show(self.kind, list(points.values()))
            return
        if self.erasing:
            if not count:
                self.reset()
            elif (
                set(points) != self.contacts
                or zone(next(iter(points.values()))) != "back"
            ):
                self.cancel()
            elif pressed:
                self._word()
            return
        if count > 2:
            self.cancel()
            return
        if (
            self.kind == "key"
            and count == 2
            and self.stroke.tap(t) == "space"
            and t - self.first >= HOLD_SPACE
            and self.contacts.issubset(points)
        ):
            self.deadline = 0
            self.keyboard.forget()
            self.kind = "symbols"
            self.holder = next(iter(self.contacts))
            self.finger, self.alt = None, ""
        if self.kind == "symbols":
            self._symbols(points)
            return
        if count == 2 and not self.settings["gestures"]:
            self.cancel()
            return
        if self.kind in ("mouse", "nav", "scroll"):
            if not set(points).issubset(self.contacts):
                self.cancel()
                return
            if count < 2:
                self._finish(t)
                self.view.show("idle", [])
                if not count:
                    self.reset()
                return
        if count == 2:
            if self.kind == "key" and not self.contacts.issubset(points):
                self.cancel()
                return
            if self.kind in ("idle", "key"):
                self._pair(points, t)
            self._update(points, pressed, t)
        elif count == 1:
            if self.kind == "key" and self.contacts != set(points):
                self.cancel()
                return
            self._one(t, points, pressed)
        elif self.kind == "key":
            self._release(t)

    def tick(self):
        if self.deadline and time.monotonic() >= self.deadline:
            self.deadline = 0
            if self.stroke.key == "back":
                self.erasing = True
                if not self.training:
                    self.keyboard.edit("back")
                    if self.keyboard.target is None:
                        self.cancel()
                        return
                self.view.show(
                    "key", [self.stroke.start], tr("Deleting", "Apagando"), symbol="⌫"
                )
                self.deadline = time.monotonic() + REPEAT_BACK
            else:
                self._feedback(self.stroke.start, self.first + HOLD_LETTER + 0.01)

    def _word(self):
        self.deadline = 0
        self.erasing = False
        self.kind = "wait"
        if not self.training:
            self.keyboard.edit("word")
        self.view.show(
            "key", [self.stroke.start], tr("Delete word", "Apagar palavra"), symbol="⌫"
        )

    def _feedback(self, xy, t):
        stroke = self.stroke
        key = stroke.tap(t)
        if stroke.drag:
            label = "Cursor"
            key = stroke.arrow
        elif key == "space" and t - self.first >= HOLD_SPACE:
            self.view.show(
                "symbols", [xy], tr("Numbers and symbols", "Números e símbolos")
            )
            return
        elif stroke.secondary(t):
            self.view.show(
                "symbols",
                [xy],
                tr("On release", "Ao soltar"),
                symbol=stroke.secondary(t),
            )
            return
        elif key == "tab" and self.keyboard.alternatives and not self.training:
            label = tr("Next suggestion", "Próxima sugestão")
        elif key:
            label = (
                tr("Correction", "Correção")
                if key.isdigit()
                else tr("Editing", "Edição")
            )
        else:
            label = tr("Typing", "Escrita")
        self.view.show("key", [xy], label, symbol=LABEL.get(key, key or ""))

    def _one(self, t, points, pressed):
        xy = next(iter(points.values()))
        first = self.kind == "idle"
        if first:
            self.stroke = Stroke(xy, t)
            delay = {
                "back": HOLD_BACK,
                "space": HOLD_SPACE,
                "shift": 0.5,
                None: HOLD_LETTER,
            }.get(self.stroke.key)
            self.deadline = time.monotonic() + delay if delay else 0
        self.kind, self.contacts = "key", set(points)
        if self.stroke.key == "back":
            if zone(xy) != "back":
                self.cancel()
                return
            if first and not self.training:
                self.keyboard.feed("point", keypoint(xy))
            if pressed:
                self._word()
            else:
                self._feedback(xy, t)
            return
        step = self.stroke.move(xy)
        if self.stroke.moved >= 3:
            self.deadline = 0
        if not self.training:
            if first or not self.stroke.bottom:
                self.stroke.pause(xy, t)
                self.keyboard.feed("point", keypoint(xy))
            if step:
                self.keyboard.move(*step)
        if (
            pressed
            and not self.stroke.drag
            and self.stroke.moved < 4
            and self.stroke.key in (None, "space", "tab")
        ):
            self.deadline = 0
            if self.stroke.key == "tab":
                self.view.show(
                    "key", [xy], tr("App Tab", "Tab do app"), symbol=LABEL["tab"]
                )
                if not self.training:
                    self.keyboard.edit("app_tab")
            elif self.stroke.key == "space":
                self.view.show("key", [xy], tr("Correction", "Correção"), symbol="2")
                if not self.training and len(self.keyboard.alternatives) >= 2:
                    self.keyboard.edit("2")
            else:
                symbol = ALT[nearest(keypoint(xy))]
                self.view.show("symbols", [xy], tr("Click", "Clique"), symbol=symbol)
                if not self.training:
                    self.keyboard.symbol(symbol)
            # Consume button and finger releases without repeating the key.
            self.kind = "wait"
            return
        self._feedback(xy, t)

    def _release(self, t):
        if not self.training:
            key = self.stroke.tap(t)
            alt = self.stroke.secondary(t)
            if alt:
                self.keyboard.symbol(alt)
            elif key == "space" and t - self.first >= HOLD_SPACE:
                self.keyboard.forget()
            elif key:
                self.keyboard.edit(key)
            elif not self.stroke.bottom:
                self.stroke.pause(self.stroke.still, t)
                self.keyboard.repeats = self.stroke.repeats
                self.keyboard.feed("end", None)
        self.reset()

    def _symbols(self, points):
        # The first finger holds Space. Only the second release commits.
        if (
            self.holder not in points
            or math.dist(points[self.holder], self.stroke.start) > 5
        ):
            self.reset(bool(points))
            return
        other = set(points) - {self.holder}
        if other:
            finger = other.pop()
            if self.finger is not None and finger != self.finger:
                self.cancel()
                return
            self.finger = finger
            xy = points[finger]
            self.alt = ALT[nearest(keypoint(xy))] if zone(xy) is None else ""
        elif self.finger is not None:
            if not self.training and self.alt:
                self.keyboard.symbol(self.alt)
            self.finger, self.alt = None, ""
        self.view.show(
            "symbols",
            list(points.values()),
            tr("Numbers and symbols", "Números e símbolos"),
            symbol=self.alt,
        )
