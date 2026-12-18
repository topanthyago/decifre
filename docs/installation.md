# Installation and recovery

**English** · [Português (Brasil)](instalacao.md)

The [template](../molde.html) runs on its own. The Tk editor lets you test swipes with a mouse. The system-wide service captures the touchpad and sends input to the focused window. Keep an external mouse or keyboard access to a terminal available during setup.

## 1. Prepare the environment

Use Linux, Python 3.10 or later, Bash 5 and Git. The examples assume a checkout in `~/decifre`.

```sh
git clone https://github.com/topanthyago/decifre.git ~/decifre
cd ~/decifre
```

**On NixOS** with nixpkgs in `NIX_PATH`, the launcher finds `nix-build` and prepares `.runtime` automatically. To build it ahead of time, run `nix-build runtime.nix -o .runtime`.

**On other distributions**, install virtual environment support, Tk and ALSA headers. Debian and Ubuntu typically need `python3-venv`, `python3-tk` and `libasound2-dev`. For native extensions add `python3-dev` and `build-essential`.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

The launcher checks `.runtime` before `.venv`. Run `./decifre --editor` to practice with a mouse. F8 requests local touchpad capture and Esc releases it. Run `./decifre --test` for simulated input tests.

Run `./decifre --language` to check the current language. English is the default. Select `./decifre --language pt-BR` or `./decifre --language en` with fingers off the touchpad. This restarts an active service and clears practice and preview. Reopen any running editor. For one editor session, use `DECIFRE_LANG=pt-BR ./decifre --editor`.

## 2. Check the device before capture

Run `./decifre --device`. This read-only check selects the first touchpad reported by udev. Verify its identity if several are connected. The global service requires Linux type B multitouch slots, tracking IDs and absolute per-contact positions.

Your session user needs read access. If permission is denied, review the device permissions and local session with the administrator. Avoid running Decifre as root or granting broad access to all input devices.

## 3. Configure Niri

Use Niri with optional configuration includes and virtual pointer support, user systemd, logind, udevadm, flock, notify-send and wtype. Add xdotool for XWayland, Quickshell (`qs`) for suggestions and previews, and the ALSA MIDI sequencer for DJ mode. The [Nix environment](../runtime.nix) provides Python, NumPy, Tk, python-rtmidi, wtype and xdotool.

Generate the example in a Niri terminal. It contains local absolute paths. If the output file already exists, choose another name and compare the files first.

```sh
mkdir -p ~/.config/niri
python3 integracoes/niri.py > ~/.config/niri/decifre.kdl
niri validate -c ~/.config/niri/decifre.kdl
```

Review shortcut conflicts before adding this top-level line to `~/.config/niri/config.kdl`.

```kdl
include "decifre.kdl"
```

The fragment includes the temporary mode file for this session. It assumes Copilot sends `Mod+Shift+F23`. Bind `--switch` to another key if needed. The panel shortcut requires Noctalia.

```sh
niri validate -c ~/.config/niri/config.kdl && niri msg action load-config-file
./decifre --practice
./decifre --status
```

Check gestures in the preview. Press **Super + Alt + F8** to leave practice. Use `./decifre --pointer` for normal pointing. To start automatically at the next login, uncomment `spawn-at-startup` in the fragment after testing.

## 4. Add Noctalia if desired

For Luau plugins on API 32, merge this example into your existing TOML. Preserve the other plugins and widgets and replace the location with the absolute path to [integracoes/noctalia](../integracoes/noctalia/). The plugin calls `~/decifre/decifre`.

```toml
[plugins]
enabled = ["laptopan/decifre"]

[[plugins.source]]
kind = "path"
location = "/home/USER/decifre/integracoes/noctalia"
name = "decifre"

[widget.decifre_mini]
type = "laptopan/decifre:mini"
```

Add `"decifre_mini"` to the desired bar’s widget list. Keep only one source for this plugin ID. Validate before reloading.

```sh
noctalia plugins lint integracoes/noctalia/decifre
noctalia config validate ~/.config/noctalia/config.toml && noctalia msg config-reload
```

## Recover the pointer or remove integration

Lift your fingers. Release capture before stopping the service.

```sh
~/decifre/decifre --pointer
systemctl --user stop decifre-teclado.service
```

If the service has failed, remove only the **temporary** mode file and reload Niri.

```sh
systemctl --user stop decifre-teclado.service
rm -f -- "$XDG_RUNTIME_DIR/decifre-touchpad.kdl"
niri msg action load-config-file
```

To uninstall, remove the include and bindings you added. [Preferences and personal models](privacy.md) live separately. For diagnostics, run `systemctl --user status decifre-teclado.service` and `journalctl --user -u decifre-teclado.service -n 30`. Review logs before sharing.
