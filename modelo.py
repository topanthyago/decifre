"""Optional word and pair model trained only on explicitly selected files."""

import json
import math
import os
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

from language import tr

MODEL = Path.home() / ".local/share/decifre" / tr("pairs-en.json", "pares.json")
TOKEN = re.compile(
    tr(r"(?=.{2,32}\Z)[^\W\d_]+(?:['’][^\W\d_]+)*", r"[^\W\d_]{2,32}"), re.UNICODE
)


def train(paths):
    words, pairs = Counter(), Counter()
    for path in paths:
        with Path(path).open(encoding="utf-8-sig") as lines:
            for line in lines:
                previous = None
                for raw in line.split():
                    word = raw.strip("“”‘’.,!?;:()[]{}«»\"'…").lower()
                    if not TOKEN.fullmatch(word):
                        previous = None
                        continue
                    words[word] += 1
                    if previous:
                        pairs[previous, word] += 1
                    previous = None if raw.endswith((".", "?", "!")) else word
    vocabulary = {w: n for w, n in words.most_common(8000) if n >= 3}
    context = {}
    for (a, b), n in pairs.most_common(20000):
        if n >= 3 and a in vocabulary and b in vocabulary:
            context.setdefault(a, {})[b] = n
    return vocabulary, context


def load(path=MODEL):
    try:
        data = json.loads(path.read_text(encoding="utf8"))
        vocab, pairs = data["words"], data["pairs"]

        def valid(row):
            return isinstance(row, dict) and all(
                TOKEN.fullmatch(k) and isinstance(v, int) and v >= 3
                for k, v in row.items()
            )

        if (
            valid(vocab)
            and isinstance(pairs, dict)
            and all(valid(row) for row in pairs.values())
        ):
            return vocab, pairs
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return {}, {}


def bias(row):
    total = sum(row.values())
    return {
        word: min(0.36, 0.11 * math.log1p(count) + 0.18 * count / total)
        for word, count in row.items()
    }


def save(paths, path=MODEL):
    vocab, pairs = train(paths)
    if not vocab:
        raise ValueError(
            tr(
                "No word occurred three times. The previous model is unchanged.",
                "Nenhuma palavra ocorreu três vezes. Modelo anterior preservado.",
            )
        )
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as out:
        json.dump({"words": vocab, "pairs": pairs}, out)
    os.replace(out.name, path)
    words = len(vocab)
    count = sum(map(len, pairs.values()))
    print(
        tr(
            f"Local model saved with {words} {'word' if words == 1 else 'words'} "
            f"and {count} {'pair' if count == 1 else 'pairs'}.",
            f"Modelo local salvo com {words} {'palavra' if words == 1 else 'palavras'} "
            f"e {count} {'par' if count == 1 else 'pares'}.",
        )
    )


if __name__ == "__main__":
    try:
        save(sys.argv[1:])
    except (OSError, ValueError) as err:
        sys.exit(str(err))
