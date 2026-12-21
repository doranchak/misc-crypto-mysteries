"""Download Wayback snapshots listed in src/wayback/cdx_*.txt (status 200), one per
distinct URL path (query strings dropped), raw (id_) form, with polite pauses."""
import os, sys, time, subprocess, glob
D = sys.argv[1]
out = os.path.join(D, 'snap'); os.makedirs(out, exist_ok=True)
for cdx in sorted(glob.glob(os.path.join(D, 'cdx_*.txt'))):
    seen = {}
    for line in open(cdx):
        f = line.split()
        if len(f) < 7 or f[4] != '200': continue
        ts, url = f[1], f[2]
        path = url.split('?')[0]
        key = path.rstrip('/').split('/comments/')[1].replace('/', '_')
        if key not in seen or ts > seen[key][0]:
            seen[key] = (ts, url)
    for key, (ts, url) in sorted(seen.items()):
        fn = os.path.join(out, f'{key}_{ts}.html')
        if os.path.exists(fn) and os.path.getsize(fn) > 2000: continue
        for attempt in range(4):
            r = subprocess.run(['curl', '-s', '-L', '-m', '90', '-o', fn, f'https://web.archive.org/web/{ts}id_/{url}'])
            ok = os.path.exists(fn) and os.path.getsize(fn) > 2000 and b'Temporarily Offline' not in open(fn, 'rb').read()[:3000]
            if ok: break
            time.sleep(30)
        print(key, ts, os.path.getsize(fn) if os.path.exists(fn) else 0, 'ok' if ok else 'FAIL', flush=True)
        time.sleep(4)
print('SNAPDONE')
