"""Gera um fragmento KDL para revisão. Não modifica a configuração do Niri."""

import json
import os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
runtime = Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
binary = json.dumps(str(root / "decifre"), ensure_ascii=False)
config = json.dumps(str(runtime / "decifre-touchpad.kdl"), ensure_ascii=False)
print(f"""// Decifre • revise os atalhos e inclua este arquivo no config.kdl
include optional=true {config}
// Para iniciar automaticamente em Swipe, remova as duas barras da linha abaixo.
// spawn-at-startup {binary}
binds {{
    Mod+Shift+F23 repeat=false hotkey-overlay-title="Copilot · Swipe, ponteiro ou DJ" {{ spawn {binary} "--trocar"; }}
    Ctrl+Mod+Shift+F23 repeat=false {{ spawn {binary} "--alternar"; }}
    Mod+F8 repeat=false {{ spawn {binary} "--alternar"; }}
    Mod+Shift+F8 repeat=false {{ spawn {binary} "--previa"; }}
    Mod+Alt+F8 repeat=false {{ spawn {binary} "--treino"; }}
    Mod+Ctrl+F8 repeat=false {{ spawn "noctalia" "msg" "panel-toggle" "laptopan/decifre:panel"; }}
}}""")
