# How Decifre works

**English** · [Português (Brasil)](arquitetura.md)

The standalone Tk editor and the desktop service share a word recognizer. The service connects the device to the desktop.

| Stage | Source | Responsibility |
| --- | --- | --- |
| Startup | [decifre](../decifre), [sessao](../sessao) | Select Python, start the user unit and distinguish one or two Copilot presses |
| Language | [language.py](../language.py) | Resolve the process override, user preference or English fallback. Select labels and personal data paths |
| Device | [touchpad.py](../touchpad.py), [contatos.py](../contatos.py) | Discover the pad via udev, read axes and reconstruct contacts from Linux slots |
| Modes | [modos.py](../modos.py) | Switch capture, manage the temporary Niri include and restore session mode |
| Layout | [layout.py](../layout.py) | Validate keys and controls. `DECIFRE_LAYOUT` overrides the installed profile |
| Gestures | [superficie.py](../superficie.py), [edicao.py](../edicao.py) | Route typing, correction, editing, scrolling, navigation, cursor and DJ input |
| Words | [gestos.py](../gestos.py), [vocabulario.py](../vocabulario.py), [modelo.py](../modelo.py) | Build reference paths, rank words and apply local frequencies |
| Desktop | [teclado.py](../teclado.py), [ponteiro.py](../ponteiro.py), [acoes.py](../acoes.py) | Check focus and session, send events and invoke known Niri and Noctalia actions |
| MIDI | [controladora.py](../controladora.py), [midi](../midi/) | Convert position and motion into notes and CCs. The DJ application interprets the mapping and produces audio |
| Display | [previa.py](../previa.py), [previa.qml](../previa.qml), [Dj.qml](../Dj.qml) | Stream local state, draw previews and send a suggestion number with a temporary identifier |

## Coordinates and continuity

- Device axes normalize to a 117 × 72 mm sensor. Mapping to paper adds 1.5 mm per edge.
- Typing uses ten columns and three rows. The outer 4% on each side makes edge keys easier to reach. HTML dividers follow the recognizer’s weighted distance.
- The recognizer resamples paths to 32 points and selects candidates by endpoints. Scores combine shape, length and frequency. The active language’s sources merge in memory.
- DJ contacts keep their initial control and channel. Switching decks affects new contacts. Leaving DJ releases notes. Scratch uses relative angular steps with a dead zone at the center to prevent abrupt direction changes.
- The service reuses capture between Swipe and DJ and waits for held fingers to lift. Pointer releases the device to the compositor.

## Choose a test

Use `test_language.py` for languages and compatibility, `test_layout.py` for JSON, `test_decifre.py` for recognition and Tk, `test_edicao.py` for corrections, `test_superficie.py` for multitouch, `test_modos.py` for transitions, `test_teclado.py` for focus and `test_controladora.py` for MIDI. The [browser test](../scripts/test-molde.cjs) covers import, export, languages and scale.

`./decifre --benchmark` measures recognition on 500 synthetic word paths. It excludes hardware, compositor and audio engine latency.
