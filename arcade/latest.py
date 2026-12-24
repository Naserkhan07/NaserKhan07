"""Rewrite the "latest pushes" list in the README."""
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.error import HTTPError

import github

README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- latest:start -->", "<!-- latest:end -->"


def tidy(message):
    line = message.splitlines()[0].strip() if message.strip() else "No message"
    line = line if len(line) <= 80 else line[:79].rstrip() + "…"
    # Commit messages are plain text: stop them turning into markup, mentions or links.
    return re.sub(r"([\\`*_\[\]|~#])", r"\\\1", escape(line, quote=False)).replace("@", "@\u200b")


def newest(repo):
    """The last commit a person made; scheduled bots push too often to be news."""
    try:
        commits = github.call(f"repos/{repo['full_name']}/commits?per_page=50")
    except HTTPError:  # empty repository
        return None
    return next((c for c in commits if "[bot]" not in c["commit"]["author"]["name"]
                 and "[skip ci]" not in c["commit"]["message"]), None)


def main():
    rows, repos = [], github.repos()
    with ThreadPoolExecutor(6) as pool:
        found = list(pool.map(newest, repos))
    for r, commit in zip(repos, found):
        if not commit:
            continue
        when = datetime.fromisoformat(commit["commit"]["committer"]["date"].replace("Z", "+00:00"))
        rows.append((when, f"- **[{r['name']}]({r['html_url']})** {tidy(commit['commit']['message'])} "
                           f"<sub>{when.day} {when:%b %Y}</sub>"))
    rows.sort(key=lambda r: r[0], reverse=True)
    old = README.read_text(encoding="utf-8")
    block = START + "\n" + "\n".join(r[1] for r in rows[:5]) + "\n" + END
    new = re.sub(re.escape(START) + ".*?" + re.escape(END), lambda _: block, old, flags=re.S)
    README.write_text(new, encoding="utf-8", newline="\n")
    print(block)


if __name__ == "__main__":
    main()
