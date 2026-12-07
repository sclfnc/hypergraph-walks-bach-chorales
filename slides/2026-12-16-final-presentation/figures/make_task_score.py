"""The score of the slide "The Task": the first two phrases of BWV 316 (the upbeat and bars 1 to 4) as written, in its own key, in black
on a transparent ground, the band of the soprano is drawn by the slide. Reads the chorale from data/raw/bach, engraves it with Verovio and writes
figures/task_score.pdf; it prints, for each staff, where its top and bottom lines lie as fractions of the height of the figure,
from the top, for the marks that the slide sets beside the staves. Needs music21, verovio and rsvg-convert (env `gen`). Run from the
folder of the talk: python figures/make_task_score.py"""
import re
import subprocess
import tempfile
from pathlib import Path

import verovio
from music21 import converter

ROOT = Path(__file__).resolve().parents[3]
FILE, FIRST, LAST = "bwv316.mxl", 0, 4
OUT = Path(__file__).resolve().parent / "task_score.pdf"
SCALE = 26     # the slide sets the figure at 300 pt, the body of the slide less the names of the voices and the bracket

score = converter.parse(ROOT / "data/raw/bach" / FILE)
excerpt = score.measures(FIRST, LAST)
assert len(excerpt.parts) == 4
for part in excerpt.parts:
    part.partName = part.partAbbreviation = ""          # the slide sets the names of the voices
for note in excerpt.recurse().notes:
    note.lyrics = []                                     # the two verses of the file are left out

with tempfile.TemporaryDirectory() as tmp:
    xml = Path(tmp, "excerpt.musicxml")
    excerpt.write("musicxml", fp=xml)
    tk = verovio.toolkit()
    tk.setOptions({
        "scale": SCALE, "breaks": "none", "adjustPageWidth": True, "adjustPageHeight": True, "pageWidth": 6000,   # one system, at its natural width
        "pageMarginLeft": 0, "pageMarginRight": 0, "pageMarginTop": 0, "pageMarginBottom": 0,
        "header": "none", "footer": "none", "mnumInterval": 0,
        "spacingLinear": 0.23, "spacingNonLinear": 0.55, "svgViewBox": True,
        "spacingStaff": 11,   # wide enough that no note pushes a gap: the three gaps between staves come out equal (checked below)
    })
    assert tk.loadFile(str(xml))
    svg = tk.renderToSVG(1)
    Path(tmp, "score.svg").write_text(svg)
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(OUT), str(Path(tmp, "score.svg"))], check=True)

# the staves: the y of their five lines, in the units of the page group, over the height of the page
height = float(re.search(r'<svg[^>]*class="definition-scale"[^>]*viewBox="0 0 [\d.]+ ([\d.]+)"', svg).group(1))
staves = re.findall(r'<g [^>]*class="staff"[^>]*>(.*?)<g [^>]*class="(?:clef|layer|keySig|meterSig)', svg, re.S)[:4]
lines = []
for name, staff in zip(("Soprano", "Alto", "Tenor", "Bass"), staves):
    ys = [float(y) for y in re.findall(r'<path d="M[\d.]+ ([\d.]+) L', staff)][:5]
    assert len(ys) == 5, ys
    lines.append(ys)
    print(f"{name}: lines from {min(ys) / height:.4f} to {max(ys) / height:.4f} of the height")
gaps = [min(lines[i + 1]) - max(lines[i]) for i in range(3)]
assert max(gaps) - min(gaps) < 0.5, gaps
print("gaps between staves:", [round(g / (max(lines[0]) - min(lines[0])), 3) for g in gaps], "staff heights")
size = subprocess.run(["pdfinfo", str(OUT)], check=True, capture_output=True, text=True).stdout
print([line for line in size.splitlines() if line.startswith("Page size")], "written", OUT)
