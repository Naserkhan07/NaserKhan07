"""Draw the stats panel: activity facts on the left, languages on the right."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import github
from pixels import EMPTY, INK, MUTE, ROSE, nice_date, ptext, svg, text

ROOT = Path(__file__).resolve().parent.parent
NOT_CODE = {"certificate-qr"}


def streaks(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        best = max(best, run)
    # Today may simply not have happened yet, so an empty today doesn't end a streak.
    tail = days[:-1] if days and not days[-1]["count"] else days
    now = 0
    for d in reversed(tail):
        if not d["count"]:
            break
        now += 1
    return now, best


def languages(repos):
    totals = {}
    with ThreadPoolExecutor(6) as pool:
        found = list(pool.map(lambda r: github.call(f"repos/{r['full_name']}/languages"), repos))
    for sizes in found:
        for lang, size in sizes.items():
            totals[lang] = totals.get(lang, 0) + size
    whole = sum(totals.values()) or 1
    ranked = sorted(totals.items(), key=lambda t: -t[1])[:5]
    return [(n, b / whole * 100) for n, b in ranked]


def draw(cal, langs, count):
    days = [d for d in cal["days"] if d["date"] <= date.today().isoformat()]
    active = [d for d in days if d["count"]]
    _, best = streaks(days)
    top = max(days, key=lambda d: d["count"])
    facts = [(str(len(active)), "active days"), (str(best), "longest streak, days"),
             (str(top["count"]), f"on the best day, {nice_date(top['date']).title()}"), (str(count), "public projects")]
    out = []
    for i, (n, label) in enumerate(facts):
        x, y = 28 + i % 2 * 200, 34 + i // 2 * 104
        out.append(ptext(n, x, y, 6, INK) + text(label, x, y + 66, 16, MUTE))
    top_share = max((p for _, p in langs), default=1)
    out.append(text("Code in my public projects", 460, 48, 17, MUTE))
    for i, (name, pct) in enumerate(langs):
        y, w = 66 + i * 32, max(4, 180 * pct / top_share)
        out.append(text(name, 460, y + 16, 17, INK) +
                   f'<rect x="570" y="{y + 3}" width="180" height="16" rx="4" fill="{EMPTY}"/>'
                   f'<rect x="570" y="{y + 3}" width="{w:.1f}" height="16" rx="4" fill="{ROSE}"/>' +
                   text(f"{pct:.0f}%" if pct >= 1 else "<1%", 812, y + 17, 17, INK, "end"))
    spoken = ", ".join(f"{n} {p:.0f}%" for n, p in langs)
    return svg(840, 240, "".join(out), f"{len(active)} active days, longest streak {best} days, "
               f"{count} public projects. Languages: {spoken}.")


if __name__ == "__main__":
    # Skip empty repositories, and the certificate host, which is images stored inside HTML.
    mine = [r for r in github.repos() if r["language"] and r["name"] not in NOT_CODE]
    (ROOT / "assets/stats.svg").write_text(draw(github.calendar(), languages(mine), len(mine)),
                                           encoding="utf-8", newline="\n")
    print("Stats drawn.")
