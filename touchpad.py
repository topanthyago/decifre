"""Linux evdev. Open only the node identified by udev as a touchpad."""

import fcntl
import os
import struct
import subprocess
from pathlib import Path

from language import tr

EVENT = struct.Struct("@llHHi")
GRAB = 0x40044590
BTN_TOUCH = 330
MULTI = (328, 333, 334, 335)


def discover():
    for node in sorted(Path("/sys/class/input").glob("event*")):
        path = "/dev/input/" + node.name
        try:
            props = subprocess.check_output(
                ["udevadm", "info", "-q", "property", "-n", path],
                text=True,
                stderr=subprocess.DEVNULL,
            ).splitlines()
            if "ID_INPUT_TOUCHPAD=1" in props:
                return path, (node / "device/name").read_text().strip()
        except (OSError, subprocess.CalledProcessError):
            continue
    raise OSError(
        tr("udev did not detect a touchpad", "Nenhum touchpad detectado pelo udev")
    )


def axis(fd, code):
    buf = bytearray(24)
    fcntl.ioctl(fd, 0x80184540 + code, buf)
    value, lo, hi, *_ = struct.unpack("6i", buf)
    if hi <= lo:
        raise OSError(tr("Missing absolute axis range", "Eixo sem faixa absoluta"))
    return value, lo, hi


class Frames:
    def __init__(self, axes):
        self.axes = axes
        self.xy = [a[0] for a in axes]
        self.keys = set()
        self.active = self.cancelled = False

    def feed(self, typ, code, value):
        if typ == 3 and code in (0, 1):
            self.xy[code] = value
        elif typ == 1:
            (self.keys.add if value else self.keys.discard)(code)
        elif typ == 0 and code == 3:
            raise OSError(
                tr(
                    "Input events lost. Re-enable the touchpad.",
                    "Eventos perdidos. Ative novamente.",
                )
            )
        elif typ == 0 and code == 0:
            if self.keys.intersection(MULTI):
                self.cancelled = True
            if BTN_TOUCH not in self.keys:
                status = "cancel" if self.cancelled else "end"
                emit = self.active or self.cancelled
                self.active = self.cancelled = False
                if emit:
                    return status, None
            elif not self.cancelled:
                self.active = True
                # Margins make outer keys reachable without touching the edge.
                ratios = [
                    (v - lo) / (hi - lo) for v, (_, lo, hi) in zip(self.xy, self.axes)
                ]
                return "point", tuple(
                    max(0, min(k, (v - 0.04) * k / 0.92))
                    for v, k in zip(ratios, (10, 3))
                )


class Pad:
    def __init__(self, grab=False):
        self.path, self.name = discover()
        self.fd = os.open(self.path, os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC)
        try:
            self.frames = Frames([axis(self.fd, i) for i in (0, 1)])
            if grab:
                state = bytearray(96)
                fcntl.ioctl(self.fd, 0x80604518, state)
                if state[BTN_TOUCH // 8] & (1 << (BTN_TOUCH % 8)):
                    raise OSError(
                        tr(
                            "Lift your finger and press F8 again",
                            "Retire o dedo e pressione F8 novamente",
                        )
                    )
                fcntl.ioctl(self.fd, GRAB, 1)
        except BaseException:
            self.close()
            raise

    def read(self):
        for _, typ, code, value in self.events():
            result = self.frames.feed(typ, code, value)
            if result is not None:
                yield result

    def events(self):
        while True:
            try:
                data = os.read(self.fd, 64 * EVENT.size)
            except BlockingIOError:
                return
            if not data:
                raise OSError(tr("Touchpad disconnected", "Touchpad desconectado"))
            for sec, usec, typ, code, value in EVENT.iter_unpack(data):
                yield sec + usec / 1e6, typ, code, value

    def close(self):
        if self.fd is not None:
            os.close(self.fd)  # O kernel também libera EVIOCGRAB ao fechar.
            self.fd = None


if __name__ == "__main__":
    pad = Pad()
    print(pad.name, pad.path, [a[1:] for a in pad.frames.axes])
    pad.close()
