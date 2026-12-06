"""The harmoniser: alto, tenor and bass under a given soprano of a Bach chorale, on a grid of sixteenths. Counts only, no fitted parameter.

Pass 1 writes the lower voices' pitches at the beats, left to right; pass 2 writes the cells of each beat span. In both, the free lower voices are
decided by groups of one or two, the group of lowest H/H_max first, its value from Pearce's entropy-weighted geometric mean of the count-based
predictions of the windows that hold it whose other voices are already known (in pass 1 only those with the soprano). Every lookup leaves out the
chorale's fold, except SINGS (the pitches a voice sings) and T.univ (all patterns), which are counted over all folds: a declared leak.
The numbers in brackets in the comments are the items below. A beat is a cell with bar_cell % 4 == 0; beat j is joined to beat j + 1 if they lie
4 cells apart in one segment, and a window that would cross a gap does not vote. Voices: 0 soprano, 1 alto, 2 tenor, 3 bass. REST = -1, UNK = -2.

THE DATA (built upstream, notebooks 00-04)
  1 the grid: one cell per sixteenth, bar_cell 0-15, an attack flag per voice and cell      2 only chorales whole in 4/4
  3 every chorale transposed to C major or A minor                                          4 a node is (voice, pitch or rest): 131 nodes
THE COUNTS
  5 hyperedge: a window of 1-3 voices over a few cells (13 voice sets: every set of one to three voices but the soprano alone). The class of a
    voting window is the voice set, the pitch of the lowest sounding note of the window (octave kept; 12 if nothing sounds), the interval of every
    other sounding note from it (a rest and an unwritten note apart), the attacks (pass 2 only) and, in pass 2, the fermata flags; pass 1 keeps the
    flags as a separate level (6). The class of pass 1's admission (a pair over two beats) takes the lowest note of the first beat where a voice
    sounds as reference, and that of pass 2's admission (two cells) has the pitches, the attacks and the phase of the later cell (6), no flags.
    57 kinds of voting window: pass 1 reads the 6 sets with the soprano over one beat, beats j - 1 and j, or beats j and j + 1 with the lower voices
    unknown at j + 1 (18 kinds); pass 2 reads all 13 sets over the 5 cells of a span and the 3-cell windows at offsets 0 and 2 (39 kinds). Every
    table of classes has a twin without the octave (the reference taken mod 12), the back-off of 8, 13 and 14
  6 fermata flags: 0 none, 1 a fermata, 2 the cells of the chorale's last fermata. Pass 1 counts by the bar position of the beat (0, 4, 8 or 12) and
    keeps the flags as a separate deepest level; pass 2 has the flags in the class and no bar position, and its admission windows have the phase
    bar_cell % 4 of the later cell instead
  7 ten folds by tune group, a weight of 1 or 1/2 per chorale; a lookup returns the total minus the chorale's own fold
  8 probabilities by method C: with n_k the count of candidate k, N their sum and r the number with a count, p_k = (n_k + r/K) / (N + r) in pass 2
    and the nested escape of 14 in pass 1; a window that has no count for any candidate tries the class without the octave, then abstains; if every
    window abstains the choice is uniform with H/H_max = 1 (so the group is decided last)
  9 the windows are combined by the geometric mean weighted by 1/h, h = max(H(p) / log K, 1e-6), as in Pearce (2005), b = 1
THE WALK RULES
  10 the free lower voices are written in groups of one or two: every single voice and every pair is scored, and the group of rule 15 is written.
    A pass 1 candidate is a node of the voice (the rest included, no attack); a pass 2 candidate is a pattern of the span: three inner pitches, as
    semitone offsets from the left pitch (absolute after a rest, 99 for a rest), and four attacks, shown in the other folds with the same move
    between the beats and the same state of the voice at the left beat, for the three lower voices together, and that the voice can sing, with an
    attack only on a pitch and no attack only on a rest or the previous cell's pitch (failing that, every pattern of T.univ that the voice can
    sing; failing that, the left pitch held). The candidates of a pair are the product of its two voices' admitted candidates. Candidate order:
    pass 1 the voice's nodes in order (rest first, then ascending pitch), pass 2 the order in which the corpus scan first met the patterns
  11 two passes: the beats, then the cells of each span; one random stream per chorale and seed, shared by both passes
  12 in pass 1 only the windows that hold the soprano vote
  13 admission, in two stages: each voice alone, then a pair on its own windows over the product of the admitted values. A value is written only if
    its moves with the soprano and the voices already written occur in the other folds (pass 1 at any bar position, only where the beat follows
    another in its segment; pass 2 with the attacks and the phase): first on the exact class, then without the octave, then (pass 2) on any lowest
    note, then every value (single) or every product (pair); checked again after each group
  14 pass 1 context: method C nested over the fermata flags, the bar position, every position and the uniform choice
  15 the group of lowest H/H_max is decided first (ties to the first group: singles by voice, then pairs); its value is drawn, except in pass 1 at
    the arrival beat of each fermata (the last beat at or before its first cell) and the beat before it, where it is the most probable (the first of
    the largest in candidate order) and no number is drawn
  16 register memory in pass 1 (von Hippel and Huron 2000), added to the group's log distribution before the group is chosen, which is then
    renormalised and its H/H_max recomputed: the log ratio of the probability of the move given the voice's last move and the room it has left
    above and below to its probability given the voice alone, by method C over nested contexts. The last move is the last change of pitch between
    joined beats (8 classes, none yet = 9, never reset at a segment break), the room is the distance from the voice's highest and lowest pitch so
    far (6 classes),
    the move to a rest is a class of its own (10 outcomes). Only at beats joined to the previous one; not at the beats of 15, not for a voice that
    rested at the previous beat, not for a group with one candidate
  17 at a beat not joined to the next the lower voices hold the pitch without attacks; a segment's first beat is attacked where the voice sounds
  18 pass 2 refuses a candidate pattern that makes a parallel fifth or octave (both voices change pitch in the same direction, one attacks, the
    interval mod 12 stays 7 or 0) with the soprano, a voice written in the span or the other voice of a pair; a held or repeated note makes none; it
    outranks the levels of 13 (a level whose candidates all make one is left for the next, and after the last level any candidate that makes none
    is admitted), and if every candidate makes one, all stay
CONSTANTS: the floor of H/H_max is 1e-6, the floor of the memory's probabilities 1e-9, the escape weight of method C is r; ties between groups go
to the first group, ties between candidates to the first in the candidate order of 10; the random stream is default_rng([seed, row, 21]); the test
melodies use seeds 0-29, the development chorales 50-54.

Each part that the ablation turns off is a name in ABLATED, tested where the part acts; empty is the full model. Set it with the environment
variable HARMONISER_ABLATE (names separated by commas) before the import, because the count tables depend on it. What each name turns off:
  A1  the rule that only windows holding the soprano vote at the beats (12): with A1 the others vote too
  ADM the admission (13), and with it PAR, which acts inside it       L2  its level without the lowest note in pass 2 (13)
  P2  its check after each group (13): with P2 it is made once per step
  Fa  the flag level of pass 1's context (14): the flags then enter the class at every level      Fb  its bar-position level (14)
  Min the lowest-entropy order (15): with Min the group is drawn with probability proportional to 1 / (H/H_max)
  M1  the most probable value at the arrival beats of a fermata and the beat before (15)          R2  the register memory (16)
  PAR the rule against parallel fifths and octaves in pass 2 (18)
  OCT the octave in the class (5): with OCT the class holds the degree of the lowest note, so the back-off has nothing to fall back on
  BO  the back-off from the exact class to the class without the octave (5, 8, 13, 14): with BO a window with no count abstains, and the admission
      has no level without the octave
Two more names test the hypergraph and the scores: F1, no window of three voices, and F3, no scores, the value drawn uniformly among the admitted
(which also removes the memory R2 and the most probable value M1, since both act on the scores, and fixes the order of the groups, since every group
then has H/H_max = 1 and the first wins).
All-data regime (counts from every chorale, nothing left out): set FOLD to zeros, rebuild T = build_tables(FOLD), then add_melody(key, ...,
fold=1) for each melody, with a key not used by the corpus; every lookup then leaves out fold 1, which holds nothing.
Reads data/interim/02_corpus.csv and 04_hypergraph_bach.npz. Check: notebooks/05_harmonise.ipynb.
Needs numpy >= 2 (the fallback patterns are ordered by repr).
Implementation: every window of every kind is one row of bytes (key): the family (the level of counts and the variant of the class), the lowest note,
the interval and the attack of each of the 4 voices at each of 5 cells, the flags, a bar position; a cell a window does not hold is 0. The counts of
all the classes are one sorted table T.main (keys, counts by fold, totals), built from one row per beat and one per joined span by the same function
that builds the rows of a lookup (key). A round of a decision scores all its groups, windows and candidates together: one batch of rows, one search
for each level of counts, the entropy and the mean by group.
Three plain loops are compiled with numba (fill_rows, find, makes_parallel): they do integer work only, so every probability is still numpy's and
the runs equal the stored ones; the code is compiled at each start (no cache: the scripts import this file as `harmoniser` and the notebooks as `utils.harmoniser`, and numba's cache is keyed by one name).
"""
import os
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from types import SimpleNamespace

