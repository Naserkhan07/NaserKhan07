"""Draw the contribution calendar as a small city. Taller buildings mean busier days."""
from math import sqrt

from pixels import APRICOT, EMPTY, INK, LEVELS, MONTHS, MUTE, nice_date, ptext, svg, text

AX, AY, BX, BY = 13.4, 2.5, -9.5, 7.5  # one week step, one weekday step
OX, OY, TOWER = 88, 196, 150


def shade(hex_, k):
    return "#" + "".join(f"{int(int(hex_[i:i + 2], 16) * k):02X}" for i in (1, 3, 5))


def draw(cal):
    days = cal["days"]
    top = max((d["count"] for d in days), default=1) or 1
    best = max(days, key=lambda d: d["count"])
    out, label = [], ""
    at = lambda w, d: (OX + w * AX + d * BX, OY + w * AY + d * BY)
    f, seen = .86, set()
    for d in sorted(days, key=lambda d: (d["week"], d["day"])):
        w, k = d["week"], d["day"]
        h = 2 if not d["count"] else 6 + (TOWER - 6) * sqrt(d["count"] / top)
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = at(w, k), at(w + f, k), at(w + f, k + f), at(w, k + f)
        c = LEVELS[d["level"]] if d["count"] else EMPTY
        p = lambda *q: "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in q) + "z"
        out.append(f'<path fill="{shade(c, .62)}" d="{p((x3, y3 - h), (x2, y2 - h), (x2, y2), (x3, y3))}"/>'
                   f'<path fill="{shade(c, .8)}" d="{p((x1, y1 - h), (x2, y2 - h), (x2, y2), (x1, y1))}"/>'
                   f'<path fill="{c}" d="{p((x0, y0 - h), (x1, y1 - h), (x2, y2 - h), (x3, y3 - h))}"/>')
        if d is best and d["count"]:
            mx, my = (x0 + x2) / 2, y0 - h - 12
            label = (f'<path stroke="{APRICOT}" stroke-width="2" d="M{mx:.1f} {my + 9:.1f}v-16"/>' +
                     ptext(f"{nice_date(d['date'])}: {d['count']}", mx, my - 34, 3, APRICOT, "middle"))
        month = d["date"][:7]
        if month not in seen and k == 0 and int(d["date"][8:]) <= 7:
            seen.add(month)
            x, y = at(w, 7.6)
            out.append(text(MONTHS[int(month[5:]) - 1].title(), x, y + 12, 14, MUTE, "middle"))
    head = (ptext(str(cal["total"]), 28, 30, 7, INK) +
            text("contributions in the last year", 28, 106, 18, MUTE) +
            text("Each building is a day. Busier days stand taller (square-root scale).", 28, 420, 15, MUTE))
    title = (f"City of {cal['total']} contributions over the last year. "
             f"Busiest day: {nice_date(best['date']).title()} with {best['count']}.")
    return svg(840, 442, head + "".join(out) + label, title)
