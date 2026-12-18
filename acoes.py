"""Preferências do Decifre. Apenas ações conhecidas podem ser associadas a gestos."""

import json
import shutil
import subprocess
from pathlib import Path

PREFS = Path.home() / ".config/decifre/gestos.json"
NOCTALIA = shutil.which("noctalia") or str(Path.home() / ".local/bin/noctalia")
ACTIONS = {
    "left": ("Janela à esquerda", "focus-column-left"),
    "right": ("Janela à direita", "focus-column-right"),
    "up": ("Workspace acima", "focus-workspace-up"),
    "down": ("Workspace abaixo", "focus-workspace-down"),
    "overview": ("Visão geral", "toggle-overview"),
    "apps": ("Aplicativos", "launcher"),
    "center": ("Central", "control-center"),
    "clip": ("Área de transferência", "clipboard"),
    "panel": ("Decifre", "laptopan/decifre:panel"),
    "tools": ("Menu Touch", "laptopan/touch-nav:panel"),
    "previous": ("Monitor anterior", "focus-monitor-previous"),
    "next": ("Próximo monitor", "focus-monitor-next"),
    "none": ("Sem ação", None),
}
DIRECTIONS = ("e", "se", "s", "sw", "w", "nw", "n", "ne", "in", "out")
DEFAULTS = dict(
    zip(
        DIRECTIONS,
        (
            "right",
            "center",
            "down",
            "clip",
            "left",
            "overview",
            "up",
            "apps",
            "overview",
            "apps",
        ),
    )
)
DEFAULTS.update(near=24, wide=48, travel=13, gain=16, gestures=True)
RANGES = {"near": (14, 34), "wide": (36, 70), "travel": (7, 25), "gain": (5, 36)}


def preferences():
    current = DEFAULTS.copy()
    try:
        saved = json.loads(PREFS.read_text())
    except (OSError, ValueError):
        return current
    if isinstance(saved, dict):
        for key, value in saved.items():
            if key in DIRECTIONS and isinstance(value, str) and value in ACTIONS:
                current[key] = value
            if (
                key in RANGES
                and type(value) is int
                and RANGES[key][0] <= value <= RANGES[key][1]
            ):
                current[key] = value
            if key == "gestures" and isinstance(value, bool):
                current[key] = value
    return current


def adjust(current, command):
    new = current.copy()
    if command == "--padrao":
        new = DEFAULTS.copy()
    elif command == "--gestos":
        new["gestures"] = not current["gestures"]
    else:
        key, delta = command.removeprefix("--ajuste:").split(":")
        if delta not in ("+", "-"):
            raise ValueError(command)
        step = 1 if delta == "+" else -1
        if key in DIRECTIONS:
            choices = list(ACTIONS)
            new[key] = choices[(choices.index(current[key]) + step) % len(choices)]
        elif key in RANGES:
            lo, hi = RANGES[key]
            new[key] = min(hi, max(lo, current[key] + step))
        else:
            raise ValueError(command)
    PREFS.parent.mkdir(parents=True, exist_ok=True)
    temp = PREFS.with_suffix(".tmp")
    temp.write_text(json.dumps(new, indent=2) + "\n")
    temp.replace(PREFS)
    current.update(new)


def execute(action):
    target = ACTIONS[action][1]
    if not target:
        return
    if target.startswith(("focus-", "toggle-")):
        cmd = ["niri", "msg", "action", target]
    else:
        cmd = [NOCTALIA, "msg", "panel-toggle", target]
    subprocess.run(cmd, check=True, timeout=2)
