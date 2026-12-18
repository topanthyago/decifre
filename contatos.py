"""Linux type B multitouch frames with ELAN coordinates in mm."""

import fcntl
import struct

from language import tr
from touchpad import axis

WIDTH, HEIGHT = 117, 72
SLOT, X, Y, TRACKING = 47, 53, 54, 57
BTN_LEFT = 272


def keypoint(point):
    return tuple(
        max(0.0, min(n, (v / size - 0.04) * n / 0.92))
        for v, size, n in zip(point, (WIDTH, HEIGHT), (10, 3))
    )


class Contacts:
    def __init__(self, fd):
        self.slot, _, highest = axis(fd, SLOT)
        self.ids = [-1] * (highest + 1)
        self.axes = [axis(fd, code)[1:] for code in (X, Y)]
        # Linux omits unchanged values even when reusing a slot.
        self.coords = []
        for code in (X, Y):
            data = bytearray(4 * (len(self.ids) + 1))
            struct.pack_into("i", data, 0, code)
            fcntl.ioctl(fd, 0x8000450A | (len(data) << 16), data)
            self.coords.append(list(memoryview(data).cast("i")[1:]))
        self.pressed = False

    def feed(self, typ, code, value):
        if typ == 3:
            if code == SLOT:
                self.slot = value
            elif code == TRACKING:
                self.ids[self.slot] = value
            elif code in (X, Y):
                self.coords[code - X][self.slot] = value
        elif typ == 1 and code == BTN_LEFT:
            self.pressed = bool(value)
        elif typ == 0 and code == 3:
            raise OSError(
                tr(
                    "Multitouch synchronization lost",
                    "Sincronização multitouch perdida",
                )
            )
        elif typ == 0 and code == 0:
            points = {}
            for slot, identity in enumerate(self.ids):
                if identity >= 0:
                    points[identity] = tuple(
                        (values[slot] - lo) * size / (hi - lo)
                        for values, (lo, hi), size in zip(
                            self.coords, self.axes, (WIDTH, HEIGHT)
                        )
                    )
            return points, self.pressed
