# DJ controller

**English** · [Português (Brasil)](dj.pt-BR.md)

Open the [template](../molde.html) and check **DJ layer** to see purple controls over QWERTY. Check **Additions with measurements only** to hide the keyboard. Measure from the top left of the 120 × 75 mm sheet. The record has an 18.5 mm radius and a center 35 mm from the left and 45 mm from the top.

Press **Copilot twice within 350 ms** or select DJ in Noctalia. Press once to return to Swipe or Pointer. **Super + Shift + F8** toggles a preview of the selected deck and commands sent. It cannot confirm the DJ app’s state. Absolute faders can jump to the touched position. Check volume and effects before playing live.

| Area | Action | MIDI in decimal |
| --- | --- | --- |
| Top 1, 2, 3 and ⌫ | Select the main deck | Channel 1, 2, 3 or 4 |
| Q W E R and U I O P | Hotcues 1–8 | Notes 36–43 |
| T and Y | Sync and four-beat loop | Notes 46 and 49 |
| Left of record | Tempo with center snap | CC 16 |
| Record | Touch and turn. Lift to stop scratching | Note 48 and relative CC 17, center 64, 360 steps per turn |
| Right of record | Volume and quick effect parameter | CC 7 and 18 |
| Four rows on the right | Play and Cue for decks 1–4 from top to bottom, keeping the main selection | Notes 44 and 45 on the row’s channel |
| Comma and period | Headphone cue (PFL) and quick effect toggle | Notes 47 and 50 |
| Space | Global crossfader with center snap | CC 8 on channel 1 |

Use up to five contacts at once. Each finger keeps its control and channel until release, even across deck changes. A second finger on the same control is ignored. Leaving DJ releases notes and ends scratching. Local deck selection leaves application focus unchanged.

The reference ELAN reports neither pressure nor contact area. Initial touch height sets velocity from 1 to 127. Slide up to increase intensity or down to reduce it. A physical click with one finger sets maximum intensity. The preview circle grows. Expression uses **CC 20–27** and returns to zero on release. By default, hotcues fire once. Map these independent CCs to effects without retriggering the hotcue.

## Map OpenDJ or Mixxx

Look for **Decifre DJ** with the service running and ALSA sequencer available. The port survives mode changes. The [default layout](../layouts/qwerty.json) uses channels 1–4 for decks and channel 1 for the crossfader. Reorder pads, Sync and Loop with the `dj` field.

1. Keep [Decifre DJ.midi.xml](../midi/Decifre%20DJ.midi.xml) and [Decifre-DJ.js](../midi/Decifre-DJ.js) together under their original names. The script implements 360-step scratch.
2. **OpenDJ** uses `added-mappings/` inside its active configuration folder. Select **Decifre DJ** manually in controller settings if automatic matching fails.
3. **Mixxx** uses `controllers/` inside the active profile. Under **Preferences → Controllers → Decifre DJ**, select the mapping, enable the port and apply.
4. Enable four decks. Check A/B assignment, headphone cue and quick effect. Both apps can respond if both listen to the port.

## First sound check

Set a low volume and load a test track on deck 1. Select 1 and circle the record. Lift to end scratching. Select 2 and tap Play on row 1. Deck 2 should stay selected. Slide its volume and check the corresponding software fader.

Check port discovery and mapping syntax on OpenDJ builds with CLI support.

```sh
grep 'Decifre DJ' /proc/asound/seq/clients
opendj mapping validate "midi/Decifre DJ.midi.xml"
```

The XML covers 77 bindings. The separate pad expression range is available for MIDI learn. Message tests cannot verify sound, engine latency or physical response through paper.
