# Fetch Wayback captures of r/codebreaking threads (list from CDX) and print the author of each.
import sys, re, subprocess, time, json, os
cdx, outdir, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(outdir, exist_ok=True)
b36 = lambda s: int(s, 36)
seen = {}
for line in open(cdx):
    parts = line.split()
    if len(parts) < 2: continue
    url, ts = parts[0], parts[1]
    m = re.search(r'/comments/([a-z0-9]+)/', url)
    if not m: continue
    pid = m.group(1)
    if not (b36(lo) <= b36(pid) <= b36(hi)): continue
    if '/comment/' in url: continue
    seen.setdefault(pid, (url, ts))
res = {}
for pid, (url, ts) in sorted(seen.items(), key=lambda kv: b36(kv[0])):
    fn = f"{outdir}/{pid}.html"
    if not os.path.exists(fn) or os.path.getsize(fn) < 2000:
        for attempt in range(4):
            subprocess.run(["curl", "-s", "-m", "90", "-o", fn, f"https://web.archive.org/web/{ts}id_/{url}"])
            s = open(fn, encoding='utf-8', errors='replace').read() if os.path.exists(fn) else ''
            if 'Temporarily Offline' in s or len(s) < 2000:
                time.sleep(20); continue
            break
        time.sleep(2)
    s = open(fn, encoding='utf-8', errors='replace').read() if os.path.exists(fn) else ''
    au = re.search(r'author="([^"]+)"', s) or re.search(r'data-author="([^"]+)"', s) or re.search(r'"author":"([^"]+)"', s)
    ct = re.search(r'created-timestamp="([^"]+)"', s)
    res[pid] = dict(url=url, ts=ts, author=au.group(1) if au else None, created=ct.group(1) if ct else None, size=len(s))
    print(pid, res[pid]['author'], res[pid]['created'], url.split('/')[-2][:50], flush=True)
json.dump(res, open(f"{outdir}/authors.json", "w"), indent=1)
