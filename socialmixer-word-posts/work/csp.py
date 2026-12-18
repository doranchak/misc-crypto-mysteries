"""Constraint propagation for the r/SocialMixer word code using OpenPGP ASCII armour structure.

Every armoured field is '-----BEGIN PGP MESSAGE-----\\nVersion: GnuPG v1\\n\\n' + base64 lines (64 chars + LF)
+ '=XXXX\\n' (CRC-24) + '-----END PGP MESSAGE-----\\n', then zero bytes up to a multiple of 3.
Each pair of words = 3 bytes (12 bits per word, big-endian).  Domains are 4096-bit boolean arrays.
"""
import sys, json, string, math
import numpy as np
sys.path.insert(0, 'work')
from smcode import *
from align import try_align

B64 = np.zeros(256, bool)
for ch in (string.ascii_uppercase + string.ascii_lowercase + string.digits + '+/').encode(): B64[ch] = True
B64EQ = B64.copy(); B64EQ[ord('=')] = True
def exact(b):
    s = np.zeros(256, bool); s[b] = True; return s

HDR1 = b'-----BEGIN PGP MESSAGE-----\nVersion: GnuPG v1\n\n'
HDR2 = b'-----BEGIN PGP MESSAGE-----\n\n'   # GnuPG 2.1+ (no Version line)
HDR = HDR1
FOOT = b'\n-----END PGP MESSAGE-----\n'

def layout(L, total_bytes, HDR=HDR1):
    """Return list of allowed-byte sets for an armoured field of plaintext length L, padded to total_bytes."""
    sets = [None] * total_bytes
    for i, ch in enumerate(HDR): sets[i] = exact(ch)
    body_bytes = L - len(HDR) - 6 - (len(FOOT) - 1)   # body incl. its final LF; CRC line '=XXXX\n'; footer w/o its leading LF
    # body_bytes = n + ceil(n/64)
    n = None
    for cand in range(body_bytes, 0, -1):
        if cand + math.ceil(cand / 64) == body_bytes: n = cand; break
    if n is None: return None
    p = len(HDR)
    for j in range(n):
        sets[p] = B64EQ if j >= n - 2 else B64; p += 1
        if (j + 1) % 64 == 0 or j == n - 1:
            sets[p] = exact(10); p += 1
    sets[p] = exact(ord('=')); p += 1
    for k in range(4): sets[p] = B64; p += 1
    sets[p] = exact(10); p += 1
    for ch in FOOT[1:]: sets[p] = exact(ch); p += 1
    assert p == L, (p, L)
    while p < total_bytes: sets[p] = exact(0); p += 1
    return sets

def find_L(f, val):
    inv = {v: w for w, v in val.items()}
    best = None
    for off in range(len(f) * 3 - 2 * len(FOOT) - 6, len(f) * 3 - 2 * len(FOOT) + 1):
        ag, cf, new = try_align(f, val, inv, FOOT, off)
        if cf == 0 and (best is None or ag > best[0]): best = (ag, off)
    if best is None or best[0] < 3: return None
    return (best[1] + 2 * len(FOOT)) // 2

def main(posts_path, val_path, out_path, struct_e=None):
    msgs = load_messages(posts_path)
    val = json.load(open(val_path))
    fields = []
    for m in msgs:
        for f in m['fields']:
            if f[:4] == ['fais', 'Haye', 'fais', 'hemm']:
                L = find_L(f, val)
                if L is None: continue
                tb = len(f) * 3 // 2
                nib = decode_field(f, val)
                hdr = HDR2 if nib[56:58] == '0a' else HDR1
                sets = layout(L, tb, hdr)
                if sets is None or len(f) % 2: continue
                bad = [p for p in range(tb) if '?' not in nib[2*p:2*p+2] and not sets[p][int(nib[2*p:2*p+2], 16)]]
                if bad: print('skip (conflict)', m['post'], bad[:5]); continue
                fields.append((f, sets))
    print('armoured fields with layout:', len(fields))
    vocab = sorted({w for f, s in fields for w in f} | set(val))
    idx = {w: i for i, w in enumerate(vocab)}
    D = np.ones((len(vocab), 4096), bool)
    for w, v in val.items():
        D[idx[w]] = False; D[idx[w], v] = True
    if struct_e is not None:
        # structural prior: value = alphabetical rank (key lower, swapcase) + block offset + 26*e, |e| <= struct_e
        srt = json.load(open('results/main_table_sorted.json')); rk = {w: i for i, w in enumerate(srt)}
        E = int(struct_e)
        for w, i in idx.items():
            if w not in rk: continue
            r0 = rk[w]; off = 1664 if r0 < 1664 else (-1664 if r0 < 3328 else 0)
            m = np.zeros(4096, bool)
            for e in range(-E, E + 1):
                v = r0 + off + 26 * e
                if 0 <= v < 4096: m[v] = True
            D[i] &= m
    vals = np.arange(4096)
    hi8 = vals >> 4; lo4 = vals & 15; hi4 = vals >> 8; lo8 = vals & 255
    # precompute pair index arrays
    occ = []  # (iA, iB, S0, S1, S2)
    for f, sets in fields:
        for g in range(len(f) // 2):
            a, b = f[2 * g], f[2 * g + 1]
            occ.append((idx[a], idx[b], sets[3 * g], sets[3 * g + 1], sets[3 * g + 2]))
    print('pair occurrences', len(occ))
    for it in range(50):
        before = D.sum()
        for ia, ib, S0, S1, S2 in occ:
            # allowed hi-nibble combos for middle byte: M[x, h] = S1[x<<4|h]
            M = S1.reshape(16, 16)
            hb = np.zeros(16, bool); hb[np.unique(hi4[D[ib]])] = True
            la = np.zeros(16, bool); la[np.unique(lo4[D[ia]])] = True
            okA_lo = (M & hb[None, :]).any(1)          # x allowed if some h in hb
            okB_hi = (M & la[:, None]).any(0)
            D[ia] &= S0[hi8] & okA_lo[lo4]
            D[ib] &= S2[lo8] & okB_hi[hi4]
        # all-different on singletons
        single = D.sum(1) == 1
        sv = D[single].argmax(1)
        taken = np.zeros(4096, int); np.add.at(taken, sv, 1)
        for i in np.where(~single)[0]:
            D[i] &= taken == 0
        after = D.sum()
        print('iter', it, 'domain total', after, 'singletons', single.sum(), 'empty', (D.sum(1) == 0).sum())
        if after == before: break
    res = {}
    for w, i in idx.items():
        s = D[i].sum()
        if s == 1: res[w] = int(D[i].argmax())
    json.dump(res, open(out_path, 'w'), indent=0, sort_keys=True)
    sizes = np.bincount(np.minimum(D.sum(1), 20))
    print('domain size histogram (cap 20):', list(sizes))
    np.save(out_path.replace('.json', '_domains.npy'), D); json.dump(vocab, open(out_path.replace('.json', '_vocab.json'), 'w'))

if __name__ == '__main__':
    main(*sys.argv[1:5])
