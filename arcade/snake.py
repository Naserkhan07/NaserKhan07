"""Play a game of snake on the contribution calendar and record it as an SVG."""
import json
import sys
from collections import deque
from pathlib import Path

from pixels import (APRICOT, INK, LEVELS, MINT, MINT_HI, MUTE, nice_date, path_keyframes, ptext, svg)

PITCH, CELL, STEP = 15, 12, 0.09
START_LENGTH, MAX_LENGTH = 4, 45
ROOT = Path(__file__).resolve().parent.parent


def route(head, goals, blocked, w, h):
    """Shortest path from head to any goal, walking on the board or the ring around it."""
    came, queue = {head: None}, deque([head])
    while queue:
        cur = queue.popleft()
        if cur in goals and cur != head:
            path = []
            while cur != head:
                path.append(cur)
                cur = came[cur]
            return path[::-1]
        for dx, dy in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            n = (cur[0] + dx, cur[1] + dy)
            if -1 <= n[0] <= w and -1 <= n[1] <= h and n not in came and n not in blocked:
                came[n] = cur
                queue.append(n)
    return None


def play(food, w, h=7):
    """Return (path, meals): every head position, and the step at which each cell is eaten."""
    path = [(x, 3) for x in range(-START_LENGTH - 2, 0)]
    length, left, meals = START_LENGTH, set(food), {}

    def advance(cell):
        nonlocal length
        path.append(cell)
        if cell in left:
            left.discard(cell)
            meals[cell] = len(path) - 1
            length = min(length + 1, MAX_LENGTH)

    while left:
        body = path[-length:]
        trip = route(path[-1], left, set(body[1:]), w, h)
        if trip:
            after = (path + trip)[-(length + 1):]
            safe = route(after[-1], {after[0]}, set(after[1:]), w, h) is not None
        if trip and safe:
            for cell in trip:
                advance(cell)
            continue
        # No safe meal right now: follow the tail for a step until the way opens.
        chase = route(path[-1], {body[0]}, set(body[1:]), w, h) or trip
        if not chase or len(path) > 6000:
            chase = route(path[-1], left, set(), w, h)
            for cell in chase:
                advance(cell)
            continue
        advance(chase[0])
    body = path[-length:]
    out = {(w, y) for y in range(-1, h + 1)}
    if path[-1] not in out:
        for cell in route(path[-1], out, set(body[1:]), w, h) or route(path[-1], out, set(), w, h):
            advance(cell)
    x, y = path[-1]
    # Run on until the whole body has left the stage, so the loop restarts unseen.
    path += [(x + i, y) for i in range(1, length + 4)]
    return path, meals


