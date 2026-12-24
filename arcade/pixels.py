"""Palette, pixel font and small SVG helpers shared by every drawing."""
from html import escape

BG, PANEL, EMPTY = "#2B1033", "#1F0A26", "#43204D"
LEVELS = [EMPTY, "#8A3A6E", "#C24F8C", "#EF93C4", "#FFD9EB"]
MINT, MINT_HI, APRICOT = "#6EE7C8", "#C9FFEF", "#FFB56B"
INK, MUTE, ROSE, HEADING = "#FFF1F7", "#D3B0D0", "#EF93C4", "#DB4C94"
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"

# Seven rows per glyph, exactly as tall as a week on the contribution graph.
_RAW = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .#### #.... #.... #.... #.... #.... .####
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .#### #.... #.... #.### #...# #...# .####
H #...# #...# #...# ##### #...# #...# #...#
I ### .#. .#. .#. .#. .#. ###
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# ##..# ##..# #.#.# #..## #..## #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# ##.## #...#
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 #..#. #..#. #..#. ##### ...#. ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. ..#.. ..#.. ..#..
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
. . . . . . . #
, .. .. .. .. .. .# #.
! # # # # # . #
? .###. #...# ....# ...#. ..#.. ..... ..#..
: . . # . . # .
- ... ... ... ### ... ... ...
+ ..... ..#.. ..#.. ##### ..#.. ..#.. .....
' # # . . . . .
/ ....# ....# ...#. ..#.. .#... #.... #....
% ##..# ##..# ...#. ..#.. .#... #..## #..##
_ ##### ##### ##### ##### ##### ##### #####
"""
FONT = {l.split()[0]: l.split()[1:] for l in _RAW.strip().splitlines()}
FONT[" "] = ["..."] * 7
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def nice_date(iso):
    _, m, d = iso.split("-")
    return f"{MONTHS[int(m) - 1]} {int(d)}"


def text_width(s, size):
    return (sum(len(FONT.get(c, FONT["?"])[0]) + 1 for c in s.upper()) - 1) * size


def pixels(s):
    """Yield (column, row) for every lit pixel of a string."""
    x = 0
    for c in s.upper():
        g = FONT.get(c, FONT["?"])
        for r, row in enumerate(g):
            for i, p in enumerate(row):
                if p == "#":
                    yield x + i, r
        x += len(g[0]) + 1


def grid_path(rows, x, y, size):
    """One path for a bitmap given as strings; any character but '.' is lit."""
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            if row[c] in ". ":
                c += 1
                continue
            n = c
            while n < len(row) and row[n] not in ". ":
                n += 1
            out.append(f"M{x + c * size:g} {y + r * size:g}h{(n - c) * size:g}v{size:g}h-{(n - c) * size:g}z")
            c = n
    return "".join(out)


def ptext(s, x, y, size, fill, anchor="start", extra=""):
    w = text_width(s, size)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    rows = [".".join(FONT.get(c, FONT["?"])[r] for c in s.upper()) for r in range(7)]
    return f'<path fill="{fill}" d="{grid_path(rows, x, y, size)}"{extra}/>'


def text(s, x, y, size=17, fill=INK, anchor="start", weight=400):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}" font-family="{SANS}">{escape(s)}</text>')


def svg(w, h, body, title, css="", bg=BG, view=None):
    style = f"<style>{css}</style>" if css else ""
    back = f'<rect width="{w}" height="{h}" rx="14" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view or f"0 0 {w} {h}"}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(title, quote=True)}"><title>{escape(title)}</title>{style}{back}{body}</svg>\n')


def turns(path):
    """Indexes where a cell path starts, turns or ends."""
    keep = [0]
    for i in range(1, len(path) - 1):
        a, b, c = path[i - 1], path[i], path[i + 1]
        if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
            keep.append(i)
    return keep + [len(path) - 1]


def path_keyframes(name, path, total, pitch):
    """Keyframes moving along a cell path; `total` is the loop length in steps."""
    f = [f"{i / total * 100:.3f}%{{transform:translate({path[i][0] * pitch:g}px,{path[i][1] * pitch:g}px)}}"
         for i in turns(path)]
    if len(path) - 1 < total:
        f.append(f"100%{{transform:translate({path[-1][0] * pitch:g}px,{path[-1][1] * pitch:g}px)}}")
    return f"@keyframes {name}{{{''.join(f)}}}"