import numba
import numpy as np
import pandas as pd

# the fallback patterns are ordered by their repr, which numpy 2 changes (np.int64(3)); the stored runs were made with numpy 2
assert int(np.__version__.split(".")[0]) >= 2, np.__version__

ARMS = {"A1", "ADM", "L2", "P2", "Fa", "Fb", "Min", "M1", "R2", "PAR", "OCT", "BO", "F1", "F3"}
ABLATED = frozenset(x.strip() for x in os.environ.get("HARMONISER_ABLATE", "").split(",") if x.strip())
assert ABLATED <= ARMS, ABLATED - ARMS

INTERIM = Path(__file__).parent.parent.parent / "data" / "interim"
# a rest, a pitch not known yet in a window, an unwritten cell, the offset of intervals, a silent voice, no lowest note
REST, UNK, UNWRITTEN, OFFSET, SILENT, NO_LOWEST = -1, -2, -9, 64, 127, 12
UNKNOWN_BYTE = 126   # the interval byte of a note not known yet
VOICES, CELLS = 4, 5
# the row of a class (key): the family, the lowest note, the interval and the attack of each voice at each cell, the flags of the cells, a
# bar position
FAMILY, LOWEST = 0, 1
INTERVALS, ATTACKS = 2, 2 + VOICES * CELLS   # the first column of the 20 intervals, of the 20 attacks
FLAGS = ATTACKS + VOICES * CELLS
BAR = FLAGS + CELLS
ROW_WIDTH = BAR + 1
# the levels of counts, by kind of window: pass 1's voting windows by every bar position, by this one and with the flags [14]; pass 2's
# voting windows; the admission of pass 1 (a pair over two beats) and of pass 2 (two cells with their phase)
BEAT_ANY, BEAT_BAR, BEAT_FLAGS, SPAN_VOTE, ADMIT_BEATS, ADMIT_CELLS = range(6)
# the variants of a class: the exact one, without the octave (the back-off of the exact class), without the lowest note
VARIANTS = 3
EXACT, WITHOUT_OCTAVE, WITHOUT_LOWEST = range(VARIANTS)
FOLDS = 10
PAIRS = list(combinations(range(4), 2))
SETS = [(1,), (2,), (3,)] + PAIRS + list(combinations(range(4), 3))
# pass 1's voting windows: (beats back, beats ahead), a beat ahead only with the soprano in the set; pass 2's: (first cell, cells) from the left beat;
# NODES: a window votes only if it binds at most that many notes
BEAT_WINDOWS = ((0, 0), (0, 1), (1, 0))
SPAN_WINDOWS = ((0, 5), (0, 3), (2, 3))
NODES = 99

