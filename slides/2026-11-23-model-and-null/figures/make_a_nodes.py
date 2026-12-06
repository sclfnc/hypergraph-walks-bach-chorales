"""Figure 2 of the report, BWV 316 bar 9, again for the slides, with four quarter notes coloured in Nord red (nord11): panel (a),
as written, each note labelled with its voice and pitch; panel (b), on the grid, the same notes over their four sixteenths, with
no label. The code of notebook 04 (the cell of BWV 316 and the two after it) is run as it is; only the colour and the labels are added. Writes
hyperedge_shapes_a_nodes.pdf and hyperedge_shapes_b_nodes.pdf in slides/2026-11-23-model-and-null/figures; images/ is not
touched."""
import json, os, sys, shutil, subprocess, tempfile
from pathlib import Path
from collections import defaultdict
from math import prod
import numpy as np, pandas as pd
from matplotlib.colors import to_rgb
from music21 import converter
ROOT = Path(__file__).resolve().parents[3]
NB = ROOT / "notebooks"; sys.path.insert(0, str(NB)); os.chdir(NB)
from utils import harmoniser as F
from utils.figures import palette
OUTDIR = ROOT / "slides/2026-11-23-model-and-null/figures"
RAW = ROOT / "data/raw"
corpus = pd.read_csv(ROOT / "data/interim/01_corpus.csv").set_index("file")
cells = json.load(open(NB / "04_hypergraph.ipynb"))["cells"]
src = lambda i: "".join(cells[i]["source"])
ns = dict(np=np, pd=pd, converter=converter, corpus=corpus, RAW=RAW, F=F, palette=palette, to_rgb=to_rgb, prod=prod, defaultdict=defaultdict)
# the cell of BWV 316 without its last part, the check against the chorale's grid (it needs the grids of the whole corpus), then the two cells after it:
# the MusiXTeX notes and the hyperedges (the cell after them writes images/, which this script must not touch); found by their text, not by their position
first = next(i for i in range(len(cells)) if "# the same cells in the grid of the chorale" in src(i))
exec(src(first)[:src(first).index("# the same cells in the grid of the chorale")], ns)
exec(src(first + 1), ns)
exec(src(first + 2), ns)

ORDER = ["Soprano", "Alto", "Tenor", "Bass"]
NAME = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "G#", "A", "Bb", "B"]
TARGETS = [(0, 0), (2, 8), (1, 12), (3, 12)]   # (voice, cell): four quarter notes, soprano first
label = {}
for v, c in TARGETS:
    m = ns["GRID"][v][0][c]
    assert ns["GRID"][v][1][c] and not any(ns["GRID"][v][1][c + 1:c + 4])   # attacked here, held for a quarter
    assert all(p == m for p in ns["GRID"][v][0][c:c + 4])
    assert "#" not in NAME[m % 12] and "b" not in NAME[m % 12][1:]
    label[v, c] = f"{ORDER[v]} {NAME[m % 12]}{m // 12 - 1}"
print(label)


def coloured(tied):
    """The music of a panel with the four notes in red: in (a) the note where it starts, with a tikzmark for its label; in (b) its
    four cells, ties and beam included (the beam of a beat is drawn by the field of its last cell)."""
    lines = ns["music"](tied).split("\n")
    notes = [i for i, l in enumerate(lines) if l.startswith(r"\notes ")]
    assert len(notes) == ns["CELLS"]
    for v, c in TARGETS:
        for cc in (range(c, c + 4) if tied else [c]):
            fields = lines[notes[cc]][len(r"\notes "):-len(r"\en")].split("&")
            k = 3 - v   # the fields run bass first
            p, _ = ns["position"](v, ns["GRID"][v][0][cc])
            mark = "" if tied else r"\zcharnote{%d}{\tikzmark{lab-%d}}" % (p, v)
            fields[k] = r"\color{hl}" + fields[k] + mark + r"\color{black}"
            lines[notes[cc]] = r"\notes " + "&".join(fields) + r"\en"
    return "\n".join(lines)


labels = " ".join(r"\node[anchor=west, font=\sffamily\scriptsize\bfseries, text=hl, fill=white, inner sep=1pt] at ($(pic cs:lab-%d) + (-7.7pt, 0pt)$) {%s};"
                  % (v, label[v, c]) for v, c in TARGETS)
head = ns["head"] + [r"\definecolor{hl}{HTML}{5E81AC}"]   # nord10, the accent of the slides
ELEM = "6.8pt"
for name, tied in (("a", False), ("b", True)):
    out = OUTDIR / f"hyperedge_shapes_{name}_nodes.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, f"m_{name}.tex").write_text(r"{\smallmusicsize\elemskip=" + ELEM + "\n" + coloured(tied) + "}\n")
        # the labels after the music, so that their white box covers the staff lines; panel (b) has none
        after = [] if tied else [r"\tikz[remember picture,overlay]{" + labels + "}%"]
        doc = head + [r"\begin{document}", r"\tikz[remember picture,overlay]{" + ns["overlay"][name] + "}%", r"\hbox{\input{m_" + name + r".tex}}%"] + after + [r"\end{document}"]
        Path(tmp, f"{name}.tex").write_text("\n".join(doc) + "\n")
        run = subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", f"{name}.tex"], cwd=tmp, capture_output=True, text=True)
        assert run.returncode == 0, run.stdout[-3000:]
        subprocess.run(["pdfcrop", "--margins", "0", f"{name}.pdf", f"{name}_crop.pdf"], cwd=tmp, check=True, capture_output=True)
        size = subprocess.run(["pdfinfo", f"{name}_crop.pdf"], cwd=tmp, check=True, capture_output=True, text=True).stdout
        print(name, [l for l in size.splitlines() if l.startswith("Page size")])
        OUTDIR.mkdir(exist_ok=True)
        shutil.copy(Path(tmp, f"{name}_crop.pdf"), out)
        print("written", out)
