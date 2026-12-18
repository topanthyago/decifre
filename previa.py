"""Send suggestions, MIDI and precise coordinates over the local socket only."""

import json
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

from acoes import ACTIONS, DIRECTIONS
from contatos import keypoint
from edicao import ALT_ROWS
from gestos import ROWS, nearest
from language import LANGUAGE, tr
from modos import RUNTIME

BAR = RUNTIME / "decifre-barra.json"
SOCKET = RUNTIME / "decifre-previa.sock"
QML = Path(__file__).with_name("previa.qml")


class Preview:
    def __init__(self, settings, keyboard):
        self.keyboard = keyboard
        self.settings = settings
        self.mode = "desligado"
        self.process = self.peer = None
        self.qs = shutil.which("qs")
        self.training = self.enabled = False
        self.dj_enabled = True
        self.controller = None
        self.last = None
        self.frame = 0
        self.server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        SOCKET.unlink(missing_ok=True)
        self.server.bind(str(SOCKET))
        self.server.listen(1)

    def toggle(self):
        if self.mode == "dj":
            self.dj_enabled = not self.dj_enabled
        else:
            self.enabled = not self.enabled
        self.show("idle", [])

    def stop(self):
        if self.peer:
            self.peer.close()
            self.peer = None
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(0.5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        self.process = None

    def accept(self):
        conn, _ = self.server.accept()
        if not self.process or self.process.poll() is not None:
            conn.close()
            return
        if self.peer:
            self.peer.close()
        self.peer = conn
        conn.setblocking(False)
        self.show("idle", [])

    def show(self, kind, points, label="", gap=0, symbol=""):
        dj = self.mode == "dj"
        active = self.dj_enabled if dj else self.enabled
        key = symbol
        if active and kind == "key" and label == tr("Typing", "Escrita"):
            x, y = keypoint(points[0])
            key = nearest((x, y)).upper()
        # Only show touched regions in the bar while preview is enabled.
        regions = []
        if active and not dj:
            for point in points:
                x, y = keypoint(point)
                row = min(2, int(y))
                count = (10, 9, 7)[row]
                col = max(0, min(count - 1, int(x - (10 - count) / 2)))
                regions.append(10 * row + col + 1)
        choices = (
            [word.strip() for word in self.keyboard.alternatives]
            if self.mode == "swipe" and not self.training and kind in ("key", "idle")
            else []
        )
        if (
            self.qs
            and (active or choices)
            and (not self.process or self.process.poll() is not None)
        ):
            self.process = subprocess.Popen(
                [self.qs, "-p", str(QML)],
                env={
                    **os.environ,
                    "DECIFRE_BIN": str(QML.with_name("decifre").resolve()),
                },
            )
        status = {
            "caseMode": self.keyboard.case,
            "symbol": symbol if kind == "symbols" else "",
            "regions": regions,
            "mode": self.mode,
            "language": LANGUAGE,
            "preview": active,
            "training": self.training,
            "kind": kind,
            "pid": os.getpid(),
            "settings": dict(self.settings),
            "actions": {k: ACTIONS[self.settings[k]][0] for k in DIRECTIONS},
        }
        changed = self.last != status
        if changed:
            temp = BAR.with_suffix(".tmp")
            try:
                with open(
                    temp, "w", opener=lambda path, flags: os.open(path, flags, 0o600)
                ) as out:
                    json.dump(status, out)
                temp.replace(BAR)
                self.last = status
            except OSError:
                pass
        now = time.monotonic()
        if not self.peer or (points and not changed and now - self.frame < 0.015):
            return
        self.frame = now if points else 0
        data = {
            "kind": kind,
            "label": label,
            "gap": gap,
            "points": points if active else [],
            "preview": active,
            "ticket": self.keyboard.ticket if choices else "",
            "dj": self.controller.state()
            if dj and active and self.controller
            else None,
            "key": key,
            "caseMode": self.keyboard.case,
            "choices": choices,
            "altRows": ALT_ROWS,
            "rows": [row.upper() for row in ROWS],
            "mode": self.mode,
            "language": LANGUAGE,
            "training": self.training,
            "near": self.settings["near"],
            "wide": self.settings["wide"],
            "gestures": self.settings["gestures"],
        }
        try:
            self.peer.sendall((json.dumps(data) + "\n").encode())
        except OSError:
            self.peer.close()
            self.peer = None

    def close(self):
        self.stop()
        self.server.close()
        SOCKET.unlink(missing_ok=True)
        BAR.unlink(missing_ok=True)
