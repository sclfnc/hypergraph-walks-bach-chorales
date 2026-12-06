"""The measures of the comparison with the literature, on one chorale at a time: definitions only, applied by notebooks 06, 08 and 10 to 14.

A chorale is pitch p and attack a, four voices (soprano, alto, tenor, bass) by cells of a sixteenth, a rest -1; bar is the position of
each cell in its bar. A beat is a cell whose position in the bar is a multiple of 4.
"""
from functools import lru_cache
from itertools import combinations

import numpy as np

REST = -1
PAIRS = list(combinations(range(4), 2))
# the length classes of a note, in cells: two are an eighth note, four a quarter
LENGTHS = np.array([1, 2, 3, 4, 6, 8, 12, 16])
# the chords that a beat can have, as the intervals above the root; triads first, which is the order of a tie
TEMPLATES = [("major", (0, 4, 7)), ("minor", (0, 3, 7)), ("diminished", (0, 3, 6)), ("major", (0, 4, 7, 10)), ("minor", (0, 3, 7, 10)),
             ("diminished", (0, 3, 6, 10)), ("diminished", (0, 3, 6, 9)), ("major", (0, 4, 7, 11))]


def ratio(a, b):
    return a / b if b else np.nan


def lengths(p, a):
    """The length of each note of one voice, in cells, to the nearest class of LENGTHS on a log scale."""
    on = np.flatnonzero(a)
    n = np.append(on[1:], len(p)) - on
    return LENGTHS[np.abs(np.log2(n[:, None] / LENGTHS)).argmin(axis=1)]


def family(p, a, bar):
    """The measures of one chorale: the eight of the family, and the parallel fifths and octaves with the pairs of steps they come from."""
    n = min(len(bar), p.shape[1])
    p, a, bar = p[:, :n], a[:, :n].astype(bool), bar[:n]
    sounding, place = p >= 0, bar % 4
    out = {}

    # direction after a step and after a leap, in the three lower voices: the next move, when there is one, keeps the direction
    kept, cases, wide = {"step": 0, "leap": 0}, {"step": 0, "leap": 0}, np.nan
    for v in (1, 2, 3):
        x = p[v][a[v] & sounding[v]]
        if v == 2 and len(x) > 1:
            wide = float(x.max() - x.min() > 16)
        move, after = np.diff(x)[:-1], np.diff(x)[1:]
        for k, case in (("step", (move != 0) & (np.abs(move) <= 2)), ("leap", np.abs(move) >= 7)):
            case = case & (after != 0)
            kept[k] += (case & (np.sign(move) == np.sign(after))).sum()
            cases[k] += case.sum()
    out["after step"], out["after leap"] = ratio(kept["step"], cases["step"]), ratio(kept["leap"], cases["leap"])

    # the tenor spans more than a tenth (16 semitones)
    out["range T"] = wide

    # the attacks of the alto and the tenor off the beat that clash with the soprano or the bass: a second or a seventh
    clash = total = 0
    for v in (1, 2):
        for r in (0, 3):
            m = a[v] & (place != 0) & sounding[v] & sounding[r]
            clash += np.isin(np.abs(p[v][m] - p[r][m]) % 12, [1, 2, 10, 11]).sum()
            total += m.sum()
    out["dissonance"] = ratio(clash, total)
    out["attacks per cell"] = float(a[1:].mean())

    # adjacent voices that cross: the lower one above the upper
    cross = np.zeros(n, bool)
    for u, w in ((0, 1), (1, 2), (2, 3)):
        cross |= sounding[u] & sounding[w] & (p[w] > p[u])
    out["crossing"] = float(cross.mean())

    # on the beats, the soprano and the alto, or the alto and the tenor, more than an octave apart
    beats = np.flatnonzero(place == 0)
    wide_sa = sounding[0, beats] & sounding[1, beats] & (p[0, beats] - p[1, beats] > 12)
    wide_at = sounding[1, beats] & sounding[2, beats] & (p[1, beats] - p[2, beats] > 12)
    out["spacing"] = float((wide_sa | wide_at).mean()) if len(beats) else np.nan
    out["eighths share"] = float(np.mean(np.concatenate([lengths(p[v], a[v]) for v in (1, 2, 3)]) == 2))

    # parallel fifths and octaves between two voices: both change in the same direction, one attacks, the interval mod 12 stays a fifth or an octave
    parallel = steps = 0
    for u, w in PAIRS:
        ok = sounding[u, 1:] & sounding[u, :-1] & sounding[w, 1:] & sounding[w, :-1] & (a[u, 1:] | a[w, 1:])
        du, dw = p[u, 1:] - p[u, :-1], p[w, 1:] - p[w, :-1]
        before, after = np.abs(p[u, :-1] - p[w, :-1]) % 12, np.abs(p[u, 1:] - p[w, 1:]) % 12
        parallel += (ok & (np.sign(du) == np.sign(dw)) & (du != 0) & (before == after) & ((after == 7) | (after == 0))).sum()
        steps += ok.sum()
    out["parallels"], out["steps"] = int(parallel), int(steps)
    return out


