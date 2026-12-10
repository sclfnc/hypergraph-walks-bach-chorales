"""Figure 6 of the report (images/13_layers.pdf, notebook 13, cell 21) as TikZ, in the slides' font.

The means and 95% intervals of the four walks are not written to data/interim: notebook 13 prints them, two decimals, in its stored run
data/html/13_ablation.html ("Layers with an interval: the mean distance from Bach and its 95% interval"), which this script reads.
As in the report: one row per measure, the band of one spread, the walks with the hypergraph in blue and the two-note walks in orange,
filled with the rules and hollow without; two bars of a colour whose means lie within 0.2 are pulled apart. Writes figures/rules_together.tex."""
import re
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).parent
text = BeautifulSoup((HERE.parents[2] / "data" / "html" / "13_ablation.html").read_text(), "html.parser").get_text()
block = text[text.index("Layers with an interval: the mean distance from Bach and its 95% interval, in spreads, 2,000 resamples"):]
block = block[:block.index("- Measures on which")]
number = r"([+-]\d+\.\d+)"
interval = {}
for m, rest in re.findall(r"- ([a-zA-Z0-9 ]+): (.+?)\.\n", block):
    for label, mean, low, high in re.findall(rf"([a-z ,+]+?) {number} \[{number}, {number}\]", rest):
        interval[label.strip(" ,"), m] = (float(mean), float(low), float(high))
assert len(interval) == 4 * 9, len(interval)

MEASURES = [("dissonance", "Off-beat dissonance"), ("attacks per cell", "Attacks per cell"), ("eighths share", "Eighth notes"),
            ("after step", "Direction after a step"), ("after leap", "Direction after a leap"), ("range T", "Tenor over a tenth"),
            ("crossing", "Voice crossing"), ("spacing", "Wide spacing"), ("parallels per 100 steps", "Parallel fifths and octaves")]
# label in the notebook, name, colour, filled (with the rules), offset in the row (up is negative here), line width, dot diameter
WALKS = [("graph, no rules", "Two-note walk (no rules)", "nord12", False, -0.21, 0.8, 3.4),
         ("hypergraph, no rules", "Counts alone (no rules)", "nord10", False, 0.21, 0.8, 3.4),
         ("graph + rules", "Two-note walk", "nord12", True, -0.21, 0.8, 3.4),
         ("hypergraph + rules", "Walk", "nord10", True, 0.21, 1.5, 4.5)]

# in pt: the right edge of the labels, the axis from -2.6 to 10.5 spreads (the width of the slide's box), a row, the legend above the
# rows (user 2026-12-10)
LABEL, LEFT, WIDTH, ROW, LEGEND = 104.0, 110.0, 240.0, 10.5, 23.0
X0, X1 = -2.6, 10.5


def x(v):
    return LEFT + (v - X0) / (X1 - X0) * WIDTH


def dot(cx, cy, colour, filled, d, fade=True):
    # the walks with the rules (filled) and without them (hollow) fade apart through \rtF and \rtH, set by the slide
    op = (r",opacity=\rtF" if filled else r",opacity=\rtH") if fade else ""
    if filled:
        return rf"\filldraw[{colour},draw=white,line width=0.4pt{op}] ({cx:.2f},{cy:.2f}) circle ({d / 2:.2f});"
    return rf"\filldraw[fill=white,draw={colour},line width=0.8pt{op}] ({cx:.2f},{cy:.2f}) circle ({d / 2:.2f});"


bottom = LEGEND + ROW * len(MEASURES)
out = [r"\begin{tikzpicture}[x=1pt,y=-1pt,lab/.style={anchor=east,font=\scriptsize,text=nord0,inner sep=0pt},"
       r"tick/.style={anchor=north,font=\scriptsize,text=nord3,inner sep=0pt}]", r"\providecommand\rtF{1}\providecommand\rtH{1}"]
for i in range(0, len(MEASURES), 2):
    out.append(rf"\fill[nord4,fill opacity=0.5] (0,{LEGEND + ROW * i:.2f}) rectangle ({LEFT + WIDTH:.2f},{LEGEND + ROW * (i + 1):.2f});")
out.append(rf"\fill[nord4,fill opacity=0.8] ({x(-1):.2f},{LEGEND:.2f}) rectangle ({x(1):.2f},{bottom:.2f});")
out.append(rf"\draw[nord3,line width=0.6pt] ({x(0):.2f},{LEGEND:.2f}) -- ({x(0):.2f},{bottom:.2f});")
for i, (m, name) in enumerate(MEASURES):
    y = LEGEND + ROW * (i + 0.5)
    out.append(rf"\node[lab] at ({LABEL:.2f},{y:.2f}) {{{name}}};")
    for key, _, colour, filled, off, lw, d in WALKS:
        mean, low, high = interval[key, m]
        other = next(k for k, _, c, f, *_ in WALKS if c == colour and f != filled)
        if abs(mean - interval[other, m][0]) < 0.2:   # the two bars of a colour would cover each other: pull them apart
            off += 0.15 if filled else -0.15
        yy = y + ROW * off
        out.append(rf"\draw[{colour},line width={lw}pt,opacity=\{'rtF' if filled else 'rtH'}] ({x(low):.2f},{yy:.2f}) -- ({x(high):.2f},{yy:.2f});")
        out.append(dot(x(mean), yy, colour, filled, d))
out.append(rf"\draw[nord3,line width=0.6pt] ({x(X0):.2f},{bottom:.2f}) -- ({x(X1):.2f},{bottom:.2f});")
for v in range(-2, 11, 2):
    out.append(rf"\node[tick] at ({x(v):.2f},{bottom + 3:.2f}) {{{'$-$' if v < 0 else ''}{abs(v)}}};")
# the legend, two columns: the two-note walks, then the walks with the hypergraph
for k, (_, name, colour, filled, _, lw, d) in enumerate(WALKS):
    cx, cy = 60.0 if colour == "nord12" else 200.0, 6 + 10 * (0 if not filled else 1)
    out.append(rf"\draw[{colour},line width={lw}pt] ({cx:.2f},{cy:.2f}) -- ({cx + 12:.2f},{cy:.2f});")
    out.append(dot(cx + 6, cy, colour, filled, d, fade=False))
    out.append(rf"\node[anchor=west,font=\scriptsize,text=nord0,inner sep=0pt] at ({cx + 15:.2f},{cy:.2f}) {{{name}}};")
out.append(r"\end{tikzpicture}")
(HERE / "rules_together.tex").write_text("% Written by rules_together.py from data/html/13_ablation.html; do not edit.\n" + "\n".join(out) + "\n")
print(f"walk on spacing {interval['hypergraph + rules', 'spacing']}, counts alone {interval['hypergraph, no rules', 'spacing']}")
