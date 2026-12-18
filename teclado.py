"""Gesture keyboard for Niri. Never reads physical keyboard events."""

import json
import os
import select
import signal
import socket
import subprocess
import sys
import time

import modelo
from acoes import execute, preferences
from controladora import Midi
from gestos import Dictionary
from language import tr
from modos import CONTROL, Modes
from ponteiro import Pointer
from previa import Preview
from superficie import Surface


def focused_window():
    with socket.socket(socket.AF_UNIX) as ipc:
        ipc.settimeout(0.25)
        ipc.connect(os.environ["NIRI_SOCKET"])
        ipc.sendall(b'"FocusedWindow"\n')
        with ipc.makefile("rb") as response:
            window = json.loads(response.readline())["Ok"]["FocusedWindow"]
    return window["id"] if window else None


def focus():
    window = focused_window()
    if window is None:
        return None
    xid = None
    if os.environ.get("DISPLAY"):
        x = subprocess.run(
            ["xdotool", "getwindowfocus"], check=False, capture_output=True, timeout=0.3
        )
        if x.returncode == 0:
            xid = int(x.stdout)
        elif x.returncode != 1:
            raise OSError(
                tr(
                    "Could not determine X11 focus",
                    "Não foi possível identificar o foco X11",
                )
            )
    return window, xid


def unlocked():
    props = subprocess.check_output(
        [
            "loginctl",
            "show-session",
            os.environ.get("XDG_SESSION_ID", "auto"),
            "-p",
            "Active",
            "-p",
            "LockedHint",
        ],
        timeout=0.4,
        text=True,
    )
    return {"Active=yes", "LockedHint=no"}.issubset(props.splitlines())


def type_text(text, target):
    # Keep text out of command-line arguments and the clipboard.
    command = (
        ["xdotool", "type", "--delay", "32", "--file", "-"]
        if target[1]
        else ["wtype", "-"]
    )
    subprocess.run(command, input=text.encode("utf8"), check=True, timeout=2)


def send_keys(name, count, target, text=""):
    """Send editing keys and replacement text together without a clipboard."""
    if name in ("Shift+Return", "Ctrl+BackSpace"):
        modifier, key = name.split("+")
        modifier = modifier.lower()
        command = (
            ["xdotool", "key", f"{modifier}+{key}"]
            if target[1]
            else ["wtype", "-M", modifier, "-k", key, "-m", modifier]
        )
    elif target[1]:
        command = ["xdotool", "key", "--delay", "12", *([name] * count)]
        if text:
            command.extend(["type", "--delay", "32", "--file", "-"])
    else:
        command = ["wtype", *(["-k", name] * count)]
        if text:
            command.append("-")
    subprocess.run(command, input=text.encode("utf8"), check=True, timeout=3)