def pitch_classes(p, t):
    """The pitch classes sounding in the cell t, as the bits of a number."""
    return sum(1 << (int(x) % 12) for x in set(p[p[:, t] >= 0, t] % 12))


@lru_cache(maxsize=None)
def best_chord(classes, bass):
    """The template and root that fit a set of pitch classes (the bits of a number) best, the bass (a pitch class or None) breaking a tie."""
    best = None
    for order, (quality, template) in enumerate(TEMPLATES):
        for root in range(12):
            members = sum(1 << ((root + i) % 12) for i in template)
            score = (classes & members).bit_count() - (classes & ~members).bit_count() - (members & ~classes).bit_count()
            key = (score, classes >> root & 1, -order, root == bass)
            if best is None or key > best[0]:
                best = (key, (root, quality))
    return best[1]


def chord(p, t):
    """The chord of the beat at cell t: the template and root that fit the pitch classes sounding there, or None."""
    classes = pitch_classes(p, t)
    if classes.bit_count() < 2:
        return None
    return best_chord(classes, int(p[3, t]) % 12 if p[3, t] >= 0 else None)


def cadences(p, bar, fermata):
    """The class of the cadence at each fermata: how the root moves into the final chord, its quality and whether the bass has the root."""
    n = min(len(bar), p.shape[1])
    beats = [t for t in range(n) if bar[t] % 4 == 0]
    chords = {t: chord(p, t) for t in beats}
    ends = [int(t) for t in np.flatnonzero(np.diff(np.r_[0, (fermata > 0).astype(int)]) == 1) if t < n]
    out = []
    for s in ends:
        last = max(t for t in beats if t <= s)
        final = chords[last]
        if final is None:
            out.append((s, "no chord"))
            continue
        # the nearest of the four beats before whose root differs from the final chord's
        before = next((chords[t] for t in [t for t in beats if t < last][::-1][:4] if chords[t] and chords[t][0] != final[0]), None)
        motion = "none" if before is None else {7: "falls a fifth", 5: "rises a fifth", 10: "rises a step"}.get((before[0] - final[0]) % 12, "other")
        root_position = p[3, last] >= 0 and p[3, last] % 12 == final[0]
        out.append((s, f"{motion}, {final[1]}, {'root position' if root_position else 'inverted'}"))
    return out


def tokens(p, a):
    """The alto, the tenor and the bass of each cell, as numbers that do not change with transposition (the copy measure reads these): one integer for
    each distinct cell, so that two cells have the same number only when they are the same. A voice that rests is told apart from every pitch, and the
    other voices are still read, from the bass, or from the tenor or the alto when the bass rests."""
    rests = p[1:] == REST
    bass = p[3]
    # the voice that the others are measured from: the bass, else the tenor, else the alto
    ref = np.where(~rests[2], p[3], np.where(~rests[1], p[2], p[1]))
    before = np.where(np.r_[REST, bass[:-1]] == REST, bass, np.r_[REST, bass[:-1]])
    # 0 is a rest, an interval is its size + 128 (a voice never lies more than 127 semitones from another)
    fields = np.where(rests, 0, np.array([p[1] - ref, p[2] - ref, bass - before]) + 128)
    code = (fields[0] * 256 + fields[1]) * 256 + fields[2]
    return (code * 8 + (a[1:].astype(int) * [[4], [2], [1]]).sum(0)).tolist()