# the corpus: one grid per row of 02_corpus
corpus = pd.read_csv(INTERIM / "02_corpus.csv")
z = np.load(INTERIM / "04_hypergraph_bach.npz")
assert sum(k.startswith("grid_") and k.endswith("_pitch") for k in z.files) == len(corpus)
assert (z["files"] == corpus["file"].to_numpy().astype(str)).all()
GRID = {i: {k: z[f"grid_{i}_{k}"] for k in ("pitch", "attack", "bar_cell", "segment", "fermata")} for i in corpus.index}
FOLD, WEIGHT = corpus["fold"].to_numpy(), corpus["weight"].to_numpy()
assert set(FOLD) == set(range(FOLDS))
# what each voice sings, the rest included [4]
nodes = z["nodes"]
SINGS = {v: nodes[nodes[:, 0].astype(int) == v, 1].astype(int) for v in range(4)}
assert nodes[nodes[:, 1] >= 0, 1].min() > NO_LOWEST   # the lowest note is stored as its pitch: no pitch may equal the no-note value


def last_fermata(F):
    """The fermata flags with the cells of the chorale's last fermata set to 2 [6]."""
    F = np.asarray(F).astype(int).copy()
    d = np.diff(np.r_[0, (F > 0).astype(int), 0])
    s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    if len(s):
        F[s[-1]:e[-1]] = 2
    return F


FERM = {i: last_fermata(g["fermata"]).astype(np.uint8) for i, g in GRID.items()}


# ---------- the grid and the notes ----------

def spans(g):
    """The beats of a grid, and whether each is joined to the next by four cells of one segment [1]."""
    b, seg = g["bar_cell"], g["segment"]
    beats = np.flatnonzero(b % 4 == 0)
    return beats, (beats[1:] - beats[:-1] == 4) & (seg[beats[1:]] == seg[beats[:-1]])


def links(ok):
    # for each beat, whether it is joined to the one before and to the one after (from the joins to the next, `ok`)
    return np.c_[np.r_[False, ok], np.r_[ok, False]]


def bounds(n):
    # the first and the last + 1 position of each of the blocks of sizes n laid end to end
    return np.cumsum(n) - n, np.cumsum(n)


def move_class(d):
    # the class of a move of d semitones, -4 to 4: 0 held, then up to 2, 4, 6 semitones, more; signed by the direction
    m = 0 if d == 0 else 1 if abs(d) <= 2 else 2 if abs(d) <= 4 else 3 if abs(d) <= 6 else 4
    return m if d > 0 else -m


def y_of(x, b):
    # the move class from b to x, 0-8, or 9 to a rest
    return 9 if x == REST else move_class(x - b) + 4


def gap(x):
    # the class, 0-5, of a room x semitones wide above or below a voice's range so far
    return 0 if x <= 0 else 1 if x <= 2 else 2 if x <= 4 else 3 if x <= 7 else 4 if x <= 12 else 5


def rel(q, x):
    # the offset of pitch q from x, 99 if either is a rest
    return 99 if REST in (q, x) else q - x


def advance(mem, v, x, before, linked):
    # the register memory of voice v after a beat with pitch x, the previous beat's being `before`: last move class, lowest and highest pitch so far
    lo, hi, last = mem
    if linked and before != REST and x != REST and x != before:
        last[v] = move_class(x - before)
    if x != REST:
        lo[v] = x if lo[v] is None else min(lo[v], x)
        hi[v] = x if hi[v] is None else max(hi[v], x)


def left_state(p, a, b, s):
    # where the note at s began: 0 here, 1 before on a beat, 2 before off the beat, 3 a rest
    if p[s] == REST:
        return 3
    if a[s]:
        return 0
    t = s
    while t > 0 and not a[t] and p[t] == p[s]:
        t -= 1
    return 2 if b[t] % 4 else 1


def pattern(x, a):
    # a voice's span as a pattern: the three inner pitches from the left one, then the attacks of cells 1 to 4
    return tuple(rel(q, x[0] if x[0] != REST else 0) for q in x[1:4]) + tuple(int(q) for q in a[1:5])


# ---------- classes of windows [5] ----------

def windows(tag, V, adm=False):
    # the cells (the 5 slots) of the windows of the voice set V: pass 1 the beats j - 1, j, j + 1 in slots 0-2, pass 2 the cells of the span
    # from the left beat; adm: the two-cell windows of the admission
    if adm:
        return [range(0, 2)] if tag == "b1" else [range(o, o + 2) for o in range(4)]
    if tag == "p2":
        return [range(o, o + n) for o, n in SPAN_WINDOWS]
    return [range(1 - pb, 2 + fa) for pb, fa in BEAT_WINDOWS if (0 in V or "A1" in ABLATED) and (0 in V or not fa)]


def mask(V, w):
    # the cells (4 voices by 5 slots) that a window of the voices V over the slots w holds
    m = np.zeros((VOICES, CELLS), bool)
    m[list(V), w.start:w.stop] = True
    return m


def family(level, variant):
    # the first byte of a class: its level of counts and its variant
    return level * VARIANTS + variant


@numba.njit
def fill_rows(P, A, M, flags, bar, family, first, drop_octave, k):
    # the rows of key, one window at a time; the lowest sounding note of the window (of its first cell with a note if `first`) is the reference
    for r in range(len(P)):
        reference = 999
        for c in range(CELLS):
            lowest = 999
            for v in range(VOICES):
                if M[r, v, c] and 0 <= P[r, v, c] < lowest:
                    lowest = P[r, v, c]
            if (first and reference == 999) or (not first and lowest < reference):
                reference = lowest
        k[r, FAMILY] = family
        k[r, LOWEST] = NO_LOWEST if reference == 999 else reference % 12 if drop_octave else reference
        for c in range(CELLS):
            held = False
            for v in range(VOICES):
                i = v * CELLS + c
                held |= M[r, v, c]
                if not M[r, v, c]:
                    k[r, INTERVALS + i], k[r, ATTACKS + i] = 0, 0
                elif P[r, v, c] >= 0:
                    k[r, INTERVALS + i], k[r, ATTACKS + i] = P[r, v, c] - reference + OFFSET, A[r, v, c]
                else:
                    k[r, INTERVALS + i], k[r, ATTACKS + i] = UNKNOWN_BYTE if P[r, v, c] == UNK else SILENT, A[r, v, c]
            k[r, FLAGS + c] = flags[r, c] if held else 0
        k[r, BAR] = bar[r]


