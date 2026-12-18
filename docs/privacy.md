# Privacy and local data

**English** · [Português (Brasil)](privacidade.md)

Decifre processes contacts and recognizes words locally. Setup may download dependencies. Typing works offline after installation.

The service checks session lock and the focused window before sending text or shortcuts to the active app. It does not read field contents, clipboard data or physical keyboard events. It cannot detect field changes inside a window. Choose suggestions before moving the cursor or typing on another keyboard.

## Where data lives

| Location | Contents | Control |
| --- | --- | --- |
| `~/.config/decifre/language` | Language for the interface and recognition | Set `./decifre --language en` or `./decifre --language pt-BR` |
| `personal-en.txt` or `pessoal.txt` in the checkout | Higher-priority terms for English or Portuguese | Optional and ignored by Git. Edit and restart the service |
| `~/.local/share/decifre/pairs-en.json` or `pares.json` | Personal word and pair counts for the selected language | Explicit training replaces that model. Move it elsewhere and restart to disable |
| `~/.config/decifre/layout.json` | Layout name, letters, symbols and DJ order | Activate a different layout or restore QWERTY |
| `~/.config/decifre/gestos.json` | Finger spacing and actions | Reset in the panel or with `./decifre --defaults` |
| `$XDG_RUNTIME_DIR/decifre-barra.json` | Mode, language, settings and discrete regions for Noctalia | Excludes suggested words |
| `$XDG_RUNTIME_DIR/decifre-previa.sock` | Temporary suggestions, controller state and gesture points when preview is enabled | Switch to Pointer before entering sensitive information or sharing a screen |

**Preview and suggestions are independent.** Hiding the keyboard still leaves suggestions above the bar for up to 18 seconds. They disappear when you leave Swipe.

The MIDI port is local. Connected applications may receive DJ controls. Swipe practice sends no keystrokes and does not simulate audio.

Report issues with fictional examples. Keep conversation exports, personal models and full desktop captures private. Store training files outside the project or under the ignored `local/` directory.