def longest_run(seq, others, cap=None):
    """The longest run of consecutive tokens of seq that occurs in one of the sequences of others, at most cap."""
    lo, hi = 0, min(len(seq), cap or len(seq))
    while lo < hi:
        n = (lo + hi + 1) // 2
        mine = {tuple(seq[k:k + n]) for k in range(len(seq) - n + 1)}
        theirs = {tuple(o[k:k + n]) for o in others for k in range(len(o) - n + 1)}
        if mine & theirs:
            lo = n
        else:
            hi = n - 1
    return lo


def quads(p, beats, segment=None):
    """The configurations of two voices over a quarter note: the pair of voices, and the pitches of each at a beat and at the next one, in one segment."""
    p = np.where(p < 0, -1, p)
    seen = set(beats)
    return [(q, p[u, t], p[u, t + 4], p[w, t], p[w, t + 4]) for t in beats
            if t + 4 in seen and t + 4 < p.shape[1] and (segment is None or segment[t] == segment[t + 4]) for q, (u, w) in enumerate(PAIRS)]


# the chords of the basic errors, as the intervals above the root: the triads, including the augmented, and the sevenths, including the minor-major
BASIC_TEMPLATES = [(0, 4, 7), (0, 3, 7), (0, 3, 6), (0, 4, 8), (0, 4, 7, 10), (0, 3, 7, 10), (0, 3, 6, 10), (0, 3, 6, 9), (0, 4, 7, 11), (0, 3, 7, 11)]
# each chord on each of the twelve roots, as a set of pitch classes written in the bits of a number
CHORD_MASKS = [sum(1 << ((root + i) % 12) for i in template) for root in range(12) for template in BASIC_TEMPLATES]


def full_beats(p, bar):
    """The beats at which at least three voices sound: the cells with a position in the bar that is a multiple of 4."""
    n = min(len(bar), p.shape[1])
    return [t for t in np.flatnonzero(bar[:n] % 4 == 0) if (p[:, t] >= 0).sum() >= 3]


def outside_chords(p, a, bar):
    """The share of the full beats whose pitch classes fit no chord of BASIC_TEMPLATES on any root."""
    beats = full_beats(p, bar)
    fits = sum(any(pitch_classes(p, t) & ~chord_mask == 0 for chord_mask in CHORD_MASKS) for t in beats)
    return 1 - ratio(fits, len(beats))


def clashes(p, a, bar):
    """The share of the full beats at which two voices, one of them attacking, are a second or a seventh apart (compound ones too)."""
    beats = full_beats(p, bar)
    clash = 0
    for t in beats:
        sounding = [v for v in range(4) if p[v, t] >= 0]
        clash += any((a[u, t] or a[w, t]) and abs(int(p[u, t]) - int(p[w, t])) % 12 in (1, 2, 10, 11) for u, w in combinations(sounding, 2))
    return ratio(clash, len(beats))


def odd_leaps(p, a, bar):
    """The leaps of a tritone or of more than an octave between consecutive attacked notes of the alto and the tenor, per 100 moves."""
    n = min(len(bar), p.shape[1])
    p, a = p[:, :n].astype(int), a[:, :n].astype(bool)
    moves = odd = 0
    for v in (1, 2):
        on = np.flatnonzero(a[v] & (p[v] >= 0))
        d = np.abs(np.diff(p[v][on]))
        moves += len(d)
        odd += ((d > 12) | (d == 6)).sum()
    return 100 * ratio(odd, moves)
