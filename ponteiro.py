"""Minimal zwlr_virtual_pointer_v1 client with one connection per Wayland session."""

import os
import socket
import struct
import time
from pathlib import Path

from language import tr


def packet(obj, opcode, *args):
    payload = b"".join(
        a if isinstance(a, bytes) else struct.pack("=I", a & 0xFFFFFFFF) for a in args
    )
    return struct.pack("=II", obj, (len(payload) + 8) << 16 | opcode) + payload


def millis():
    return int(time.monotonic() * 1000) & 0xFFFFFFFF


class Pointer:
    def __init__(self):
        self.socket = None
        self.dragging = False

    def _receive(self, size):
        message = bytearray()
        while len(message) < size:
            part = self.socket.recv(size - len(message))
            if not part:
                raise OSError(
                    tr(
                        "Incomplete compositor response",
                        "Resposta incompleta do compositor",
                    )
                )
            message.extend(part)
        return bytes(message)

    def _sync(self, callback):
        self.socket.sendall(packet(1, 0, callback))
        manager = None
        while True:
            obj, header = struct.unpack("=II", self._receive(8))
            body = self._receive((header >> 16) - 8)
            if obj == 1 and header & 0xFFFF == 0:
                raise OSError(
                    tr("Wayland error: ", "Erro Wayland: ")
                    + body[12:].rstrip(b"\0").decode(errors="replace")
                )
            if obj == callback:
                return manager
            if obj == 2 and header & 0xFFFF == 0:
                name, size = struct.unpack_from("=II", body)
                if body[8 : 8 + size] == b"zwlr_virtual_pointer_manager_v1\0":
                    manager = name

    def connect(self):
        if self.socket:
            return
        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.socket.settimeout(0.4)
        try:
            self.socket.connect(
                str(Path(os.environ["XDG_RUNTIME_DIR"]) / os.environ["WAYLAND_DISPLAY"])
            )
            self.socket.sendall(packet(1, 1, 2))  # wl_display.get_registry
            name = self._sync(3)
            if name is None:
                raise OSError(
                    tr(
                        "The compositor does not support a virtual pointer",
                        "O compositor não oferece ponteiro virtual",
                    )
                )
            interface = b"zwlr_virtual_pointer_manager_v1\0"
            padded = interface + bytes(-len(interface) % 4)
            bind = packet(2, 0, name, len(interface), padded, 1, 4)
            self.socket.sendall(bind + packet(4, 0, 0, 5))  # seat padrão
            self._sync(6)
        except Exception:
            self.close()
            raise

    def _frame(self, message):
        self.connect()
        try:
            self.socket.sendall(message + packet(5, 4))
        except OSError:
            self.close()
            raise

    def move(self, x, y):
        self._frame(packet(5, 0, millis(), round(x * 256), round(y * 256)))

    def scroll(self, x, y):
        axis = 1 if abs(x) > abs(y) else 0
        distance = x if axis else y
        self._frame(
            packet(5, 5, 1) + packet(5, 3, millis(), axis, round(distance * 256))
        )

    def scroll_end(self):
        self._frame(
            packet(5, 5, 1) + packet(5, 6, millis(), 0) + packet(5, 6, millis(), 1)
        )

    def click(self, right=False):
        button = 273 if right else 272
        self._frame(
            packet(5, 2, millis(), button, 1)
            + packet(5, 4)
            + packet(5, 2, millis(), button, 0)
        )

    def drag(self, pressed):
        if pressed != self.dragging:
            self._frame(packet(5, 2, millis(), 272, int(pressed)))
            self.dragging = pressed

    def close(self):
        if self.socket:
            if self.dragging:
                try:
                    self.socket.sendall(packet(5, 2, millis(), 272, 0) + packet(5, 4))
                except OSError:
                    pass
            self.socket.close()
        self.socket = None
        self.dragging = False
