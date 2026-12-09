"""Map (year, card number) -> front-scan URL from the sportscardchecklist.com
pages (2006-2011), and download chosen fronts into media/fronts/."""
import re, sys, json, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
SRC = HERE / "source" / "checklists"

def index(year):
    s = (SRC / f"scc{year}.html").read_text(encoding="utf-8", errors="replace")
    parts = re.split(r'<h5 class="h4">', s)[1:]
    out = {}
    for p in parts:
        m = re.search(r'</a>\s*#(\d+)\s+([^<]*)</h5>', p)
        if not m:
            continue
        n = int(m.group(1))
        img = re.search(r'src="(https://stock-photos\.gletech\.com/[^"]*front[^"]*)"', p)
        if n not in out:
            out[n] = (m.group(2).strip(), img.group(1) if img else None)
    return out

if __name__ == "__main__":
    want = [tuple(map(int, a.split(":"))) for a in sys.argv[1:]]
    dest = HERE / "media" / "fronts"; dest.mkdir(parents=True, exist_ok=True)
    cache = {}
    for y, n in want:
        if y not in cache:
            cache[y] = index(y)
        name, url = cache[y].get(n, (None, None))
        if not url:
            print(y, n, name, "NO IMAGE"); continue
        big = url.replace("front_thumb_", "front_")
        f = dest / f"{y}-{n:03d}.jpg"
        for u in (big, url):
            r = subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "-o", str(f), "-w", "%{http_code}", u], capture_output=True, text=True)
            if r.stdout == "200" and f.stat().st_size > 2000:
                break
        print(y, n, name, r.stdout, f.stat().st_size, u)
