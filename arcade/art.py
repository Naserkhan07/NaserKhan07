"""Draw the parts that only change when you edit them: banner, headings, cartridges, goal tiles."""
from pathlib import Path

from pixels import (APRICOT, BG, EMPTY, FONT, HEADING, INK, LEVELS, MINT, MINT_HI, MUTE, PANEL, ROSE,
                    grid_path, path_keyframes, pixels, ptext, svg, text, text_width)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

HEADINGS = {"snake": "Snake, fed by my commits", "penalty": "Take a penalty", "projects": "Things I've built",
            "about": "Player one", "year": "My year in commits", "tools": "Inventory",
            "latest": "Latest pushes", "hello": "Say hello"}

# Each cartridge: file, title, two lines, tag, label colour, pixel art and its colours.
CARTRIDGES = [
    ("ultron", "Ultron", "A personal assistant that lives on", "your PC. Say it once and it's done.", "Rust, TypeScript",
     "#7B1F3F", {"#": "#F4E9F0", "o": "#FF5C7A", "x": "#C9A9BE"}, """
...##########...
..############..
.##############.
.##xxxxxxxxxx##.
.##oo##xx##oo##.
.##ooo#xx#ooo##.
.###oo#xx#oo###.
.######xx######.
..####xxxx####..
..###x#xx#x###..
...##x#xx#x##...
....########...."""),
    ("money-printer", "Money Printer", "Finds highlights, adds captions and", "posts them as Shorts and Reels.", "Python, FFmpeg",
     "#1E5B52", {"#": "#FFB56B", "o": "#FFE3BF", "x": "#B8682A"}, """
.....######.....
...##oooooo##...
..#ooo#xx#ooo#..
.#ooo##xx####o#.
.#oo###xxxxxxo#.
.#oo###xx#####x.
.#ooo##xx###oox.
.#ooooo#xx##oox.
.#oxxxxxx###oox.
..#ooo#xx#oooxx.
...##oooooo#xx..
.....######xx..."""),
    ("nixi", "Nixi", "A small desktop assistant with eyes,", "a voice and a view of your screen.", "Python",
     "#33317A", {"#": "#120C2B", "o": "#8DE8FF", "x": "#FFFFFF"}, """
................
................
..############..
.##############.
####oo####oo####
###xooo##xooo###
###oooo##oooo###
###oooo##oooo###
####oo####oo####
.##############.
..############..
................"""),
    ("nexhire", "NexHire", "Hunts jobs across portals and tunes", "your resume for each one.", "JavaScript, Python",
     "#1D4F7C", {"#": "#A5E8FF", "o": "#FFB56B", "x": "#4C93C4"}, """
.....######.....
...##xx#xxx##...
..#xxxx#xxxxx#..
.#xxx####xoxxx#.
.#xx#xx#x#xxxx#.
.#x#xxx#xx#xxx#.
.##############.
.#x#xxx#xx#xxx#.
.#xx#ox#x#xxxx#.
..#xx####xxxx#..
...##xx#xxx##...
.....######....."""),
    ("media-engine", "Media Engine", "Researches, writes and lays out my", "Substack using only GitHub Actions.", "Python",
     "#7A4A1C", {"#": "#FFF1DC", "o": "#D4387F", "x": "#C9A47C"}, """
................
.######..######.
#######xx#######
#ooooo#xx#xxxx##
#ooooo#xx#######
#ooooo#xx#xxxxx#
#######xx#######
#xxxxx#xx#xxxxx#
#######xx#######
#xxxx##xx#xxx###
.######xx######.
.......xx......."""),
    ("story-bot", "Story Bot", "Turns Islamic moral stories into", "short videos. Still in the workshop.", "In progress",
     "#17406B", {"#": "#FFE08A", "o": "#FFFFFF", "x": "#6FA5D8"}, """
.....####.......
...####.....x...
..####..........
..###.....o.....
.####....ooo....
.####...ooooo...
.####....ooo....
.####.....o.....
..####.......#..
..#####....##...
...#########....
.....#####......"""),
]


