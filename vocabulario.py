"""União local das frequências, da ortografia brasileira e do vocabulário pessoal."""

import math
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "dados"


def entries(extra):
    words = {}
    with (BASE / "pt_50k.txt").open(encoding="utf8") as src:
        for line in src:
            word, count = line.split()
            words[word] = int(count)
    with (DATA / "ptbr.tsv").open(encoding="utf8") as src:
        next(src)
        for line in src:
            word, frequency, level = line.rstrip().split("\t")
            # A fonte brasileira usa uma escala logarítmica de 1 a 255.
            weight = math.exp(int(frequency) * 0.055)
            if word.lower() in words:
                word = word.lower()
            words[word] = max(
                words.get(word, 0),
                min(500, weight) if level == "aceitavel" else 2 * weight,
            )
    for word in (DATA / "conversa.txt").read_text(encoding="utf8").split():
        words[word] = max(words.get(word, 0), 3500)
    # O VERO é uma reserva ortográfica, sem frequência ou expansão de afixos.
    with (DATA / "pt_BR.dic").open(encoding="utf-8-sig") as src:
        next(src)
        for line in src:
            word = line.strip().partition("/")[0]
            if word.islower() and word.isalpha():
                words.setdefault(word, 1)
    # Grafias espúrias das legendas não devem ocupar as três correções.
    for typo in ("voçê", "voce", "voçe", "vocé", "amanhä", "olà"):
        words.pop(typo, None)
    if extra.exists():
        for word in extra.read_text(encoding="utf8").split():
            words[word] = 100000
    return words
