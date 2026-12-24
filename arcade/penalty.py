"""The penalty shootout. A visitor opens an issue, this takes the kick and redraws the scoreboard."""
import json
import os
import random
import re
import sys
from pathlib import Path

from art import ZONES, ball, goal_frame, keeper
from pixels import APRICOT, INK, MINT, MUTE, ROSE, ptext, svg, text

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "arcade/penalty.json"


def load():
    return json.loads(LOG.read_text()) if LOG.exists() else {"goals": 0, "saves": 0, "scorers": {}, "kicks": []}


def kick(zone):
    """The keeper guesses a side. Right side and right height is a save, right side alone is a coin toss."""
    col, row = ZONES[zone]
    dive = random.choice(list(ZONES))
    dcol, drow = ZONES[dive]
    saved = dcol == col and (drow == row or random.random() < .5)
    # When the keeper reaches it, draw them at the ball.
    return (zone if saved else dive), saved


def draw(log):
    last = log["kicks"][0] if log["kicks"] else None
    spot = lambda z: (ZONES[z][0] * 270 + 150, (105, 225)[ZONES[z][1]])
    css = ""
    if last:
        bx, by = spot(last["zone"])
        kx, ky = spot(last["dive"])
        if not last["saved"] and last["dive"] == last["zone"]:
            kx += 90 if kx < 600 else -90
        lean = {0: -70, 1: 0, 2: 70}[ZONES[last["dive"]][0]]
        css = (f"@keyframes b{{0%,22%{{transform:translate(402px,286px) scale(1)}}36%,92%{{transform:translate({bx - 18}px,{by - 18}px) scale(.8)}}"
               f"100%{{transform:translate(402px,286px) scale(1)}}}}"
               f"@keyframes k{{0%,22%{{transform:translate(420px,218px)}}36%,92%{{transform:translate({kx}px,{ky}px) rotate({lean}deg)}}"
               f"100%{{transform:translate(420px,218px)}}}}"
               "@keyframes r{0%,36%{opacity:0}38%,92%{opacity:1}100%{opacity:0}}"
               ".b{animation:b 5s ease-out infinite}.k{animation:k 5s ease-out infinite}.r{animation:r 5s linear infinite}")
        word, colour = ("SAVED!", APRICOT) if last["saved"] else ("GOAL!", MINT)
        right = (f'<g class="r">{ptext(word, 470, 28, 7, colour)}</g>' +
                 text(f"@{last['user']} shot {last['zone'].replace('-', ' ')}", 470, 108, 18, INK))
        moving = (f'<g class="k" transform="translate({kx} {ky}) rotate({lean})"><g transform="translate(-60 -72)">{keeper(10)}</g></g>'
                  f'<g class="b" transform="translate({bx - 18} {by - 18}) scale(.8)">{ball(6)}</g>')
        title = (f"Last kick: {last['user']} shot {last['zone'].replace('-', ' ')}, {'saved' if last['saved'] else 'goal'}. "
                 f"{log['goals']} goals, {log['saves']} saves.")
    else:
        right = ptext("NO KICKS YET", 470, 28, 5, INK) + text("Pick a corner above and take the first one.", 470, 92, 18, INK)
        moving = f'<g transform="translate(360 146)">{keeper(10)}</g><g transform="translate(402 286)">{ball(6)}</g>'
        title = "Penalty shootout scoreboard. No kicks yet."
    tally = (ptext(str(log["goals"]), 470, 136, 5, INK) + text("goals", 470, 194, 16, MUTE) +
             ptext(str(log["saves"]), 580, 136, 5, INK) + text("saves", 580, 194, 16, MUTE))
    best = sorted(log["scorers"].items(), key=lambda s: (-s[1], s[0].lower()))[:3]
    names = "".join(text(f"{n}  @{u if len(u) <= 14 else u[:13] + '…'}", 680, 150 + i * 23, 16, INK) for i, (u, n) in enumerate(best))
    if best:
        names = text("Top scorers", 680, 128, 15, ROSE) + names
    scene = f'<g transform="translate(24 24) scale(.5)"><clipPath id="g"><rect width="840" height="330" rx="16"/></clipPath><g clip-path="url(#g)">{goal_frame()}{moving}</g></g>'
    return svg(840, 213, scene + right + tally + names, title, css)


def main():
    log = load()
    if "--draw" not in sys.argv:
        title, user, number = os.environ["ISSUE_TITLE"], os.environ["ISSUE_USER"], int(os.environ["ISSUE_NUMBER"])
        zone = title.strip().lower().removeprefix("penalty|")
        out = Path(os.environ.get("RESULT_FILE", "result.md"))
        if zone not in ZONES or not re.fullmatch(r"[A-Za-z0-9\[\]-]{1,45}", user):
            out.write_text("That spot isn't on the goal. Go back to the profile and click one of the six targets.\n")
            return
        if any(k["issue"] == number for k in log["kicks"]):
            return
        dive, saved = kick(zone)
        log["saves" if saved else "goals"] += 1
        if not saved:
            log["scorers"][user] = log["scorers"].get(user, 0) + 1
        log["kicks"] = ([{"issue": number, "user": user, "zone": zone, "dive": dive, "saved": saved}] + log["kicks"])[:20]
        LOG.write_text(json.dumps(log, indent=1) + "\n", newline="\n")
        where, went = zone.replace("-", " "), dive.replace("-", " ")
        result = (f"🧤 **Saved!** You went {where} and the keeper read it." if saved
                  else f"⚽ **GOAL!** You went {where}, the keeper dived {went}. That's {log['scorers'][user]} for you.")
        out.write_text(f"{result}\n\nScore so far: {log['goals']} goals, {log['saves']} saves. "
                       "[Take another one](https://github.com/Naserkhan07#penalty)\n", encoding="utf-8")
    (ROOT / "assets/scoreboard.svg").write_text(draw(log), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
