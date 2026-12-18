"""Ensaio sintético reprodutível. Não mede destreza humana."""

from time import perf_counter

import numpy as np

from gestos import BASE, KEYS, SCALE, Dictionary, fold, resample


def main():
    d = Dictionary()
    rng = np.random.default_rng(923)
    stats = []
    times = []
    # Amostra fixa da lista original, independente da expansão do vocabulário.
    sample = []
    for line in (BASE / "pt_50k.txt").read_text(encoding="utf8").splitlines():
        word = line.split()[0]
        letters = fold(word)
        if letters.isascii() and letters.isalpha() and len(set(letters)) >= 2:
            sample.append(word)
        if len(sample) == 5000:
            break
    for word in rng.choice(sample, size=500, replace=False):
        pts = np.array([KEYS[c] for c in fold(word)]) + rng.normal(
            size=(len(word), 2)
        ) * [0.32, 0.19]
        path = resample(pts)[0] / SCALE
        path[1:-1] = 0.25 * path[:-2] + 0.5 * path[1:-1] + 0.25 * path[2:]
        t = perf_counter()
        choices, _ = d.recognize(path)
        times.append((perf_counter() - t) * 1e3)
        stats.append([choices[0] == word, word in choices[:4], word in choices])
    first, bar, top = np.sum(stats, axis=0)
    med, p95 = np.percentile(times, [50, 95])
    print(
        f"{len(stats)} simulações, {first} em primeiro, {bar} com a barra, {top} nas cinco sugestões. Mediana {med:.1f} ms, p95 {p95:.1f} ms."
    )


if __name__ == "__main__":
    main()
