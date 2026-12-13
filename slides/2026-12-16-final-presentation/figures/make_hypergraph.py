"""The figure of the slide "The Hypergraph", in four steps, from the two panels that notebook 04 writes (Figure 1 of the report and its
panel (a), the bar as written). The notebook is not run: each PDF is decompressed with mutool and some of its drawing is turned off in
place, an operator or a text replaced by blanks of the same length, so that the file keeps its offsets. Writes, in figures/:
  hypergraph_written.pdf  panel (a) without its words, its ruler of the beats, the borders of its cells and its staff lines
  hypergraph_grid.pdf     Figure 1 without its words
The slide writes the words itself, in its own font. Needs mutool. Run from the folder of the talk: python figures/make_hypergraph.py"""
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
IMAGES, OUT = ROOT / "images", Path(__file__).resolve().parent
GRID = "0.84706 0.87059 0.91374 RG"   # the borders of the cells (nord4)
MUTED = "0.29805 0.33725 0.4157 RG"   # the ruler of the beats in panel (a) (nord3)


def blank(m):
    return re.sub(r"\S", " ", m.group(0))


def edit(name, out, strokes_off=(), staff_off=False):
    with tempfile.TemporaryDirectory() as tmp:
        plain = Path(tmp, "plain.pdf")
        subprocess.run(["mutool", "clean", "-d", str(IMAGES / f"{name}.pdf"), str(plain)], check=True)
        d = plain.read_bytes().decode("latin1")
        fonts = set(re.findall(r"/(\w+)\s+\d+ 0 R", d))
        # the words: every text in the font of the labels, Nimbus Roman (the notes are in the MusiXTeX fonts)
        nimbus = {f for f in fonts if re.search(rf"/{f}\s+(\d+) 0 R", d) and "NimbusRom" in font_name(d, f)}
        assert len(nimbus) == 1, nimbus
        f = nimbus.pop()
        d, n = re.subn(rf"BT\s*/{f} [\d.]+ Tf.*?ET", blank, d, flags=re.S)
        print(name, "words off:", n)
        for colour in strokes_off:   # a stroke of this colour ends its path without painting it
            d, n = re.subn(rf"(q \n[\d. ]+ rg {colour}\n[\d.]+ w \n(?:[\d.\- ]+ [ml] \n)+)S", r"\1n", d)
            print(name, colour, "strokes off:", n)
        if staff_off:   # the horizontal strokes from the left edge to the right one end their path without painting it
            d, n = re.subn(r"(?<![\d.])(0 ([\d.]+) m\s+250\.\d+ \2 l\s+)S\b", r"\1n", d)
            print(name, "staff lines off:", n)
            assert n == 20, n
        plain.write_bytes(d.encode("latin1"))
        subprocess.run(["mutool", "clean", "-z", str(plain), str(OUT / out)], check=True)


def font_name(d, f):
    ref = re.search(rf"/{f}\s+(\d+) 0 R", d).group(1)
    obj = re.search(rf"\n{ref} 0 obj(.*?)endobj", d, re.S).group(1)
    base = re.search(r"/BaseFont\s*/(\S+)", obj)
    return base.group(1) if base else ""


# panel (a) is drawn smaller than the figure, with its staves a little taller: the slide scales it by 0.973 in height and draws it without
# its staff lines, over those of the figure, so that each line is one stroke from the clef to the end
edit("hyperedge_shapes_a", "hypergraph_written.pdf", strokes_off=(GRID, MUTED), staff_off=True)
edit("04_hyperedges", "hypergraph_grid.pdf")
