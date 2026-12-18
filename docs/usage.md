# Using Decifre

**English** · [Português (Brasil)](uso.md)

New sessions start in **Swipe**. These shortcuts assume the [Niri setup](installation.md). Lift your fingers before switching modes and check the notification. An external mouse remains independent.

| Shortcut | Action |
| --- | --- |
| **Copilot** | Switch between Pointer and Swipe, or resume the previous mode if off |
| **Copilot twice** | Enter [DJ mode](dj.md). Press once to return |
| **Ctrl + Copilot** or **Super + F8** | Turn the touchpad off or resume |
| **Super + Shift + F8** | Toggle the Swipe or DJ preview |
| **Super + Ctrl + F8** | Toggle Noctalia settings |
| **Super + Alt + F8** | Start or end practice without sending input |

## Write a word

Tap a letter lightly or glide through **H → E → L → O** and lift. Decifre inserts its best guess followed by a space. A 160 ms pause near a letter favors a double letter. For contractions, trace the letters alone. Try **D → O → N → T** for “don't”.

The next three guesses appear above the Noctalia bar on the internal display for up to 18 seconds, even with the preview closed. Tap a numbered area at the top or click a floating button. The suggestions disappear when you leave Swipe or change windows. Automatic punctuation adjustment lasts five seconds. A single letter may offer accented variants.

These controls follow the [default QWERTY layout](../layouts/README.md).

| Area | Tap | Click or hold |
| --- | --- | --- |
| Letter | Type it | Click physically or hold for 550 ms and release for the symbol |
| Bottom center | Space | Click for suggestion 2. If unavailable, nothing changes |
| Anywhere on bottom strip | Comma, Space or period | Drag 4 mm per character or 6 mm per line. Turn upward without lifting, even beyond the strip |
| Top left (first 12 × 9 mm) | Esc | Sends Escape to the focused app |
| Left of A (⇥) | Apply the next visible suggestion, cycling back to the original. With no suggestions, send Tab | Physically click to send Tab directly for app autocomplete or navigation |
| Right of L | Shift+Enter | The app interprets the shortcut |
| Beside Z and M | Shift for one initial, Enter | Hold Shift for 500 ms to lock Caps. Tap to unlock |
| Top right ⌫ | Delete one character | Hold lightly for 450 ms to repeat every 100 ms. Click physically for one Ctrl+Backspace to delete the previous word |
| Rest of top strip | Pick correction 1, 2 or 3 | Replaces the last Decifre entry |

For several symbols, hold Space still for 320 ms until **123** appears on the bar. Tap one letter at a time with another finger. Release Space last. Moving first starts cursor control. Landing both fingers together starts a normal two-finger gesture.

~~~text
Q W E R T Y U I O P     1 2 3 4 5 6 7 8 9 0
 A S D F G H J K L       @ # $ % & * - + =
   Z X C V B N M           ! ? / : ; ( )
~~~

**Correct immediately.** Decifre checks the session lock and focused window. It uses Backspace to replace entries or move punctuation before an automatic space. It cannot see field changes, physical typing or cursor moves within that window. Enter may send a message or run a command. Use practice first and switch to Pointer before sharing the screen or entering sensitive information.

## Gestures in Swipe

Initial spacing between finger centers sets the function for the whole gesture. **Super + Alt + F8** opens the preview in Swipe practice. Check distances and actions without typing, clicking, scrolling or changing windows. Press again to type. Switching modes also ends practice.

| Fingers | Movement | Default action |
| --- | --- | --- |
| One | Tap or glide | Letter or word |
| Two, up to 24 mm apart | Move together, tap, or press physically and move | Point, click or drag |
| Two, over 24 and under 48 mm apart | Brief tap | Right-click |
| Two, medium spacing | ← or → | Focus adjacent Niri column |
| Two, medium spacing | ↑ or ↓ | Workspace above or below |
| Two, medium spacing | ↖ or ↗ | Overview or applications |
| Two, medium spacing | ↙ or ↘ | Clipboard or control center |
| Two, medium spacing | Pinch or spread | Overview or applications |
| Two, 48 mm or more | Horizontal or vertical movement | Scroll |
| Three or more | Touch before releasing | Cancel the current gesture. Completed movements remain |

Land both fingers together. Tap within 260 ms to click. To navigate, move the midpoint or change spacing by 13 mm. Lift one finger to confirm or return to the starting position before lifting to cancel.

### Bar and preview

Click the Noctalia miniature to open settings. Green means Swipe, blue Pointer, orange DJ, yellow practice and gray Off. Right-click to toggle the bottom-right preview. It shows keys, paths, distances and pending actions without taking focus or intercepting clicks.

**Distance and mouse** sets thresholds, minimum travel and speed. In **Gesture actions**, use − and + to map directions and pinches, including switching monitors, opening the optional Touch menu or doing nothing. Toggle **Gestures on** for typing only. **Reset defaults** restores the original bindings and thresholds in `~/.config/decifre/gestos.json`.

