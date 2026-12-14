#!/usr/bin/env python3
"""Probe candidate imgur IDs with HEAD requests to i.imgur.com/<id>.png (<= 1 request/s).

Records HTTP status, redirect target (removed.png = deleted), Content-Length, Last-Modified
(imgur keeps the original upload time there) and ETag (= MD5 of the image bytes).

Candidate groups
  P  plaintext tail of line 7 ("KNVs" + digit): all 16 case patterns x digit {6, 7, 2}
     6 = digit shifted with the signed encipher step (+1 -> decrypt -1), 7 = digit left alone,
     2 = digit shifted by +25 mod 10 (naive "rot25" on digits)
  C  ciphertext tail "LOWt7" in all 16 case patterns (in case it was not meant to be shifted)
  G  numbers taken from the coordinates' decimal seconds (35.1414", 10.434"), base-62 encoded
  R  random 5-character IDs: control for how full imgur's 5-char namespace is
Usage: python3 -I imgur_probe.py <results_dir>
"""
import itertools, json, os, random, subprocess, sys, time

B62 = {
    'digits-lower-upper': '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ',
    'digits-upper-lower': '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz',
    'upper-lower-digits': 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789',
}


def b62(n, alpha):
    s = ''
    while n:
        n, r = divmod(n, 62)
        s = alpha[r] + s
    return s or alpha[0]


def case_variants(word):
    for mask in itertools.product([0, 1], repeat=len(word)):
        yield ''.join(c.upper() if m else c.lower() for c, m in zip(word, mask))


def candidates():
    out = []
    for d in '672':
        for v in case_variants('knvs'):
            out.append(('P', v + d, f'plaintext tail, digit {d}'))
    for v in case_variants('lowt'):
        out.append(('C', v + '7', 'ciphertext tail as written'))
    nums = {'351414': 351414, '1414': 1414, '10434': 10434, '434': 434,
            '35141410434': 35141410434, '4435141416': 4435141416, '1610434': 1610434,
            '443514141610434': 443514141610434}
    seen = set()
    for label, n in nums.items():
        for an, alpha in B62.items():
            s = b62(n, alpha)
            if len(s) in (5, 7) and s not in seen:
                seen.add(s)
                out.append(('G', s, f'base62({label}) {an}'))
    rnd = random.Random(20130118)
    a = B62['digits-lower-upper']
    for _ in range(40):
        out.append(('R', ''.join(rnd.choice(a) for _ in range(5)), 'random 5-char control'))
    return out


def head(idv):
    r = subprocess.run(['curl', '-sI', '--max-time', '20', f'https://i.imgur.com/{idv}.png'],
                       capture_output=True, text=True)
    h = {}
    status = None
    for line in r.stdout.splitlines():
        if line.startswith('HTTP/'):
            status = int(line.split()[1])
        elif ':' in line:
            k, v = line.split(':', 1)
            h[k.strip().lower()] = v.strip()
    return {'status': status, 'location': h.get('location'), 'length': h.get('content-length'),
            'last_modified': h.get('last-modified'), 'etag': (h.get('etag') or '').strip('"')}


def main():
    outdir = sys.argv[1]
    rows = []
    for grp, idv, why in candidates():
        res = head(idv)
        res.update({'group': grp, 'id': idv, 'why': why})
        res['exists'] = res['status'] == 200
        rows.append(res)
        print(grp, idv, res['status'], res['length'], res['last_modified'], (res['location'] or '')[-12:], flush=True)
        time.sleep(1.1)
    with open(os.path.join(outdir, 'imgur_probe.json'), 'w') as f:
        json.dump(rows, f, indent=1)
    for g in 'PCGR':
        sub = [r for r in rows if r['group'] == g]
        print(g, 'tested', len(sub), 'exist', sum(r['exists'] for r in sub))


if __name__ == '__main__':
    main()
