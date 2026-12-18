"""Editing strips in mm on the 120 × 75 sheet before QWERTY margins."""

from bisect import bisect_right
from math import dist, trunc

from contatos import keypoint
from gestos import ROWS, nearest
from layout import PROFILE

BASE = (",", "space", ".")
CUTS = (20, 100)
TOP = ("1", "2", "3", "back")
ALT_ROWS = tuple(PROFILE["symbols"])
ALT = dict(zip("".join(ROWS), "".join(ALT_ROWS), strict=True))
HOLD_SPACE = 0.32
HOLD_LETTER = 0.55
LABEL = {
    "tab": "⇥",
    "escape": "Esc",
    "newline": "⇧↵",
    "shift": "⇧",
    "caps": "⇪",
    "space": "␣",
    "enter": "↵",
    "back": "⌫",
    "Left": "←",
    "Right": "→",
    "Up": "↑",
    "Down": "↓",
}


def zone(point):
    # The 117 × 72 sensor sits 1.5 mm inside each paper edge.
    x, y = (v + 1.5 for v in point)
    if y <= 9:
        return TOP[bisect_right((34, 68, 102), x)]
    if y >= 66:
        return BASE[bisect_right(CUTS, x)]
    # The original corners end at the Z and M dividers.
    u, v = keypoint(point)
    if v >= 2.1:
        if u < 1.5:
            return "shift"
        if u > 8.5:
            return "enter"
    if y >= 31:
        if x < 10:
            return "tab"
        if x > 110:
            return "newline"
    # The original corners end at the Z and M dividers.
    u, v = keypoint(point)
    if v >= 2.1:
        if u < 1.5:
            return "shift"
        if u > 8.5:
            return "back"
    return None


class Stroke:
    """The start selects the action. The dominant axis can change at each step."""

    def __init__(self, point, t):
        self.start = self.anchor = self.last = point
        self.started = t
        self.key = zone(point)
        self.bottom = self.key in BASE
        self.drag = False
        self.arrow = ""
        self.moved = 0
        self.still = point
        self.since = t
        self.repeats = set()

    def pause(self, point, t):
        if t - self.since >= 0.16:
            self.repeats.add(nearest(keypoint(self.still)))
        if dist(self.still, point) > 2.2:
            self.still, self.since = point, t

    def secondary(self, t):
        if self.key is None and self.moved < 3 and t - self.started >= HOLD_LETTER:
            return ALT[nearest(keypoint(self.start))]
        return ""

    def move(self, point):
        self.moved = max(self.moved, dist(self.start, point))
        if not self.bottom:
            # A swipe starting in the top strip can still form a word.
            if dist(point, self.start) >= 4:
                self.key = None
            return None
        if dist(point, self.start) >= 3:
            self.drag = True
        # On reversal, measure the first step from the turn and discard
        # the previous fraction. Keep residual motion through small jitters.
        self.anchor = tuple(
            last
            if (last - base) * (now - last) < 0 and abs(now - last) >= 0.35
            else base
            for base, last, now in zip(self.anchor, self.last, point)
        )
        self.last = point
        dx, dy = (a - b for a, b in zip(point, self.anchor))
        nx, ny = trunc(dx / 4), trunc(dy / 6)
        if not nx and not ny:
            return None
        x, y = point
        if abs(nx) >= abs(ny):
            self.anchor = (self.anchor[0] + 4 * nx, y)
            self.arrow = "Right" if nx > 0 else "Left"
            return self.arrow, abs(nx)
        self.anchor = (x, self.anchor[1] + 6 * ny)
        self.arrow = "Down" if ny > 0 else "Up"
        return self.arrow, abs(ny)

    def tap(self, t):
        if self.drag:
            return None
        if self.key == "tab" and self.moved < 3 and t - self.started >= HOLD_LETTER:
            return "escape"
        if self.key == "shift" and t - self.started >= 0.5:
            return "caps"
        return self.key
