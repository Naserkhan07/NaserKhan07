"""Check that every picture and file the README uses still loads. Prints the broken ones."""
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def loads(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (readme-image-check)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.headers.get_content_type().startswith("image/")
        except Exception:
            time.sleep(4 * (attempt + 1))
    return False


found = {unescape(u) for u in re.findall(r'(?:src|srcset)="([^"]+)"', (ROOT / "README.md").read_text(encoding="utf-8"))}
found = sorted(found)
with ThreadPoolExecutor(8) as pool:
    fine = list(pool.map(lambda u: loads(u) if u.startswith("http") else (ROOT / u).is_file(), found))
broken = [u for u, ok in zip(found, fine) if not ok]
print("\n".join(f"- `{u}`" for u in broken))
sys.exit(1 if broken else 0)