def key(P, A, M, level, flags=0, bar=0, first=False):
    """The class of each window, as a row of ROW_WIDTH bytes: the family of the level, the pitch of the lowest note (the octave kept; the
    lowest of the first beat that sounds if `first`), the interval of every note from it (a rest, an unknown note apart), the attacks, the
    fermata flags, a bar position. P, A: the pitches and attacks of the windows' voices over 5 cells (R, 4, 5); M: the cells that each
    window holds."""
    assert P.shape[1:] == M.shape[1:] == (VOICES, CELLS)   # the compiled loop does not check its indices
    k = np.empty((len(P), ROW_WIDTH), np.uint8)
    flags, bar = np.broadcast_to(flags, (len(P), CELLS)), np.broadcast_to(bar, (len(P),))
    fill_rows(P, A, M, flags, bar, family(level, EXACT), first, "OCT" in ABLATED, k)
    return k


def variant(k, v):
    # the classes k in their variant v: without the octave (the back-off of the exact class) or without the lowest note
    k = k.copy()
    k[:, FAMILY] += v
    if v == WITHOUT_OCTAVE:
        k[:, LOWEST] = np.where(k[:, LOWEST] == NO_LOWEST, NO_LOWEST, k[:, LOWEST] % 12)
    elif v == WITHOUT_LOWEST:
        k[:, LOWEST] = 0
    return k


def levels(tag, adm=False):
    # the levels of counts that a kind of window reads (Fa: the flags enter the first two levels of pass 1 and the third has nothing of its own)
    if adm:
        return (ADMIT_CELLS if tag == "p2" else ADMIT_BEATS,)
    if tag == "p2":
        return (SPAN_VOTE,)
    return (BEAT_ANY, BEAT_BAR) if "Fa" in ABLATED else (BEAT_ANY, BEAT_BAR, BEAT_FLAGS)


def class_key(level, P, A, M, flags, bar):
    # the class of each window at a level: bar is the bar position of BEAT_BAR, the phase of ADMIT_CELLS
    has_flags = level in (BEAT_FLAGS, SPAN_VOTE) or level < BEAT_FLAGS and "Fa" in ABLATED
    has_bar = level in (BEAT_BAR, ADMIT_CELLS)
    return key(P, A, M, level, flags if has_flags else 0, bar if has_bar else 0, first=level == ADMIT_BEATS)


def void(k):
    """One comparable value per row of a byte array (so that np.unique, np.searchsorted and == take the whole row)."""
    return np.ascontiguousarray(k).view(np.dtype((np.void, k.shape[1]))).ravel()


# ---------- the count tables, by fold [7] ----------

def count_table(fold, chunks):
    """The weight by fold of each distinct class. chunks: [(row or rows of the grids, byte keys as void)]. Returns the sorted keys, the counts
    (float32) by fold and their totals."""
    f = np.concatenate([np.broadcast_to(fold[i], len(k)) for i, k in chunks])
    w = np.concatenate([np.broadcast_to(WEIGHT[i], len(k)) for i, k in chunks])
    keys, inv = np.unique(np.concatenate([k for _, k in chunks]), return_inverse=True)
    C = np.bincount(inv.ravel() * FOLDS + f, w, len(keys) * FOLDS).reshape(-1, FOLDS).astype(np.float32)
    return keys, C, C.sum(1)


def build_tables(fold):
    """Everything counted from the 352 grids for one assignment of the folds; every lookup later leaves out the chorale's fold. T.main: one
    table of the classes of every window, by family (see `family`: the level of counts, and for each the class without the octave, and at
    ADMIT_CELLS also without the lowest note)."""
    T = SimpleNamespace(win={}, cache={})
    # T.ratio: the register memory [16]; T.patterns: the patterns of a span by its move and left state (pass 2's candidates [10])
    T.ratio = defaultdict(lambda: np.zeros((FOLDS, 10)))
    T.patterns = defaultdict(lambda: defaultdict(lambda: np.zeros(FOLDS)))
    # and the rows of windows: one per beat (pass 1: the pitches at beats j - 1, j, j + 1 in slots 0-2, the lower voices at j + 1 unknown
    # [5]) and one per joined span (pass 2: its 5 cells)
    r1, r2 = [], []
    for i, g in GRID.items():
        f, w = fold[i], WEIGHT[i]
        P, A, b = g["pitch"].astype(int), g["attack"].astype(int), g["bar_cell"].astype(int)
        beats, ok = spans(g)
        c = beats[np.clip(np.arange(len(beats))[:, None] + [-1, 0, 1], 0, len(beats) - 1)]
        p1 = np.pad(P[:, c].transpose(1, 0, 2), ((0, 0), (0, 0), (0, 2)))
        p1[:, 1:, 2] = UNK
        r1.append((p1, np.zeros_like(p1), np.pad(FERM[i][c], ((0, 0), (0, 2))), b[beats], links(ok), np.full(len(beats), i)))
        c = beats[:-1][ok][:, None] + np.arange(CELLS)
        r2.append((P[:, c].transpose(1, 0, 2), A[:, c].transpose(1, 0, 2), FERM[i][c], b[c], np.ones((len(c), 2), bool), np.full(len(c), i)))
        for v in (1, 2, 3):
            mem = [None] * 4, [None] * 4, [9] * 4
            for j in range(len(beats)):
                x, before, linked = P[v, beats[j]], (P[v, beats[j - 1]] if j else REST), j and ok[j - 1]
                if linked and before != REST:
                    lo, hi, last = mem
                    for k in (("R", v, last[v], gap(hi[v] - before), gap(before - lo[v])), ("R0", v, last[v]), ("R1", v)):
                        T.ratio[k][f, y_of(x, before)] += w
                advance(mem, v, x, before, linked)
        for s, o in zip(beats[:-1], ok):
            if o:
                for v in (1, 2, 3):
                    move = rel(int(P[v, s + 4]), int(P[v, s]))
                    T.patterns[move, left_state(P[v], A[v], b, s)][pattern(P[v, s:s + 5], A[v, s:s + 5])][f] += w
    # every pattern of the corpus: pass 2's second candidate list
    T.univ = sorted({q for d in T.patterns.values() for q in d}, key=repr)
    rows = {tag: [np.concatenate(x) for x in zip(*r)] for tag, r in (("b1", r1), ("p2", r2))}
    # the classes of every window of every voice set, counted by family
    parts = defaultdict(list)
    for V in SETS:
        for tag in ("b1", "p2"):
            P, A, F, B, L, I = rows[tag]
            for adm in (False, True) if len(V) == 2 else (False,):
                for w in windows(tag, V, adm):
                    s = L[:, w.start:w.stop - 1].all(1)
                    M = np.broadcast_to(mask(V, w), (s.sum(), VOICES, CELLS))
                    for level in levels(tag, adm):
                        k = class_key(level, P[s], A[s], M, F[s], B[s] if tag == "b1" else B[s][:, w.stop - 1] % 4)
                        for v in (EXACT, WITHOUT_OCTAVE, WITHOUT_LOWEST) if level == ADMIT_CELLS else (EXACT, WITHOUT_OCTAVE):
                            parts[family(level, v)].append(count_table(fold, [(I[s], void(variant(k, v)))]))
    # T.main: the families one after the other, each sorted (the first byte tells them apart)
    main = []
    for fam in sorted(parts):
        keys, C, tot = (np.concatenate(x) for x in zip(*parts.pop(fam)))
        o = np.argsort(keys)
        main.append((keys[o], C[o], tot[o]))
    T.main = tuple(np.concatenate(x) for x in zip(*main))

    return T


