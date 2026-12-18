"""Build a local vocabulary for one language at a time."""

import math
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "dados"


def frequencies(language):
    return DATA / "en_50k.txt" if language == "en" else BASE / "pt_50k.txt"


def entries(extra, language):
    words = {}
    with frequencies(language).open(encoding="utf8") as src:
        for line in src:
            word, count = line.split()
            if language == "en":
                word = word.replace(chr(96), "'")
            words[word] = int(count)
    if language == "pt-BR":
        add_portuguese(words)
    else:
        for word in (
            "touchpad",
            "trackpad",
            "hotcue",
            "crossfader",
            "fader",
            "linux",
            "midi",
            "wayland",
            "workspace",
            "emoji",
            "github",
            "app",
            "lol",
            "btw",
            "brb",
            "idk",
        ):
            words[word] = max(words.get(word, 0), 3500)
        # The subtitle corpus tokenizes most contractions into separate pieces.
        for word in (
            "I'm",
            "I'll",
            "I've",
            "I'd",
            "don't",
            "can't",
            "won't",
            "isn't",
            "it's",
            "that's",
            "we're",
            "we'll",
            "you're",
            "they're",
            "didn't",
            "wouldn't",
            "doesn't",
            "how's",
            "what's",
            "let's",
            "there's",
            "haven't",
            "couldn't",
        ):
            words.pop(word.lower(), None)
            words[word] = max(words.get(word, 0), 100000)
    if extra.exists():
        for word in extra.read_text(encoding="utf8").split():
            words[word] = 100000
    return words


def add_portuguese(words):
    with (DATA / "ptbr.tsv").open(encoding="utf8") as src:
        next(src)
        for line in src:
            word, frequency, level = line.rstrip().split("\t")
            # The Brazilian source uses a logarithmic scale from 1 to 255.
            weight = math.exp(int(frequency) * 0.055)
            if word.lower() in words:
                word = word.lower()
            words[word] = max(
                words.get(word, 0),
                min(500, weight) if level == "aceitavel" else 2 * weight,
            )
    for word in (DATA / "conversa.txt").read_text(encoding="utf8").split():
        words[word] = max(words.get(word, 0), 3500)
    # VERO supplies fallback spellings without frequency or affix expansion.
    with (DATA / "pt_BR.dic").open(encoding="utf-8-sig") as src:
        next(src)
        for line in src:
            word = line.strip().partition("/")[0]
            if word.islower() and word.isalpha():
                words.setdefault(word, 1)
    # Exclude subtitle misspellings from correction slots.
    for typo in ("voçê", "voce", "voçe", "vocé", "amanhä", "olà"):
        words.pop(typo, None)