def hero():
    pitch, cell, cols, rows = 13, 11, 61, 15
    ox, oy = (840 - cols * pitch + 2) / 2, 22
    name = "NASER KHAN"
    lit = {(x + 1, y + 4): i for i, (x, y) in enumerate(pixels(name))}
    out = []
    for x in range(cols):
        for y in range(rows):
            pos = f'x="{ox + x * pitch:g}" y="{oy + y * pitch}" width="{cell}" height="{cell}" rx="2.5"'
            out.append(f'<rect {pos} fill="{EMPTY}" opacity=".62"/>')
            if (x, y) in lit:
                # Shade the letters unevenly, the way real contribution squares are.
                tone = LEVELS[(3, 3, 4, 3, 2, 3, 4, 3)[(x * 5 + y * 3) % 8]]
                out.append(f'<rect class="n" style="animation-delay:{x * .022:.2f}s" {pos} fill="{tone}"/>')
    # A snake patrols the empty squares around the name.
    ring = ([(x, 2) for x in range(0, 20)] + [(20, 1)] + [(x, 1) for x in range(21, 41)] + [(41, 1), (41, 2)] +
            [(x, 2) for x in range(42, 61)] + [(60, y) for y in range(3, 13)] + [(x, 12) for x in range(59, 40, -1)] +
            [(40, 12), (40, 13)] + [(x, 13) for x in range(39, 19, -1)] + [(19, 13), (19, 12)] +
            [(x, 12) for x in range(18, -1, -1)] + [(0, y) for y in range(11, 1, -1)])
    fixed = [ring[0]]
    for c in ring[1:]:  # close any diagonal hop and drop repeats
        p = fixed[-1]
        if c[0] != p[0] and c[1] != p[1]:
            fixed.append((c[0], p[1]))
        if fixed[-1] != c:
            fixed.append(c)
    total, step = len(fixed) - 1, .1
    snake = []
    for i in reversed(range(16)):
        eye = '<path fill="#2B1033" d="M3 2.5h2.4v2.4h-2.4zM7 2.5h2.4v2.4h-2.4z"/>' if i == 0 else ""
        inset = min(2.4, i * .16)
        sx, sy = fixed[-1 - i]
        snake.append(f'<g class="s" style="animation-delay:{(i - total) * step:.2f}s" transform="translate({sx * pitch} {sy * pitch})">'
                     f'<rect x="{inset:g}" y="{inset:g}" width="{cell - 2 * inset:g}" height="{cell - 2 * inset:g}" rx="3" '
                     f'fill="{MINT_HI if i == 0 else MINT}"/>{eye}</g>')
    css = (path_keyframes("p", fixed, total, pitch) + f".s{{animation:p {total * step:.1f}s linear infinite}}"
           "@keyframes n{from{opacity:0}to{opacity:1}}.n{animation:n .35s ease-out both}")
    line = text("I build AI assistants that run on your own PC, and bots that make videos.", 420, 264, 21, INK, "middle")
    return svg(840, 300, "".join(out) + f'<g transform="translate({ox:g} {oy})">{"".join(snake)}</g>' + line,
               "Naser Khan. I build AI assistants that run on your own PC, and bots that make videos.", css)


def heading(s):
    return svg(text_width(s, 3), 21, ptext(s, 0, 0, 3, HEADING), s, bg=None)


def cartridge(title, l1, l2, tag, colour, inks, art):
    rows = art.strip().splitlines()
    icon = "".join(f'<path fill="{ink}" d="{grid_path(["".join(ch if ch == key else "." for ch in r) for r in rows], 34, 38, 6)}"/>'
                   for key, ink in inks.items())
    shell = '<path fill="#D9C3D6" d="M14 0h382v16h14v204a14 14 0 0 1-14 14H14a14 14 0 0 1-14-14V16h14z"/>'
    grip = "".join(f'<rect x="{x}" y="5" width="26" height="5" fill="#B497B1"/>' for x in range(133, 260, 40))
    body = (shell + grip + f'<rect x="16" y="22" width="378" height="180" rx="8" fill="{colour}"/>'
            f'<rect x="26" y="30" width="112" height="88" rx="5" fill="#000" opacity=".25"/>' + icon +
            ptext(title, 152, 46, 3, "#FFF") + text(tag, 152, 98, 17, "#FFF") +
            text(l1, 28, 150, 19, "#FFF") + text(l2, 28, 177, 19, "#FFF") +
            '<path fill="#B497B1" d="M193 212h24l-12 14z"/>')
    return svg(410, 234, body, f"{title}. {l1} {l2} {tag}.", bg=None)