def draw(cal):
    days = {(d["week"], d["day"]): d for d in cal["days"]}
    w = max(k[0] for k in days) + 1
    food = [k for k, d in days.items() if d["count"]]
    path, meals = play(food, w)
    # Hold the "level clear" screen for a moment before the board refills.
    clear = (max(meals.values()) if meals else 0) + 6
    total = max(len(path) - 1, clear + round(4.5 / STEP))
    T = total * STEP
    ox, oy, W, H = (840 - w * PITCH + PITCH - CELL) / 2, 92, 840, 238
    pc = lambda step: f"{step / total * 100:.3f}%"

    css = [f".c{{animation:{T:.2f}s linear infinite}}.s,.g{{animation:{T:.2f}s linear infinite}}"
           f".h{{opacity:0;animation:{T:.2f}s step-end infinite}}",
           path_keyframes("p", path, total, PITCH)]
    board, eaten = [], sorted(meals.items(), key=lambda m: m[1])
    for (x, y), d in days.items():
        pos = f'x="{ox + x * PITCH:g}" y="{oy + y * PITCH:g}" width="{CELL}" height="{CELL}" rx="2.5"'
        board.append(f'<rect {pos} fill="{LEVELS[0]}"/>')
        if d["count"]:
            i = meals[(x, y)]
            css.append(f"@keyframes e{i}{{0%,{pc(i)}{{opacity:1}}{pc(i + .6)},99%{{opacity:0}}100%{{opacity:1}}}}")
            board.append(f'<rect class="c" style="animation-name:e{i}" {pos} fill="{LEVELS[d["level"]]}"/>')

    # The snake: every piece follows the same track, a little later than the one before.
    pieces, longest = [], min(START_LENGTH + len(meals), MAX_LENGTH)
    for i in reversed(range(longest)):
        inset = 0 if i == 0 else min(2.5, .6 + i * .05)
        size = CELL + 1 - inset * 2
        off = (CELL - size) / 2
        shape = (f'<rect x="{off:g}" y="{off:g}" width="{size:g}" height="{size:g}" rx="{4 if i == 0 else 3}" '
                 f'fill="{MINT_HI if i == 0 else MINT}"/>')
        if i == 0:
            shape += '<path fill="#2B1033" d="M3 3h2.4v2.4h-2.4zM7 3h2.4v2.4h-2.4zM3.6 8h5.2v1.4h-5.2z"/>'
        delay = i * STEP - T if i else 0
        piece = f'<g class="s" style="animation-name:p;animation-delay:{delay:.3f}s" transform="translate(-60 0)">{shape}</g>'
        if i >= START_LENGTH:
            born = eaten[i - START_LENGTH][1]
            css.append(f"@keyframes b{i}{{0%,{pc(born)}{{opacity:0}}{pc(born + 1)},100%{{opacity:1}}}}")
            piece = f'<g class="g" style="animation-name:b{i}">{piece}</g>'
        pieces.append(piece)

    # Heads-up display: running score on the left, the day just eaten on the right.
    hud, score = [ptext("SCORE", 24, 24, 3, MUTE)], 0
    marks = [(0, None)] + [(i, days[k]) for k, i in eaten]
    for n, (at, d) in enumerate(marks):
        until = marks[n + 1][0] if n + 1 < len(marks) else total
        score += d["count"] if d else 0
        start = "" if at == 0 else "0%{opacity:0}"
        css.append(f"@keyframes h{n}{{{start}{pc(at)}{{opacity:1}}{pc(until)},100%{{opacity:{int(until == total)}}}}}")
        label = f"{nice_date(d['date'])}  +{d['count']}" if d else "READY"
        hud.append(f'<g class="h" style="animation-name:h{n}">{ptext(str(score), 126, 24, 3, INK)}'
                   f'{ptext(label, 816, 24, 3, APRICOT, "end")}</g>')
    css.append(f"@keyframes w{{0%{{opacity:0}}{pc(clear)}{{opacity:1}}99%,100%{{opacity:0}}}}")
    win = (f'<g class="h" style="animation-name:w">{ptext("YEAR CLEARED!", 420, oy + 34, 5, INK, "middle")}</g>')
    body = (f'<clipPath id="k"><rect width="{W}" height="{H}" rx="14"/></clipPath><g clip-path="url(#k)">'
            f'{"".join(board)}{"".join(hud)}{win}<g transform="translate({ox:g} {oy})">{"".join(pieces)}</g></g>')
    title = (f"A snake game played on Naser's contribution graph. The snake eats {len(food)} active days "
             f"worth {cal['total']} contributions.")
    return svg(W, H, body, title, "".join(css))


if __name__ == "__main__":
    import github
    from skyline import draw as skyline
    cal = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else github.calendar()
    (ROOT / "game/contributions.json").write_text(json.dumps(cal, separators=(",", ":")) + "\n", newline="\n")
    (ROOT / "assets/snake.svg").write_text(draw(cal), encoding="utf-8", newline="\n")
    (ROOT / "assets/skyline.svg").write_text(skyline(cal), encoding="utf-8", newline="\n")
    print(f"Snake and skyline drawn from {cal['total']} contributions.")