T = build_tables(FOLD)


# ---------- counts to probabilities [8, 9, 14, 16] ----------

@numba.njit
def find(keys, q):
    # the row of the sorted table of rows `keys` that equals each row of q, -1 if there is none: a binary search, byte by byte
    row = np.full(len(q), -1)
    for r in range(len(q)):
        low, high = 0, len(keys)
        while low < high:
            mid = (low + high) // 2
            side = 0
            for b in range(keys.shape[1]):
                if keys[mid, b] != q[r, b]:
                    side = -1 if keys[mid, b] < q[r, b] else 1
                    break
            if side == 0:
                row[r] = mid
                break
            elif side < 0:
                low = mid + 1
            else:
                high = mid
    return row


def lookup(table, q, f):
    # the count of each class q (void) in the other folds: the total of the class in the sorted table minus the chorale's own fold, 0 if absent
    keys, C, tot = table
    assert keys.dtype.itemsize == q.dtype.itemsize   # the rows have one width
    i = find(keys.view(np.uint8).reshape(len(keys), -1), q.view(np.uint8).reshape(len(q), -1))
    return np.where(i >= 0, tot[i] - C[i, f], 0)


def probs(tag, cnt, Ke):
    """The probability of each candidate from the counts (levels by candidates, the candidates of the windows end to end; Ke: the candidates
    of each window). Pass 2: with n_k the count of candidate k, N their sum, r the number with a count and K their number, (n_k + r / K) /
    (N + r). Pass 1, method C nested: from the uniform, every position, this bar position (Fb removes it), the flags (Fa removes them) [8,
    14]."""
    st, Kr = bounds(Ke)[0], np.repeat(Ke, Ke)
    seg = lambda x: np.repeat(np.add.reduceat(x.astype(float), st), Ke)
    if tag == "p2":
        r = seg(cnt[0] > 0)
        return (cnt[0] + r / Kr) / (seg(cnt[0]) + r)
    p = 1 / Kr
    for n in [c for level, c in enumerate(cnt) if not (level == BEAT_BAR and "Fb" in ABLATED)]:
        t, ty = seg(n), seg(n > 0)
        p = np.where(t > 0, (n + ty * p) / np.maximum(t + ty, 1e-300), p)
    return p


def pearce(ps, ws, K):
    # the vote: Pearce's geometric mean of the windows' predictions ps (as logs), weight 1 / (H / H_max); returns it and its H / H_max,
    # uniform if no window voted
    if not len(ps):
        return np.full(K, 1 / K), 1.0
    w = np.array(ws)
    lp = (w[:, None] * np.array(ps)).sum(0) / w.sum()
    lp -= lp.max()
    lp -= np.log(np.exp(lp).sum())
    pr = np.exp(lp)
    return pr, max(-(pr * lp).sum() / np.log(K), 1e-6)


def chain(keys, f):
    # method C over nested contexts of the line's moves: from the uniform, each context (the shallowest first) interpolated with the one before
    if (keys, f) not in T.cache:
        p = np.full(10, .1)
        for k in reversed(keys):
            if k in T.ratio:
                n = T.ratio[k].sum(0) - T.ratio[k][f]
                tot, ty = n.sum(), (n > 0).sum()
                if tot > 0:
                    p = (n + ty * p) / (tot + ty)
        T.cache[keys, f] = p
    return T.cache[keys, f]


def memory(v, last, up, down, f):
    # the register memory [16]: log ratios over the move classes y: p(y | v, last) / p(y | v), then p(y | v, last, up, down) / p(y | v,
    # last); b cancels algebraically, and the sum is kept in this form so that the floating-point results equal the stored runs
    a = chain((("R1", v),), f)
    b = chain((("R0", v, last), ("R1", v)), f)
    c = chain((("R", v, last, up, down), ("R0", v, last), ("R1", v)), f)
    return np.log(np.maximum(b, 1e-9)) - np.log(np.maximum(a, 1e-9)) + np.log(np.maximum(c, 1e-9)) - np.log(np.maximum(b, 1e-9))


# ---------- candidates [10] ----------

