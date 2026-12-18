"""Deterministic word recognition from keyboard path geometry."""

import re
import unicodedata

import numpy as np

import modelo
from language import LANGUAGE, LANGUAGES
from layout import PROFILE
from vocabulario import BASE, entries

ROWS = tuple(PROFILE["letters"])
KEYS = {
    ch: (i + (11 - len(row)) / 2, j + 0.5)
    for j, row in enumerate(ROWS)
    for i, ch in enumerate(row)
}
SCALE = np.array([1, 1.55], dtype=np.float32)
N = 32
# 9.5 × 26 fits in uint8 with rounding error below 0.28 mm.
PRECISION = np.float32(26)
FRACTIONS = np.linspace(0, 1, N, dtype=np.float32)


def fold(word):
    return "".join(
        c
        for c in unicodedata.normalize("NFD", word.lower())
        if not unicodedata.combining(c)
    )


def nearest(pt):
    x, y = pt
    return min(
        KEYS, key=lambda k: (x - KEYS[k][0]) ** 2 + (1.55 * (y - KEYS[k][1])) ** 2
    )


def resample(points):
    p = np.asarray(points, dtype=np.float32) * SCALE
    length = np.r_[np.float32(0), np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    grid = FRACTIONS * length[-1]
    return np.stack([np.interp(grid, length, axis) for axis in p.T], axis=1), length[-1]


def templates(spellings):
    """Interpolate batches of words with equal segment counts."""
    groups = {}
    for i, word in enumerate(spellings):
        groups.setdefault(len(word), []).append(i)
    paths = np.empty((len(spellings), N, 2), dtype=np.uint8)
    lengths = np.empty(len(spellings), dtype=np.float32)
    coords = np.zeros((128, 2), dtype=np.float32)
    for letter, point in KEYS.items():
        coords[ord(letter)] = point
    coords *= SCALE
    for size, indices in groups.items():
        for offset in range(0, len(indices), 2048):
            ids = indices[offset : offset + 2048]
            chars = "".join(spellings[i] for i in ids).encode("ascii")
            points = coords[np.frombuffer(chars, np.uint8).reshape(-1, size)]
            delta = np.diff(points, axis=1)
            arcs = np.cumsum(np.hypot(delta[:, :, 0], delta[:, :, 1]), axis=1)
            lengths[ids] = arcs[:, -1]
            grid = arcs[:, -1:] * FRACTIONS
            segments = (arcs[:, :-1, None] < grid[:, None, :]).sum(axis=1)
            row = np.arange(len(ids))[:, None]
            start = np.pad(arcs, ((0, 0), (1, 0)))[row, segments]
            ratio = (grid - start) / (arcs[row, segments] - start)
            curves = points[row, segments] + ratio[:, :, None] * delta[row, segments]
            paths[ids] = np.rint(curves * PRECISION)
    return paths, lengths


class Dictionary:
    def __init__(self, extra=None, personal=None, language=LANGUAGE):
        if language not in LANGUAGES:
            raise ValueError(language)
        if extra is None:
            extra = BASE / ("personal-en.txt" if language == "en" else "pessoal.txt")
        words = entries(extra, language)
        vocab, pairs = personal or ({}, {})
        self.context = {w: modelo.bias(row) for w, row in pairs.items()}
        for word, count in vocab.items():
            words[word] = max(words.get(word, 0), min(60000, count * 600))
        self.words = []
        spellings, freq, repeats = [], [], []
        self.taps = {k: [k] for k in KEYS}
        buckets = {}
        for word, count in words.items():
            s = fold(word)
            if language == "en" and re.fullmatch("[a-z]+(?:['’][a-z]+)+", s):
                s = s.replace("'", "").replace("’", "")
            if len(s) == 1 and s in KEYS and word not in self.taps[s]:
                self.taps[s].append(word)
            if len(s) < 2 or not s.isascii() or not s.isalpha():
                continue
            path = re.sub(r"(.)\1+", r"\1", s)
            if len(path) < 2:
                continue
            buckets.setdefault((path[0], path[-1]), []).append(len(spellings))
            spellings.append(path)
            repeats.append(
                sum(1 << (ord(c) - 97) for c in set(re.findall(r"(.)\1", s)))
            )
            self.words.append(word)
            freq.append(count)
        del words
        self.paths, self.lengths = templates(spellings)
        self.prior = np.log(np.array(freq, dtype=np.float32))
        self.repeats = np.asarray(repeats, dtype=np.uint32)
        self.ends = (
            np.array([[KEYS[a], KEYS[b]] for a, b in buckets], dtype=np.float32) * SCALE
        )
        self.buckets = [np.asarray(group, dtype=np.int32) for group in buckets.values()]

    def recognize(self, points, repeated="", previous=""):
        if not len(points):
            return [], False
        p = np.asarray(points, dtype=np.float32)
        if np.max(np.linalg.norm((p - p[0]) * SCALE, axis=1)) < 0.52:
            key = nearest(np.mean(p, axis=0))
            return self.taps[key][:5], True
        # Remove jitter and pauses but keep the final contact point.
        clean = [p[0]]
        for x, y in p[1:-1]:
            if (x - clean[-1][0]) ** 2 + ((y - clean[-1][1]) * 1.55) ** 2 > 0.10**2:
                clean.append((x, y))
        clean.append(p[-1])
        trace, length = resample(clean)
        # Filter by endpoints before scoring all 32 points.
        errors = ((self.ends - trace[[0, -1]]) ** 2).sum((1, 2))
        pool = np.concatenate(
            [self.buckets[i] for i in np.flatnonzero(errors <= errors.min() + 4.5)]
        )
        delta = (self.lengths[pool] - length) / (2.5 + 0.20 * length)
        pool = pool[np.abs(delta) <= max(1.8, np.min(np.abs(delta)) + 0.4)]
        ends = (
            (self.paths[pool, 0] / PRECISION - trace[0]) ** 2
            + (self.paths[pool, -1] / PRECISION - trace[-1]) ** 2
        ).sum(1)
        delta = (self.lengths[pool] - length) / (2.5 + 0.20 * length)
        rough = (
            ends
            + 0.6 * delta**2
            + ((self.paths[pool, ::5] / PRECISION - trace[::5]) ** 2).sum(2).mean(1)
            - 0.04 * self.prior[pool]
        )
        k = min(450, len(rough))
        local = np.argpartition(rough, k - 1)[:k]
        idx = pool[local]
        candidates = self.paths[idx] / PRECISION
        dist = ((candidates - trace) ** 2).sum(2)
        forward, backward = dist.copy(), dist.copy()
        for shift in (-3, -2, -1, 1, 2, 3):
            a = slice(max(0, shift), N + min(0, shift))
            b = slice(max(0, -shift), N - max(0, shift))
            d = ((candidates[:, a] - trace[b]) ** 2).sum(2) + 0.012 * shift**2
            forward[:, a] = np.minimum(forward[:, a], d)
            backward[:, b] = np.minimum(backward[:, b], d)

        # Compare relative shape too, allowing for translation and scale.
        def shape(path):
            centered = path - path.mean(axis=-2, keepdims=True)
            return centered / np.maximum(
                1, np.ptp(path, axis=-2).max(axis=-1)[..., None, None]
            )

        shape_error = ((shape(candidates) - shape(trace)) ** 2).sum(2).mean(1)
        score = (
            0.15 * shape_error
            + 0.14 * ends[local]
            + 0.05 * delta[local] ** 2
            + 0.24 * dist.mean(1)
            + 0.75 * (forward + backward).mean(1)
            - 0.05 * self.prior[idx]
        )
        if repeated:
            mask = sum(1 << (ord(c) - 97) for c in set(repeated))
            score -= 0.26 * ((self.repeats[idx] & mask) != 0)
        row = self.context.get(previous)
        if row:
            score -= np.fromiter(
                (row.get(self.words[i].lower(), 0) for i in idx), np.float32
            )
        ranked = []
        seen = set()
        for i in idx[np.argsort(score)]:
            word = self.words[i]
            if word.lower() not in seen:
                seen.add(word.lower())
                ranked.append(word)
            if len(ranked) == 5:
                break
        return ranked, False
