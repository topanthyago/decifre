# Create a Decifre layout

**English** · [Português (Brasil)](README.pt-BR.md)

One JSON profile sets letters, symbols and the hotcue row for the keyboard, preview and controller. Use SVG for printing or editing in a vector editor.

| Start here | What changes |
| --- | --- |
| [QWERTY](qwerty.json) | Default layout with numbers on top |
| [QWERTZ](qwertz.json) | Swaps Y and Z |
| [Coding](programacao.json) | Groups brackets, braces, parentheses and operators |
| [Mirrored DJ bank](dj-invertido.json) | Moves hotcues 1–4 to the right and swaps Sync and Loop |

## In a browser

1. Open [molde.html](../molde.html) locally and expand **Customize layout**. No server is required.
2. Choose **Open JSON** and load a sample. Try swapping Y and Z. While a key is duplicated, the preview keeps the last valid version.
3. Check **DJ layer** to see pads. Select **Additions with measurements only** to hide letters.
4. Choose **Download layout JSON** to save your profile or **Download layer SVG** for the visible 120 × 75 mm drawing. Screen calibration does not affect the exported size.
5. Activate the downloaded JSON separately using the steps below.

## In a text editor

Save this example as `layouts/local/mine.json`. Git ignores `layouts/local/`.

```json
{
  "name": "My keyboard",
  "letters": ["qwertyuiop", "asdfghjkl", "zxcvbnm"],
  "symbols": ["1234567890", "@#$%&*-+=", "!?/:;()"],
  "dj": "1234SL5678"
}
```

- **name** accepts 1–60 printable characters.
- **letters** uses a–z once each in lowercase rows of 10, 9 and 7. Accents come from alternatives and the dictionary.
- **symbols** uses the same lengths. Enter one printable ASCII character per position without spaces. JSON escapes backslash as `\\` and double quotes as `\"`.
- **dj** maps the ten top-row positions. Include 1–8 for hotcues, S for Sync and L for a four-beat loop exactly once each.

For a question mark on Z, change the last symbol row to `"?!/:;()"`. For Sync and Loop on the left, use `"SL12345678"`. Profiles contain data only and must use UTF-8 with a 16 KiB limit. The editor and CLI still accept older `nome`, `letras`, `simbolos` and `dj` profiles. New exports use English keys in both languages.

## Test and activate

From the project root, validate the file and preview it temporarily.

```sh
./decifre --layout validate layouts/programacao.json
DECIFRE_LAYOUT="$PWD/layouts/programacao.json" ./decifre --editor
```

Tk shows the letters. Use HTML to check symbols and pads. Substitute your saved file for the sample. **Activation replaces the personal profile** at `~/.config/decifre/layout.json`. Keep a copy to restore it later. An invalid file leaves the previous one intact.

```sh
./decifre --layout activate layouts/programacao.json
systemctl --user try-restart decifre-teclado.service
```

Reopen the editor. To restore the default, repeat both commands with `layouts/qwerty.json`. You can also validate without keyboard dependencies using `python3 layout.py validate path.json`.

## Print templates

[Keyboard](svg/teclado.svg) · [DJ over keyboard](svg/dj.svg) · [DJ only](svg/dj-limpo.svg)

Print at 100% with page fitting off. Measure the rectangle before cutting. For tracing, compare both axes to paper marked against your own touchpad. Avoid pressure on the screen.

The reference is 120 × 75 mm with a centered 117 × 72 mm active area. Scaling the SVG changes only the paper. For another sensor geometry, review [contatos.py](../contatos.py), [edicao.py](../edicao.py), [controladora.py](../controladora.py) and [the template](../molde.html). Editing areas and all four transport rows stay fixed across profiles.