def span_patterns(pitch, attack, bar, v, l, f):
    """Voice v's candidates over the span from beat l: the patterns seen in the other folds with the voice's move between the beats and its left
    state; if none is consistent, the patterns of the whole corpus; if none, the left pitch held. Consistent: pitches the voice sings, an attack only
    on a pitch, no attack only on a rest or on the previous cell's pitch. Returns (K, 2, 4): the cells and the attacks of each candidate."""
    x0, r = int(pitch[v, l]), int(pitch[v, l + 4])
    sung = set(SINGS[v].tolist())
    in_other_folds = T.patterns.get((rel(r, x0), left_state(pitch[v], attack[v], bar, l)), {})
    for src in ([q for q, c in in_other_folds.items() if c.sum() - c[f] > 0], T.univ):
        cells, atts = [], []
        for q in src:
            xs = [REST if o == 99 else o + (x0 if x0 != REST else 0) for o in q[:3]] + [r]
            at = list(q[3:7])
            prev = [x0] + xs[:3]
            if all(x in sung for x in xs[:3]) and all((x != REST) if c else (x == REST or x == pv) for x, c, pv in zip(xs, at, prev)):
                cells.append(xs); atts.append(at)
        if cells:
            return np.stack([cells, atts], 1)
    xs = [x0] * 3 + [r]
    prev = [x0] + xs[:3]
    return np.array([[xs, [int(x != REST and x != pv) for x, pv in zip(xs, prev)]]])


def product(X, Y):
    # the candidates of a pair: every pair of candidates of its two voices, the first voice's slowest: (K0 * K1, 2, 2, C)
    ia, ib = np.divmod(np.arange(len(X) * len(Y)), len(Y))
    return np.concatenate([X[ia], Y[ib]], 1)


def trivial(K):
    # a group with one candidate, or no scores (F3)
    if K == 1:
        return np.ones(1), 1e-6
    if "F3" in ABLATED:
        return np.full(K, 1 / K), 1.0


def voting_sets(G, known):
    # the hyperedges of the votes: the voice sets of the windows that hold group G, G with up to two known voices (F1: no three voices)
    others = [u for u in known if u not in G]
    for m in range(0, 3 - len(G) + 1):
        for extra in combinations(others, m):
            V = tuple(sorted(G + extra))
            if not ("F1" in ABLATED and len(V) == 3):
                yield V


@lru_cache(None)
def experts(tag, groups, known, link, adm):
    # the windows of the votes of each group (adm: of its admission: a voice's with each known voice, a pair's own), in the order of the
    # mean: the group of each, and the cells it holds (E, 4, 5)
    ex = []
    for g, G in enumerate(groups):
        for V in ([tuple(sorted((u, G[0]))) for u in known] if len(G) == 1 else [G]) if adm else voting_sets(G, known):
            for w in windows(tag, V, adm):
                if adm or len(V) * len(w) <= NODES and (tag == "p2" or all(link[w.start:w.stop - 1])):
                    ex.append((g, mask(V, w)))
    return np.array([g for g, _ in ex], int), np.array([m for _, m in ex], bool).reshape(-1, VOICES, CELLS)


@numba.njit
def makes_parallel(x, ax, y, ay, bad):
    # bad[r] is set if candidate r of the voice x makes a parallel with the voice y in one of the four passages between its cells
    for r in range(len(x)):
        for t in range(CELLS - 1):
            if min(x[r, t], x[r, t + 1], y[r, t], y[r, t + 1]) < 0 or not (ax[r, t] > 0 or ay[r, t] > 0):
                continue
            dx, dy = x[r, t + 1] - x[r, t], y[r, t + 1] - y[r, t]
            before, after = abs(x[r, t] - y[r, t]) % 12, abs(x[r, t + 1] - y[r, t + 1]) % 12
            if dx != 0 and (dx > 0) == (dy > 0) and dy != 0 and before == after and (after == 0 or after == 7):
                bad[r] = True


