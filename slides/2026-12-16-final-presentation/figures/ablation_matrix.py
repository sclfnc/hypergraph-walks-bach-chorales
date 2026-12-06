"""The matrix of the slide Ablation: which rule moves which outcome, from data/interim/13_tests.csv (notebook 13).

Left panel: each rule put back on the counts alone (family A, against counts_only). Right panel: each rule removed from the full walk
(the 112 tests of notebook 09 on the eight measures, thirty seeds, from data/interim/09_parts.csv; family K of notebook 13 on the parallels and the cadences). A cell is a dot when the test is
significant after Holm (p < 0.05): green if the walk gets closer to Bach, red if farther; its size is the size of the effect (small,
medium, large: under 0.5, to 2, over 2 spreads of Bach; for the cadences, under 5, to 15, over 15 points of a hundred).
Writes figures/ablation_matrix.tex, the TikZ commands that the slide inputs."""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
t = pd.read_csv(HERE.parents[2] / "data" / "interim" / "13_tests.csv")

OUTCOMES = ["dissonance", "attacks per cell", "range T", "crossing", "spacing", "parallels per 100 steps", "cadence match"]
HEADS = ["off-beat dissonance", "attacks per cell", "tenor over a tenth", "voice crossing", "wide spacing", "parallels", "cadences"]
# the rule, its name on the slide, the part removed in the left panel's family A (variant) and in the right's (without ...)
RULES = [("Admission", "add_ADM", "without ADM"),
         ("Ban on parallels", "add_ADMPAR", "without PAR"),
         ("Most probable value at cadences", "add_M1", "without M1"),
         ("Fermata level of the beats", "add_Fa", "without Fa"),
         ("Bar-position level of the beats", "add_Fb", "without Fb"),
         ("Windows with the soprano", "add_A1", "without A1"),
         ("Lowest-entropy order", "add_Min", "without Min"),
         ("Register memory", "add_R2", "without R2")]


def cell(rows, variant, outcome, flip):
    """(direction, size) of a significant effect, or None. flip: the part is removed, so 'farther' is the loss."""
    r = rows[(rows["variant"] == variant) & (rows["outcome"] == outcome)]
    if r.empty:
        return None
    r = r.iloc[0]
    if not (r["farther"] or r["closer"]):
        return None
    size = abs(r["spreads"])
    small, large = (5, 15) if outcome == "cadence match" else (0.5, 2)
    return ("farther" if r["farther"] else "closer", 1 if size < small else 2 if size < large else 3, r["spreads"])


left = t[t["family"] == "A, rules added to the counts"]
# the right panel: the eight measures from the 112 tests of notebook 09 (thirty seeds), the parallels and the cadences from family K
parts = pd.read_csv(HERE.parents[2] / "data" / "interim" / "09_parts.csv")
assert len(parts) == 112
parts["variant"], parts["outcome"] = "without " + parts["part"], parts["measure"]
right = pd.concat([parts, t[t["family"] == "K, parts on parallels and cadences"]])

# the ban's own gain appears only with the admission, so its row of the left panel holds the parallels alone
cells = []
for i, (name, add, without) in enumerate(RULES):
    for j, outcome in enumerate(OUTCOMES):
        for panel, rows, variant, flip in (("left", left, add, False), ("right", right, without, True)):
            if name == "Ban on parallels" and panel == "left" and outcome != "parallels per 100 steps":
                continue
            c = cell(rows, variant, outcome, flip)
            if c:
                cells.append((panel, i, j, *c))

colour = {"closer": "nord14", "farther": "nord11"}
points = {1: 3.5, 2: 5.5, 3: 8.0}
lines = ["% written by figures/ablation_matrix.py from data/interim/13_tests.csv: do not edit"]
for panel, i, j, direction, size, value in cells:
    x = j + (0 if panel == "left" else 9)
    lines.append(f"\\node[circle,fill={colour[direction]},opacity=\\op{'L' if panel == 'left' else 'R'},inner sep=0pt,minimum size={points[size]}pt] at ({x},-{i}) {{}};   % {panel} {RULES[i][0]}, {OUTCOMES[j]}: {value:+.2f}")
# under each column, how many rules move it: the rules that bring it closer when put on the counts (left), the rules whose removal makes it
# farther (right); the numbers of the redundancy
counts = {}
for panel, direction in (("left", "closer"), ("right", "farther")):
    for j in range(len(OUTCOMES)):
        counts[panel, j] = sum(1 for p, i, jj, d, s, v in cells if p == panel and jj == j and d == direction)
        x = j + (0 if panel == "left" else 9)
        colour_n = "nord14" if panel == "left" else "nord11"
        lines.append(f"\\node[font=\\small\\bfseries,opacity=\\op{'L' if panel == 'left' else 'R'},text={colour_n if counts[panel, j] else 'nord4'}] at ({x},-8.3) {{{counts[panel, j]}}};   % {panel} {OUTCOMES[j]}: {counts[panel, j]} rules")
# the three outcomes that the slide leaves out move little for the rules that it shows: the largest significant effect among them
others = ["after step", "after leap", "eighths share"]
used = pd.concat([left, right])
shown = {r[1] for r in RULES} | {r[2] for r in RULES}
used = used[used["variant"].isin(shown) & used["outcome"].isin(others) & (used["farther"] | used["closer"])]
largest = used["spreads"].abs().max()
# the admission on the counts moves the direction after a step by 0.52 (ADM) and 0.53 (ADMPAR) spreads: the slide says about half a spread
assert largest < 0.55, largest
print(f"The three outcomes left out: {len(used)} significant effects, the largest {largest:.2f} spreads of Bach.")
(HERE / "ablation_matrix.tex").write_text("\n".join(lines) + "\n")

print("Rules that move each outcome (left closer, right farther):", [(counts['left', j], counts['right', j]) for j in range(len(OUTCOMES))])
print(f"Cells: {len(cells)} significant, left {sum(c[0] == 'left' for c in cells)}, right {sum(c[0] == 'right' for c in cells)}")
for panel in ("left", "right"):
    print(panel)
    for i, (name, *_ ) in enumerate(RULES):
        row = {j: (d, s, v) for p, ii, j, d, s, v in cells if p == panel and ii == i}
        print(f"- {name}: " + ", ".join(f"{HEADS[j]} {v:+.2f} ({d})" for j, (d, s, v) in sorted(row.items())) or "none")
