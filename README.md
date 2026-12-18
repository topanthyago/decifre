# Decifre

**English** · [Português (Brasil)](README.pt-BR.md)

**Swipe to type or play four DJ decks on your laptop touchpad.** Trace a paper overlay, glide through a word, then press Copilot twice to turn the same surface into a MIDI controller for OpenDJ or Mixxx. Word recognition runs locally in English or Brazilian Portuguese.

| Swipe keyboard | DJ controller |
| --- | --- |
| [![Keyboard with symbols and three correction zones](layouts/svg/teclado.svg)](docs/usage.md) | [![Record, faders and four sets of transport controls](layouts/svg/dj.svg)](docs/dj.md) |

[Install](docs/installation.md) · [Learn the gestures](docs/usage.md) · [Make a layout](layouts/README.md) · [Map MIDI](docs/dj.md) · [Contribute](CONTRIBUTING.md)

## Try the template offline

[Download the ZIP](https://github.com/topanthyago/decifre/archive/refs/heads/main.zip), extract it and open **[molde.html](molde.html)** in a browser. Check the 120 × 75 mm outline against marks on paper before tracing.

Expand **Customize layout** to change letters, symbols and pads. Download JSON for Decifre or SVG for printing. The [four starter layouts](layouts/README.md) include a coding layout and a right-handed hotcue bank.

## Try typing on Linux

```sh
git clone https://github.com/topanthyago/decifre.git ~/decifre
cd ~/decifre
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
./decifre --editor
```

In the editor, drag the mouse from **H → E → L → O** and release to write “hello”. The editor needs Tk and X11 or XWayland. On NixOS the launcher can build [runtime.nix](runtime.nix). To type in other apps, follow the [session setup and recovery guide](docs/installation.md).

English is the default. Use `./decifre --language pt-BR` for Brazilian Portuguese or `./decifre --language en` to switch back. This changes the interface and dictionary, restarts an active service and keeps each language’s personal vocabulary separate. Reopen the editor after switching. The standalone template has its own language link.

## Touch controls

| Mode | Try it |
| --- | --- |
| **Swipe** | Tap a letter or trace a word. Up to three alternatives appear above the bar for 18 seconds. |
| **Gestures in Swipe** | Move two fingers close together to steer the pointer. Spread them for window navigation or scrolling. |
| **DJ** | Select a deck at the top. Use the record, eight hotcues and faders. Play and Cue stay available on all four decks. |
| **Pointer** | Give the touchpad back to Niri and dismiss suggestions. |

With the [sample bindings](integracoes/niri.py), **Copilot** switches between Swipe and Pointer. Press **twice** for DJ. **Ctrl + Copilot** turns the touchpad off or resumes it. **Super + Alt + F8** lets you practice without sending input.

## Compatibility and privacy

The system-wide service targets Linux with Niri, Wayland and systemd. Quickshell displays suggestions and previews. The [Noctalia plugin](integracoes/noctalia/decifre) is optional. The reference machine is an MSI Venture 16 AI with a five-contact ELAN 04F3:3282 touchpad. Other devices may require geometry or driver changes.

The reference sensor reports neither finger area nor pressure. Vertical position and physical clicks control MIDI velocity. Check touch response and audio on your own equipment before performing.

Personal training reads only files you choose. Corrections use Backspace in the focused window. Pick an alternative before moving the cursor or typing on another keyboard. [Read about local data](docs/privacy.md).

## License

Original code, templates and examples use the [MIT license](LICENSE). [Third-party dictionaries and lists](dados/README.md) keep their original terms and credits.
