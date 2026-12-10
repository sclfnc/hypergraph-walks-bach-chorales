"""The two halves of Figure 5 of the report (images/13_rules.pdf, notebook 13, cell 22) as TikZ, in the slides' font.

The marks come from the tests: data/interim/09_parts.csv (the ten rules removed from the walk, on the eight measures) and
data/interim/13_tests.csv (family K: the same removals on the parallels and the cadences; family A: each rule added to the counts
alone). A dot is drawn when the test is significant after Holm: green if the walk comes closer to Bach, red if farther; three sizes,
under 0.5, 0.5 to 2 and over 2 spreads of Bach (for the cadences 5 and 15 points). The report's figure also shows, by the shape of the
mark, whether the measure rises or falls; the slides leave it out. Writes figures/rules_removed.tex and figures/rules_added.tex."""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
parts = pd.read_csv(ROOT / "data" / "interim" / "09_parts.csv")
table = pd.read_csv(ROOT / "data" / "interim" / "13_tests.csv")
assert len(parts) == 112
apart = table[table["family"] == "K, parts on parallels and cadences"].set_index(["variant", "outcome"])
added = table[table["family"] == "A, rules added to the counts"].set_index(["variant", "outcome"])
removed = parts.assign(variant="without " + parts["part"]).set_index(["variant", "measure"])

# the rows of the figure, in its order, without the rule numbers: name, the part removed, the variant that adds it to the counts
RULES = [("Admission", "ADM", "add_ADM"), ("Admission, re-check after each group", "P2", None),
         ("Admission, level over any lowest note", "L2", None), ("Ban on parallels", "PAR", "add_ADMPAR"),
         ("Windows with the soprano at the beats", "A1", "add_A1"), ("Bar-position level of the beats", "Fb", "add_Fb"),
         ("Fermata level of the beats", "Fa", "add_Fa"), ("Register memory", "R2", "add_R2"), ("Lowest-entropy order", "Min", "add_Min"),
         ("Most probable value at the cadences", "M1", "add_M1")]
OUTCOMES = [("dissonance", "off-beat diss."), ("attacks per cell", "attacks"), ("range T", "tenor"), ("crossing", "crossing"),
            ("spacing", "spacing"), ("after step", "step"), ("after leap", "leap"), ("eighths share", "eighth notes"),
            ("parallels per 100 steps", "parallels"), ("cadence match", "cadences")]


def effect(frame, variant, outcome):
    """(colour, size) of a significant effect, or None."""
    if (variant, outcome) not in frame.index:
        return None
    r = frame.loc[(variant, outcome)]
    if not (r["farther"] or r["closer"]):
        return None
    small, big = (5, 15) if outcome == "cadence match" else (0.5, 2)
    size = 1 if abs(r["spreads"]) < small else 2 if abs(r["spreads"]) < big else 3
    return ("nord14" if r["closer"] else "nord11"), size


marks = {}
for i, (_, code, put) in enumerate(RULES):
    for j, (o, _) in enumerate(OUTCOMES):
        e = effect(removed if j < 8 else apart, "without " + code, o)
        if e:
            marks["removed", i, j] = e
        # the ban acts only with the admission: added to the counts, it is read on the parallels alone
        if put and not (code == "PAR" and o != "parallels per 100 steps"):
            e = effect(added, put, o)
            if e:
                marks["added", i, j] = e

# 9 pt labels, a row of 11.5 pt and a column of 17.5 pt (to fit a box, user 2026-12-10); the dots' diameters in pt
L, COL, SPL, R = 154.0, 17.5, 5.0, 11.5
DOT = {1: 4.0, 2: 6.5, 3: 9.5}
needed = set(parts.loc[parts["farther"], "part"])
for side in ("removed", "added"):
    out = [r"\begin{tikzpicture}[x=1pt,y=-1pt,lab/.style={anchor=east,font=\footnotesize,text=nord0,inner sep=0pt},"
           r"head/.style={anchor=south west,rotate=45,font=\footnotesize,text=nord3,inner sep=0pt}]"]
    xs = [L + 6 + COL * (j + 0.5) + (SPL if j >= 8 else 0) for j in range(len(OUTCOMES))]
    right = xs[-1] + COL / 2
    for i, (name, code, put) in enumerate(RULES):
        y = R * (i + 0.5)
        if i % 2 == 0:
            out.append(rf"\fill[nord4,fill opacity=0.5] (0,{y - R / 2:.2f}) rectangle ({right:.2f},{y + R / 2:.2f});")
        label = name + (r"$^\ddagger$" if code == "ADM" and side == "removed" else "")
        weight = r"\bfseries " if side == "removed" and code in needed else ""
        out.append(rf"\node[lab] at ({L:.2f},{y:.2f}) {{{weight}{label}}};")
    for j, (_, short) in enumerate(OUTCOMES):
        out.append(rf"\node[head] at ({xs[j] - 3:.2f},-2) {{{short}}};")
    for (s, i, j), (colour, size) in sorted(marks.items()):
        if s == side:
            out.append(rf"\fill[{colour}] ({xs[j]:.2f},{R * (i + 0.5):.2f}) circle ({DOT[size] / 2:.2f});")
    out.append(rf"\draw[nord3,line width=0.5pt] (0,{R * len(RULES):.2f}) -- ({right:.2f},{R * len(RULES):.2f});")
    out.append(r"\end{tikzpicture}")
    (HERE / f"rules_{side}.tex").write_text("% Written by rules.py from data/interim; do not edit.\n" + "\n".join(out) + "\n")
print(f"{sum(1 for k in marks if k[0] == 'removed')} marks removed, {sum(1 for k in marks if k[0] == 'added')} added")