class Walk:
    """The harmonisation of one chorale: the cells written so far, and the two passes over them."""

    def __init__(self, i, seed):
        g = GRID[i]
        self.F, self.f, self.bar = FERM[i], int(FOLD[i]), g["bar_cell"].astype(int)
        self.n = len(g["segment"])
        self.pitch = np.full((4, self.n), UNWRITTEN, int)
        self.attack = np.zeros((4, self.n), np.int8)
        self.pitch[0], self.attack[0] = g["pitch"][0].astype(int), g["attack"][0]
        # 21 is a constant of the stream, kept so that the runs equal the stored ones
        self.rng = np.random.default_rng([seed, i, 21])
        self.beats, ok = spans(g)
        self.link = links(ok)
        assert self.beats[0] == 0   # the grid starts on a beat
        # the arrival beat of each fermata (the last beat at or before its first cell) and the beat before it
        first_cells = np.flatnonzero(np.diff(np.r_[0, (g["fermata"].astype(int) > 0).astype(int)]) == 1)
        arrivals = {int(np.flatnonzero(self.beats <= e).max()) for e in first_cells}
        self.argmax_beats = arrivals | {j - 1 for j in arrivals if j > 0}
        # R2: each lower voice's lowest and highest pitch so far, and its last move class
        self.mem = None if {"R2", "F3"} & ABLATED else ([None] * 4, [None] * 4, [9] * 4)

    def batch(self, tag, j, Gs, Xs, adm, known):
        """The rows of a batch: every candidate of each group once for each of its windows (see experts). Returns the pitches and attacks of
        the 5 slots, the cells the window holds (R, 4, 5), the fermata flags of the slots, the windows of each group and the candidates of
        each group. The slots: the walk's own cells with the candidate's from slot 1; in pass 1 the beats j - 1, j, j + 1, the lower voices
        unknown at j + 1."""
        if tag == "p2":
            s = slice(self.beats[j], self.beats[j] + 5)
            P, A, F = self.pitch[:, s], self.attack[:, s], self.F[s]
        else:
            c = self.beats[np.clip(j + np.arange(-1, 2), 0, len(self.beats) - 1)]
            P, A, F = np.zeros((VOICES, CELLS), int), np.zeros((VOICES, CELLS), int), np.zeros(CELLS, int)
            P[:, :3], F[:3] = self.pitch[:, c], self.F[c]
            P[1:, 2] = UNK
        e_g, M = experts(tag, tuple(Gs), tuple(known), tuple(self.link[j]) if tag == "b1" else (), adm)
        K, ne = np.array([len(X) for X in Xs]), np.bincount(e_g, minlength=len(Gs))
        PA = np.zeros((2, K.sum(), VOICES, CELLS), int)
        PA[0], PA[1] = P, A
        f0 = bounds(K)[0]
        for G, X, f in zip(Gs, Xs, f0):
            for gi, v in enumerate(G):
                PA[:, f:f + len(X), v, 1:1 + X.shape[3]] = X[:, gi].transpose(1, 0, 2)
        Ke = K[e_g]
        rows = np.arange(Ke.sum()) - np.repeat(bounds(Ke)[0] - f0[e_g], Ke)
        return PA[0][rows], PA[1][rows], np.repeat(M, Ke, 0), F, ne, K

    # ----- the admission [13] -----

    def seen(self, kind, tag, j, Gs, Xs, known):
        """For each group, whether all the two-cell windows of each candidate are in the other folds' counts of the class `kind` (EXACT,
        WITHOUT_OCTAVE or WITHOUT_LOWEST): a voice's windows with each known voice, a pair's own. Pass 1: the move between beats j - 1 and
        j; pass 2: the four moves of the span from beat j, with their phase. A list of (K,) arrays."""
        P, A, M, _, ne, K = self.batch(tag, j, Gs, Xs, True, known)
        phase = self.bar[self.beats[j] + 1 + M.any(1).argmax(1)] % 4 if tag == "p2" else 0
        k = variant(class_key(levels(tag, True)[0], P, A, M, 0, phase), kind)
        c = lookup(T.main, void(k), self.f)
        r0, r1 = bounds(ne * K)
        return [(c[r0[q]:r1[q]].reshape(ne[q], K[q]) > 0).all(0) for q in range(len(Gs))]

    def parallels(self, j, G, cp, ca, known):
        """Pass 2, the rule against parallel fifths and octaves [18]: for each candidate of group G over the span from beat j, whether any
        of its four cell passages makes a parallel with a voice of `known` (the soprano and the lower voices written in this span) or, for a
        pair, between its two voices. A parallel is the measure of the evaluation: both voices change pitch in the same direction in the
        passage, one of them attacks, and the interval is the same before and after, a fifth, an octave or a unison, modulo 12. A pitch held
        or repeated is not a parallel."""
        a, K = self.beats[j], len(cp)
        X = [(np.concatenate([np.full((K, 1), self.pitch[v, a]), cp[:, gi]], 1), ca[:, gi]) for gi, v in enumerate(G)]
        Y = [(np.broadcast_to(self.pitch[u, a:a + 5], (K, 5)), np.broadcast_to(self.attack[u, a + 1:a + 5], (K, 4))) for u in known]
        bad = np.zeros(K, bool)
        for (x, ax), (y, ay) in [(x, y) for x in X for y in Y] + ([(X[0], X[1])] if len(G) == 2 else []):
            makes_parallel(x, ax, y, ay, bad)
        return bad

    def admit(self, tag, j, Gs, Xs, known):
        """The admission [13]: the candidates all of whose windows are seen with the voices known; failing that, those seen without the
        octave; failing that, in pass 2, those seen on any lowest note (L2); failing that, all. In pass 2 the rule against parallels [18]
        outranks these levels: a level is left for the next one if every candidate it admits makes a parallel; after the last level, the
        candidates that no level admits are tried; if all of them make one, every candidate stays."""
        ok = [np.ones(len(X), bool) if tag == "b1" or "PAR" in ABLATED else ~self.parallels(j, G, X[:, :, 0], X[:, :, 1], known)
              for G, X in zip(Gs, Xs)]
        out = [None] * len(Gs)
        skipped = ({WITHOUT_OCTAVE} if "BO" in ABLATED else set()) | ({WITHOUT_LOWEST} if tag == "b1" or "L2" in ABLATED else set())
        for kind in [k for k in (EXACT, WITHOUT_OCTAVE, WITHOUT_LOWEST) if k not in skipped]:
            todo = [q for q in range(len(Gs)) if out[q] is None]
            for q, m in zip(todo, self.seen(kind, tag, j, [Gs[q] for q in todo], [Xs[q] for q in todo], known) if todo else []):
                if (m & ok[q]).any():
                    out[q] = Xs[q][m & ok[q]]
        return [r if r is not None else X[o] if o.any() else X for r, X, o in zip(out, Xs, ok)]

    # ----- the scores [5, 8, 9, 12] -----

    def scores(self, tag, j, groups, cands, known):
        """The vote [8, 9, 12]: Pearce's mean over every window that holds each group, and its H / H_max, for all the groups of a round at
        once: the rows are the candidates of each window of each group, one search for each level; the entropy and the mean are by group.
        With the register memory in pass 1 [16]."""
        out = [trivial(len(cands[G])) for G in groups]
        live = [k for k, r in enumerate(out) if r is None]
        if not live:
            return out
        Gs = [groups[k] for k in live]
        P, A, M, Fl, ne, K = self.batch(tag, j, Gs, [cands[G] for G in Gs], False, known)
        Ke = np.repeat(K, ne)
        st, (r0, r1), (e0, e1) = bounds(Ke)[0], bounds(ne * K), bounds(ne)
        ks = [class_key(level, P, A, M, Fl, self.bar[self.beats[j]]) for level in levels(tag)]
        cnt = lookup(T.main, void(np.concatenate(ks)), self.f).reshape(len(ks), -1)
        # a window with no count at any candidate: the class without the octave; then it abstains
        lost = np.add.reduceat(cnt[0], st) == 0
        if "BO" not in ABLATED and lost.any():
            r = np.repeat(lost, Ke)
            cnt[:, r] = lookup(T.main, void(np.concatenate([variant(k[r], WITHOUT_OCTAVE) for k in ks])), self.f).reshape(len(ks), -1)
        lost = np.add.reduceat(cnt[0], st) == 0
        cnt[:, np.repeat(lost, Ke)] = 1
        p = probs(tag, cnt, Ke)
        lp = np.log(p)
        for q, k in enumerate(live):
            sl, E = slice(r0[q], r1[q]), ne[q]
            h = np.maximum(-(p * lp)[sl].reshape(E, K[q]).sum(1) / np.log(K[q]), 1e-6)
            v = ~lost[e0[q]:e1[q]]
            out[k] = pearce(lp[sl].reshape(E, K[q])[v], 1 / h[v], K[q])
            # the register memory [16], not at the cadence beats
            if tag == "b1" and self.mem is not None and self.link[j, 0] and j not in self.argmax_beats:
                out[k] = self.with_memory(j, Gs[q], cands[Gs[q]][:, :, 0], *out[k])
        return out

    def with_memory(self, j, G, cp, pr, hn):
        # the log ratio of the memory (last move class, room above and below) over the move class to each candidate, added to the log of the
        # distribution
        lo, hi, last = self.mem
        lp, added = np.log(pr), False
        for gi, v in enumerate(G):
            b = int(self.pitch[v, self.beats[j - 1]])
            if b != REST:
                lp = lp + memory(v, last[v], gap(hi[v] - b), gap(b - lo[v]), self.f)[[y_of(c, b) for c in cp[:, gi, 0]]]
                added = True
        if not added:
            return pr, hn
        lp -= lp.max()
        lp -= np.log(np.exp(lp).sum())
        pr = np.exp(lp)
        return pr, max(-(pr * lp).sum() / np.log(len(pr)), 1e-6)

    # ----- the walk [10, 11, 15, 17] -----

    def decide(self, tag, j, per):
        """The free lower voices of beat j (pass 1, "b1") or of the span from it (pass 2, "p2"), by groups of one or two, until the three
        are written. A candidate is (K, 2, C): its pitches and its attacks."""
        a = self.beats[j]
        admit = "ADM" not in ABLATED and (tag == "p2" or self.link[j, 0])
        known, free, cands = [0], [1, 2, 3], {}
        while free:
            groups = [(v,) for v in free] + list(combinations(free, 2))
            # P2: the admission is made once, at the first round, and kept; the voices first, then the pairs of the voices admitted
            if "P2" not in ABLATED or not cands:
                for Gs in filter(None, ([G for G in groups if len(G) == 1], [G for G in groups if len(G) == 2])):
                    Xs = [per[G[0]][:, None] if len(G) == 1 else product(cands[G[:1]], cands[G[1:]]) for G in Gs]
                    cands.update(zip(Gs, self.admit(tag, j, Gs, Xs, known) if admit else Xs))
            res = self.scores(tag, j, groups, cands, known)
            if "Min" in ABLATED:
                wg = np.array([1 / r[1] for r in res])
                q = self.rng.choice(len(res), p=wg / wg.sum())
            else:
                q = int(np.argmin([r[1] for r in res]))
            G, pr = groups[q], res[q][0]
            # M1: the argmax at each fermata's arrival beat and the beat before it
            argmax = tag == "b1" and j in self.argmax_beats and not {"M1", "F3"} & ABLATED
            x = int(np.argmax(pr)) if argmax else self.rng.choice(len(pr), p=pr)
            for gi, v in enumerate(G):
                if tag == "b1":
                    self.pitch[v, a] = cands[G][x, gi, 0, 0]
                else:
                    self.pitch[v, a + 1:a + 4] = cands[G][x, gi, 0, :3]
                    self.attack[v, a + 1:a + 5] = cands[G][x, gi, 1]
            known += list(G)
            free = [v for v in free if v not in G]

    def run(self):
        """Pass 1 over the beats, then pass 2 over the spans. Returns pitch (4, n), attack (4, n)."""
        beat_values = {v: np.stack([SINGS[v][:, None], np.zeros((len(SINGS[v]), 1), int)], 1) for v in (1, 2, 3)}
        for j in range(len(self.beats)):
            self.decide("b1", j, beat_values)
            for v in (1, 2, 3) if self.mem is not None else ():
                advance(self.mem, v, int(self.pitch[v, self.beats[j]]), int(self.pitch[v, self.beats[j - 1]]) if j else REST, self.link[j, 0])
        for j, l in enumerate(self.beats):
            if not self.link[j, 0]:
                self.attack[1:, l] = self.pitch[1:, l] != REST   # a segment's first beat is attacked
            if self.link[j, 1]:
                self.decide("p2", j, {v: span_patterns(self.pitch, self.attack, self.bar, v, l, self.f) for v in (1, 2, 3)})
            else:
                # an unjoined beat: the lower voices hold its pitch, without attacks, to the next beat or the end [17]
                self.pitch[1:, l + 1:self.beats[j + 1] if j + 1 < len(self.beats) else self.n] = self.pitch[1:, l][:, None]
        return self.pitch, self.attack.astype(bool)