class Keyboard:
    def __init__(self, dictionary):
        self.dictionary = dictionary
        self.case = ""
        self.forget()
        self.clear()

    def clear(self):
        self.repeats = set()
        self.points = []
        self.target = None

    def forget(self):
        self.ticket = ""
        self.alternatives = []
        self.previous = ""
        self.owner = None
        self.expires = self.context_until = 0

    def valid(self):
        if self.target is not None and unlocked() and focus() == self.target:
            return True
        self.forget()
        self.clear()
        return False

    def move(self, arrow, count):
        self.forget()
        if self.valid():
            send_keys(arrow, count, self.target)

    def symbol(self, text):
        self.forget()
        if self.valid():
            type_text(text, self.target)

    def edit(self, key):
        if not self.valid():
            return
        if self.owner != self.target or time.monotonic() >= self.expires:
            self.forget()
        if key == "tab" and self.alternatives:
            # Rotate the displayed choices without extending the original timeout.
            replacement = self.alternatives[0]
            send_keys("BackSpace", len(self.previous), self.target, replacement)
            self.alternatives = [*self.alternatives[1:], self.previous]
            self.previous = replacement
            self.ticket = str(time.monotonic_ns())
            self.context_until = min(self.expires, time.monotonic() + 5)
            return
        previous, choices = (
            self.previous if time.monotonic() < self.context_until else "",
            self.alternatives,
        )
        if key in ("1", "2", "3"):
            previous = self.previous
        self.forget()
        if key in ("shift", "caps"):
            self.case = "" if self.case == "caps" or self.case == key else key
        elif key in ("1", "2", "3"):
            index = int(key) - 1
            if index < len(choices):
                replacement = choices[index]
                send_keys("BackSpace", len(previous), self.target, replacement)
                if replacement.endswith(" "):
                    self.previous = replacement
                    self.owner = self.target
                    self.expires = self.context_until = time.monotonic() + 5
        elif key in ("back", "word", "enter", "newline", "tab", "app_tab", "escape"):
            name = {
                "back": "BackSpace",
                "word": "Ctrl+BackSpace",
                "enter": "Return",
                "newline": "Shift+Return",
                "tab": "Tab",
                "app_tab": "Tab",
                "escape": "Escape",
            }[key]
            send_keys(name, 1, self.target)
        elif key == "space":
            type_text(" ", self.target)
        elif key in (",", "."):
            if previous.endswith(" "):
                send_keys("BackSpace", 1, self.target, key + " ")
            else:
                type_text(key, self.target)

    def capitalized(self, text):
        if self.case == "caps":
            return text.upper()
        if self.case == "shift":
            return text[:1].upper() + text[1:]
        return text

    def feed(self, kind, pt):
        if kind == "point":
            if not self.points:
                self.target = focus()
                if not unlocked():
                    self.target = None
                if self.target is None or self.target != self.owner:
                    self.forget()
            if len(self.points) >= 2048:
                self.target = None
            elif not self.points or pt != self.points[-1]:
                self.points.append(pt)
            return
        points = self.points
        previous = (
            self.previous.strip().lower()
            if self.context_until > time.monotonic()
            else ""
        )
        self.forget()
        try:
            if kind != "end" or self.target is None or not points:
                return
            choices, tap = self.dictionary.recognize(points, self.repeats, previous)
            if not choices or not self.valid():
                return
            suffix = "" if tap else " "
            words = list(dict.fromkeys(self.capitalized(w) + suffix for w in choices))
            type_text(words[0], self.target)
            if self.case == "shift":
                self.case = ""
            if len(words) > 1 or not tap:
                self.owner = self.target
                self.previous = words[0]
                self.alternatives = words[1:4]
                self.ticket = str(time.monotonic_ns())
                self.context_until = time.monotonic() + 5
                self.expires = (
                    time.monotonic() + 18 if self.alternatives else self.context_until
                )
        finally:
            self.clear()


def main():
    keyboard = Keyboard(Dictionary(personal=modelo.load()))
    settings = preferences()
    pointer = Pointer()
    view = Preview(settings, keyboard)
    midi = Midi()
    surface = Surface(keyboard, pointer, settings, view, unlocked, execute, midi)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

    def dispatch(handler, *args):
        try:
            handler(*args)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            pointer.close()
            surface.scrolling = False
            surface.cancel()
            print(
                tr(
                    f"Gesture dropped ({type(exc).__name__})",
                    f"Gesto descartado ({type(exc).__name__})",
                ),
                file=sys.stderr,
            )

    modes = Modes(keyboard, surface)
    server = socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    CONTROL.unlink(missing_ok=True)
    server.bind(str(CONTROL))
    server.listen(5)
    try:
        modes.start()
        if "NOTIFY_SOCKET" in os.environ:
            with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as notify:
                notify.connect(os.environ["NOTIFY_SOCKET"].replace("@", "\0", 1))
                notify.send(b"READY=1")
        check_at = 0
        while True:
            sources = [server, view.server]
            if modes.pad:
                sources.append(modes.pad.fd)
            due = [v for v in (keyboard.expires, surface.deadline) if v]
            if keyboard.alternatives:
                if not check_at:
                    check_at = time.monotonic() + 0.4
                due.append(check_at)
            else:
                check_at = 0
            timeout = max(0, min(due) - time.monotonic()) if due else None
            ready, _, _ = select.select(sources, [], [], timeout)
            changed = False
            if check_at and time.monotonic() >= check_at:
                check_at = 0
                try:
                    changed = focused_window() != keyboard.owner[0]
                except (OSError, ValueError, KeyError):
                    changed = True
            if changed or (keyboard.expires and time.monotonic() >= keyboard.expires):
                keyboard.forget()
                view.show("idle", [])
            if server in ready:
                modes.serve_one(server)
                continue
            if view.server in ready:
                view.accept()
            # Prioritize release, click and cancellation over repetition.
            if modes.pad and modes.pad.fd in ready:
                for timestamp, typ, code, value in modes.pad.events():
                    report = modes.pad.contacts.feed(typ, code, value)
                    if report is not None:
                        dispatch(surface.feed, timestamp, *report)
            dispatch(surface.tick)
    finally:
        surface.controller.cancel()
        midi.close()
        pointer.close()
        view.close()
        if modes.pad:
            modes.pad.close()
        server.close()
        CONTROL.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
