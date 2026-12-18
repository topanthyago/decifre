"""ELAN modes and the local session control channel."""

import os
import socket
import subprocess
import sys
from pathlib import Path

from acoes import adjust
from contatos import Contacts
from language import tr
from touchpad import Pad

RUNTIME = Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
CONFIG = RUNTIME / "decifre-touchpad.kdl"
CONTROL = RUNTIME / "decifre-touchpad.sock"
STATE = RUNTIME / "decifre-modo"
OFF = "input { touchpad { off; }; }\n"


def pointer(enabled):
    """Update session state without editing the persistent configuration."""
    content = "// Niri pointer\n" if enabled else OFF
    old = CONFIG.read_text() if CONFIG.exists() else ""
    if content == old:
        return
    temp = CONFIG.with_suffix(".tmp")
    temp.write_text(content)
    temp.replace(CONFIG)
    try:
        subprocess.run(
            ["niri", "msg", "action", "load-config-file"], check=True, timeout=2
        )
    except (OSError, subprocess.SubprocessError):
        temp.write_text(old)
        temp.replace(CONFIG)
        raise


class Modes:
    def __init__(self, keyboard, surface=None):
        self.surface = surface
        self.keyboard = keyboard
        self.pad = None
        self.mode = None
        self.last = "swipe"
        self.resume = "swipe"

    def start(self):
        # Fresh logins start in Swipe. Restarts within a session preserve mode.
        target = "swipe"
        if STATE.exists():
            fields = STATE.read_text().splitlines()
            if (
                len(fields) in (3, 4)
                and fields[0] == os.environ["NIRI_SOCKET"]
                and fields[1] in ("swipe", "ponteiro", "desligado", "dj")
                and fields[2] in ("swipe", "ponteiro")
            ):
                _, target, self.last = fields[:3]
                self.resume = "dj" if fields[3:] == ["dj"] else self.last
        self.change("--" + target)

    def configure(self, command):
        surface = self.surface
        view = surface.view
        if command.startswith("--escolher:"):
            _, slot, ticket = command.split(":")
            if (
                self.mode == "swipe"
                and surface.kind == "idle"
                and not surface.training
                and slot in ("1", "2", "3")
                and ticket
                and ticket == self.keyboard.ticket
            ):
                self.keyboard.target = self.keyboard.owner
                try:
                    self.keyboard.edit(slot)
                finally:
                    surface.reset()
            return self.mode
        if command == "--previa":
            view.toggle()
        elif command == "--treino":
            if self.mode != "swipe":
                self.change("--swipe")
            self.keyboard.forget()
            surface.training = not surface.training
            if surface.training and not view.enabled:
                view.toggle()
        elif command in ("--gestos", "--padrao") or command.startswith("--ajuste:"):
            adjust(surface.settings, command)
        else:
            raise ValueError(command)
        view.training = surface.training
        if surface.kind not in ("idle", "dj"):
            surface.cancel()
        view.show("idle", [])
        return self.mode

    def change(self, command):
        if command == "--estado":
            return self.mode
        if command == "--alternar":
            target = self.resume if self.mode == "desligado" else "desligado"
        elif command == "--duplo":
            target = self.last if self.mode == "dj" else "dj"
        elif command == "--trocar":
            target = {
                "swipe": "ponteiro",
                "ponteiro": "swipe",
                "desligado": self.resume,
                "dj": self.last,
            }[self.mode]
        elif command in ("--swipe", "--ponteiro", "--desligado", "--dj"):
            target = command[2:]
        elif self.surface:
            return self.configure(command)
        else:
            raise ValueError(tr("Unknown command", "Comando desconhecido"))
        if target == self.mode:
            return target

        # Capture before disabling the pointer. Keep the current mode if
        # a finger is down or the editor already has capture.
        if target == "dj" and self.surface and not self.surface.midi.open():
            raise OSError(tr("MIDI port unavailable", "Porta MIDI indisponível"))
        new_pad = (self.pad or Pad(grab=True)) if target in ("swipe", "dj") else None
        reuse = new_pad is not None and new_pad is self.pad
        held = False
        try:
            if self.surface:
                if reuse:
                    held = any(i >= 0 for i in new_pad.contacts.ids)
                elif new_pad:
                    new_pad.contacts = Contacts(new_pad.fd)
                self.surface.cancel()
            pointer(target == "ponteiro")
        except (OSError, subprocess.SubprocessError):
            if new_pad and not reuse:
                new_pad.close()
            raise
        self.keyboard.clear()
        self.keyboard.case = ""
        if self.pad and not reuse:
            self.pad.close()
        self.pad = new_pad
        self.mode = target
        if self.surface:
            self.surface.training = self.surface.view.training = False
            self.surface.view.mode = target
            self.surface.reset(wait=held)
        if target != "desligado":
            self.resume = target
        if target in ("swipe", "ponteiro"):
            self.last = target
        temp = STATE.with_suffix(".tmp")
        temp.write_text(
            f"{os.environ['NIRI_SOCKET']}\n{target}\n{self.last}\n{self.resume}\n"
        )
        temp.replace(STATE)
        print(f"Touchpad · {target}", flush=True)
        return target

    def serve_one(self, server):
        connection, _ = server.accept()
        with connection:
            connection.settimeout(0.5)
            try:
                command = connection.recv(64).decode("ascii")
                try:
                    result = self.change(command)
                except (OSError, subprocess.SubprocessError, ValueError) as exc:
                    print(
                        tr(f"Mode switch failed: {exc}", f"Falha na troca: {exc}"),
                        file=sys.stderr,
                        flush=True,
                    )
                    result = "erro"
                connection.sendall(result.encode())
            except (OSError, UnicodeError):
                pass


def client(command):
    with socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET) as connection:
        connection.settimeout(6)
        connection.connect(str(CONTROL))
        connection.sendall(command.encode())
        mode = connection.recv(64).decode()
    if mode not in ("ponteiro", "swipe", "desligado", "dj"):
        sys.exit(1)
    print(mode)


if __name__ == "__main__":
    client(sys.argv[1])