The bar reads temporary state from `$XDG_RUNTIME_DIR/decifre-barra.json`. With preview enabled, touched regions appear until release. Suggestions and precise positions travel to Quickshell over a local socket. Preview and practice start off after a restart.

## Trace the paper overlay

Open [molde.html](../molde.html) offline on the reference 29″ LG ultrawide at 2560 × 1080. Turn off the pad with **Ctrl + Copilot**. Mark its width and height on thin paper. Compare both marks to the black outline and adjust both axes before **Tracing mode**. Trace lightly without pressing on the display. Cut away from the screen. Press **Copilot** to resume, then once more if it says Pointer. Check sensitivity through the paper on your device.

Already attached the paper? Choose **Additions with measurements only**. Existing letters and dividers stay put. Each strip is 9 mm high. Measure from the left edge at 12, 34, 68 and 102 mm on top and 20 and 100 mm below. Side shortcuts extend 10 mm inward from 31 to 50.7 mm below the top.

The [Venture 16 AI A2HMTG measurement](https://www.notebookcheck.net/MSI-Venture-16-AI-A2HMTG-laptop-review-Basic-budget-business.1240255.0.html) is 120 × 75 mm. The ELAN 04F3:3282 reports a 117 × 72 mm active area. Sensor centering and corner radius are estimates. When changing geometry, compare the SVG to `Frames.feed`, `KEYS`, `nearest` and `edicao.zone`.

## Command line and editor

Run `./decifre --help` for the command list. Use `--status` to check mode, `--switch` to change Pointer/Swipe and `--toggle` to suspend or resume. Select `--pointer`, `--swipe`, `--dj` or `--off` directly. Toggle `--preview`, `--practice` or `--gestures`. Running `./decifre --adjust:near:+` increases the mouse threshold by 1 mm.

The user service `decifre-teclado` keeps the dictionary loaded in all four modes. It opens the ELAN only for Swipe or DJ. Niri reads the pad in Pointer via `$XDG_RUNTIME_DIR/decifre-touchpad.kdl`. The service restores mode within a session and stops at graphical logout.

Run `./decifre --editor` to see the active layout and test with a mouse. Before F8 local capture, turn the global pad off with Ctrl + Copilot. Esc releases it. Use 1–5 to select an editor suggestion and Ctrl+Shift+C to copy all. Closing discards editor text.

## Languages and local recognition

English is the default. Run `./decifre --language pt-BR` for Brazilian Portuguese and `./decifre --language en` to return. Changing the setting restarts an active service. Reopen the editor after switching. Legacy Portuguese command names and layouts still work.

The service uses multitouch slots on the first udev touchpad. The editor uses ABS_X, ABS_Y and BTN_TOUCH. Decifre resamples paths into 32 points, narrows candidates by endpoints and compares shape, length and word frequency. Eight-bit coordinates keep the index compact. Different words can share a path. Recognition works offline without automatic training or recording.

Add one word per line to `personal-en.txt` for English or `pessoal.txt` for Portuguese in the project root. Restart the service. Swipes use A–Z after accent folding, with internal apostrophes supported in English. Type hyphenated or single-key forms manually.

### Train on selected text

Export only material you choose as UTF-8 plain text. The command below replaces the active language’s model and restarts a running service, ending practice and preview.

~~~sh
~/decifre/decifre --learn ~/Documents/conversation.txt ~/Documents/terms.txt
~~~

Words of 2–32 characters and word pairs need three occurrences. Decifre stores up to 8,000 words and 20,000 pairs with counts in `~/.local/share/decifre/pairs-en.json` or `pares.json` for Portuguese, mode 600. These counts can reveal private information. No files are discovered automatically. To disable the model, move its file elsewhere and run `systemctl --user restart decifre-teclado.service`. Pairs influence close guesses within five seconds of the previous word in the same window. Practice mode is independent of training.

### Interaction references

Suggestions draw on [Gboard help](https://support.google.com/gboard/answer/2811346?hl=en). Double-letter pauses and post-swipe alternatives draw on [SwiftKey Flow](https://support.microsoft.com/en-gb/swiftkey-keyboard/what-is-flow-and-how-do-i-enable-it-with-microsoft-swiftkey-keyboard). Other references include [Google’s trackpad research](https://research.google/pubs/hotstrokes-word-gesture-shortcuts-on-a-trackpad/) and [FlorisBoard’s open implementation](https://github.com/florisboard/florisboard/blob/main/app/src/main/kotlin/dev/patrickgold/florisboard/ime/text/gestures/StatisticalGlideTypingClassifier.kt). Decifre implements its own scoring and weights.

The reference ELAN exposes BTN_LEFT, positions and five contacts. The kernel supports CONFIG_HID_HAPTIC, but this device reports neither haptic usage page 0x0E nor EV_FF effects. The physical click is input. Programmable feedback is visual.
