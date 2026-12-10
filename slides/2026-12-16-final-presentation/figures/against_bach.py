"""Figure 3 of the report (images/09_against_bach.pdf, notebook 09, cell 19) as TikZ, in the slides' font.

From data/interim/09_equivalence.csv: for each system and measure, the mean difference from Bach in his spreads and its 90% bootstrap
interval. As in the report: the margin of the equivalence test, one spread, as a band; half of it as dashed lines; one row per
measure, the four systems as a dot on its interval, the walk on top and thicker. The legend gives, per system, the measures
equivalent within one spread and within half of it (user 2026-12-10); narrower than the report's, to fit a box beside the text.
Writes figures/against_bach.tex."""
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
e = pd.read_csv(HERE.parents[2] / "data" / "interim" / "09_equivalence.csv").set_index(["system", "measure"])

MEASURES = [("dissonance", "Off-beat dissonance"), ("attacks per cell", "Attacks per cell"), ("after step", "Direction after a step"),
            ("after leap", "Direction after a leap"), ("range T", "Tenor over a tenth"), ("crossing", "Voice crossing"),
            ("spacing", "Wide spacing"), ("eighths share", "Eighth notes")]
# system in the data, name, colour (those of the report), line width, dot diameter
SYSTEMS = [("walk held out", "Walk", "nord10", 1.5, 4.5), ("HMM", "Hidden Markov model", "nord7", 0.8, 3.4),
           ("DeepBach", "DeepBach", "nord15", 0.8, 3.4), ("pairwise projection", "Pairwise projection", "nord12", 0.8, 3.4)]

# in pt: the right edge of the labels, the axis from -3.25 to 2.4 spreads, a row, the legend above the rows
LABEL, LEFT, WIDTH, ROW, LEGEND = 88.0, 94.0, 127.0, 13.0, 26.0
X0, X1 = -3.25, 2.4


def x(v):
    return LEFT + (v - X0) / (X1 - X0) * WIDTH


bottom = LEGEND + ROW * len(MEASURES)
out = [r"\begin{tikzpicture}[x=1pt,y=-1pt,lab/.style={anchor=east,font=\scriptsize,text=nord0,inner sep=0pt},"
       r"tick/.style={anchor=north,font=\scriptsize,text=nord3,inner sep=0pt}]"]
for i in range(0, len(MEASURES), 2):   # shaded rows, the first at the top
    out.append(rf"\fill[nord4,fill opacity=0.5] (0,{LEGEND + ROW * i:.2f}) rectangle ({LEFT + WIDTH:.2f},{LEGEND + ROW * (i + 1):.2f});")
out.append(rf"\fill[nord4,fill opacity=0.6] ({x(-1):.2f},{LEGEND:.2f}) rectangle ({x(1):.2f},{bottom:.2f});")
for v in (-0.5, 0.5):
    out.append(rf"\draw[nord3,line width=0.6pt,dash pattern=on 2.4pt off 1.8pt] ({x(v):.2f},{LEGEND:.2f}) -- ({x(v):.2f},{bottom:.2f});")
out.append(rf"\draw[nord3,line width=0.6pt] ({x(0):.2f},{LEGEND:.2f}) -- ({x(0):.2f},{bottom:.2f});")
for i, (m, name) in enumerate(MEASURES):
    y = LEGEND + ROW * (i + 0.5)
    out.append(rf"\node[lab] at ({LABEL:.2f},{y:.2f}) {{{name}}};")
    for k, (s, _, colour, lw, dot) in reversed(list(enumerate(SYSTEMS))):   # the walk drawn last, on top
        r = e.loc[(s, m)]
        yy = y + ROW * (-0.3 + 0.2 * k)
        out.append(rf"\draw[{colour},line width={lw}pt] ({x(r['low']):.2f},{yy:.2f}) -- ({x(r['high']):.2f},{yy:.2f});")
        out.append(rf"\filldraw[{colour},draw=white,line width=0.4pt] ({x(r['difference']):.2f},{yy:.2f}) circle ({dot / 2:.2f});")
out.append(rf"\draw[nord3,line width=0.6pt] ({x(X0):.2f},{bottom:.2f}) -- ({x(X1):.2f},{bottom:.2f});")
for v in range(-3, 3):
    out.append(rf"\node[tick] at ({x(v):.2f},{bottom + 3:.2f}) {{{'$-$' if v < 0 else ''}{abs(v)}}};")
# the legend, two columns over the figure, the second ending at its right edge
for k, (_, name, colour, lw, dot) in enumerate(SYSTEMS):
    cx, cy = 2.0 if k % 2 == 0 else 91.0, 6 + 10 * (k // 2)
    out.append(rf"\draw[{colour},line width={lw}pt] ({cx:.2f},{cy:.2f}) -- ({cx + 12:.2f},{cy:.2f});")
    out.append(rf"\filldraw[{colour},draw=white,line width=0.4pt] ({cx + 6:.2f},{cy:.2f}) circle ({dot / 2:.2f});")
    r = e.loc[SYSTEMS[k][0]]   # the measures on which the system is equivalent to Bach, within one spread and within half of it
    n1, n2 = int(r["equivalent"].sum()), int(((r["low"] > -0.5) & (r["high"] < 0.5)).sum())
    out.append(rf"\node[anchor=west,font=\scriptsize,text=nord0,inner sep=0pt] at ({cx + 15:.2f},{cy:.2f}) {{{name}: {n1} and {n2}}};")
out.append(r"\end{tikzpicture}")
(HERE / "against_bach.tex").write_text("% Written by against_bach.py from data/interim/09_equivalence.csv; do not edit.\n" + "\n".join(out) + "\n")
walk = e.loc["walk held out"]
print(f"walk equivalent on {int(walk['equivalent'].sum())} of {len(walk)}; step {walk.loc['after step', 'difference']:+.2f}")