KEEPER = """
....####....
....oooo....
....oooo....
w..xxxxxx..w
wxxxxxxxxxxw
.x.xxxxxx.x.
...xxxxxx...
...xxxxxx...
...kk..kk...
...oo..oo...
...oo..oo...
..kkk..kkk.."""
BALL = [".####.", "##kk##", "#kkkk#", "##kk##", "#k##k#", ".####."]
ZONES = {"top-left": (0, 0), "top-middle": (1, 0), "top-right": (2, 0),
         "bottom-left": (0, 1), "bottom-middle": (1, 1), "bottom-right": (2, 1)}


def sprite(art, inks, size):
    rows = art if isinstance(art, list) else art.strip().splitlines()
    return "".join(f'<path fill="{c}" d="{grid_path(["".join(p if p == k else "." for p in r) for r in rows], 0, 0, size)}"/>'
                   for k, c in inks.items())


keeper = lambda size: sprite(KEEPER, {"#": "#4A2338", "o": "#E8B38F", "x": APRICOT, "w": "#FFF", "k": "#4A2338"}, size)
ball = lambda size: sprite(BALL, {"#": "#FFF", "k": "#2B1033"}, size)


def goal_frame():
    """A goal on an 840 by 330 stage: posts at 40 and 800, bar at 28, grass from 290."""
    net = "".join(f"M{x} 40V290" for x in range(62, 800, 22)) + "".join(f"M52 {y}H788" for y in range(62, 290, 22))
    grass = "".join(f'<rect x="{x}" y="290" width="70" height="40" fill="{"#2E7D5B" if x // 70 % 2 else "#338A65"}"/>'
                    for x in range(0, 840, 70))
    return (f'<rect width="840" height="330" fill="{BG}"/>{grass}<path stroke="#6B3E68" stroke-width="1.5" fill="none" d="{net}"/>'
            f'<path fill="{INK}" d="M40 28h760v262h-14V42H54v248H40z"/>')


def goal_tile(zone):
    col, row = ZONES[zone]
    cx, cy = col * 280 + 140, (106, 226)[row]
    ring = (f'<circle class="t" cx="{cx}" cy="{cy}" r="38" fill="none" stroke="{ROSE}" stroke-width="6"/>'
            f'<circle cx="{cx}" cy="{cy}" r="9" fill="{ROSE}"/>') if col != 1 else ""
    man = f'<g transform="translate(354 146)">{keeper(12)}</g>'
    mark = (f'<circle class="t" cx="420" cy="{cy if row == 0 else 268}" r="{30 if row == 0 else 22}" fill="none" stroke="{ROSE}" stroke-width="6"/>'
            if col == 1 else "")
    css = ("@keyframes t{50%{opacity:.35}}.t{animation:t 1.8s ease-in-out infinite}"
           "@media (prefers-reduced-motion:reduce){.t{animation:none}}")
    title = f"Shoot {zone.replace('-', ' ')}"
    x, y = col * 280, row * 165
    art = (f'<clipPath id="z"><rect x="{x + 3}" y="{y + 3}" width="274" height="159" rx="10"/></clipPath>'
           f'<g clip-path="url(#z)">{goal_frame()}{man}{ring}{mark}</g>')
    return svg(280, 165, art, title, css, bg=None, view=f"{x} {y} 280 165")


def main():
    (ASSETS / "hero.svg").write_text(hero(), encoding="utf-8", newline="\n")
    for k, s in HEADINGS.items():
        (ASSETS / f"headings/{k}.svg").write_text(heading(s), encoding="utf-8", newline="\n")
    for name, *rest in CARTRIDGES:
        (ASSETS / f"projects/{name}.svg").write_text(cartridge(*rest), encoding="utf-8", newline="\n")
    for z in ZONES:
        (ASSETS / f"goal/{z}.svg").write_text(goal_tile(z), encoding="utf-8", newline="\n")
    glyphs = ",".join(f'"{k}":{v}'.replace("'", '"') for k, v in FONT.items() if k != "'")
    (ROOT / "game/font.js").write_text(f"// Generated by arcade/art.py\nconst FONT={{{glyphs}}};\n", newline="\n")
    print("Banner, headings, cartridges and goal drawn.")


if __name__ == "__main__":
    main()