def generate(i, seed):
    return Walk(i, seed).run()


def job(a):
    seed, i = a
    return a, generate(i, seed)


def checks(i, pitch, attack):
    """The soprano is kept, every lower cell is set, and the attacks are consistent: (True, True, 0)."""
    g = GRID[i]
    seg = g["segment"]
    ok_s = np.array_equal(pitch[0], g["pitch"][0].astype(int)) and np.array_equal(attack[0], g["attack"][0].astype(bool))
    ok_set = (pitch[1:] != UNWRITTEN).all() and np.isin(pitch[1:], [REST] + list(range(128))).all()
    same = np.r_[False, seg[1:] == seg[:-1]]
    bad = 0
    for v in (1, 2, 3):
        prev = np.r_[-99, pitch[v, :-1]]
        hold = ~attack[v] & (pitch[v] != REST)
        bad += (hold & ((prev != pitch[v]) | ~same)).sum()   # a hold keeps the previous pitch, in one segment
        bad += (attack[v] & (pitch[v] == REST)).sum()        # no attack on a rest
    return ok_s, ok_set, int(bad)


def add_melody(key, soprano, attack, bar, segment, fermata, fold):
    """Put a melody under a new key of GRID: the soprano, its bar positions, segments and fermatas, and the fold that is left out of its counts."""
    global FOLD
    assert key not in GRID, key
    n = len(soprano)
    pitch = np.full((4, n), REST, int); pitch[0] = soprano
    att = np.zeros((4, n), bool); att[0] = attack
    GRID[key] = {"pitch": pitch, "attack": att, "bar_cell": np.asarray(bar), "segment": np.asarray(segment), "fermata": np.asarray(fermata)}
    if key >= len(FOLD):
        FOLD = np.r_[FOLD, np.zeros(key + 1 - len(FOLD), FOLD.dtype)]
    elif not FOLD.flags.writeable:
        FOLD = FOLD.copy()
    FOLD[key] = fold
    FERM[key] = last_fermata(fermata).astype(np.uint8)
