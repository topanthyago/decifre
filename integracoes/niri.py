"""Print a KDL fragment for review without modifying Niri."""

import json
import os
from pathlib import Path

root = Path(__file__).resolve().parents[1]
runtime = Path(os.environ.get("XDG_RUNTIME_DIR", f"/run/user/{os.getuid()}"))
binary = json.dumps(str(root / "decifre"), ensure_ascii=False)
config = json.dumps(str(runtime / "decifre-touchpad.kdl"), ensure_ascii=False)
print(f"""// Decifre • review these bindings and include this file in config.kdl
include optional=true {config}
// Uncomment the next line to start in Swipe mode at login.
// spawn-at-startup {binary}
binds {{
    Mod+Shift+F23 repeat=false hotkey-overlay-title="Copilot · Swipe, pointer or DJ" {{ spawn {binary} "--switch"; }}
    Ctrl+Mod+Shift+F23 repeat=false {{ spawn {binary} "--toggle"; }}
    Mod+F8 repeat=false {{ spawn {binary} "--toggle"; }}
    Mod+Shift+F8 repeat=false {{ spawn {binary} "--preview"; }}
    Mod+Alt+F8 repeat=false {{ spawn {binary} "--practice"; }}
    Mod+Ctrl+F8 repeat=false {{ spawn "noctalia" "msg" "panel-toggle" "laptopan/decifre:panel"; }}
}}""")
