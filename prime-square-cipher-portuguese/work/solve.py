"""Mr_felix99 'original mathematical cipher' (r/codes 1yq1pz7) - full verification.

f(n) = p_n + (2n-1) - floor(sqrt(2n-1))^2    (p_n = n-th prime, p_1 = 2)
character index i: A..Z = 1..26, 0..9 = 27..36; with key k the character is sent as f(i+k)
word separators: perfect squares 1,4,9,16,... in order, skipping any square that is one of the
36 character values of the current key's table.
"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, '..', 'results')
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'

def primes(n):
    ps, c = [], 2
    while len(ps) < n:
        if all(c % p for p in ps if p * p <= c):
            ps.append(c)
        c += 1
    return ps
P = primes(400)

def resid(m):            # m minus the largest perfect square <= m
    r = math.isqrt(m)
    return m - r * r

def f(n):
    return P[n - 1] + resid(2 * n - 1)

def table(k):
    return {ch: f(i + 1 + k) for i, ch in enumerate(ALPHA)}

def separators(k, count):
    vals = set(table(k).values())
    out, j = [], 1
    while len(out) < count:
        if j * j not in vals:
            out.append(j * j)
        j += 1
    return out

def encode(text, k):
    words = text.split()
    t = table(k)
    seps = separators(k, max(0, len(words) - 1))
    out = []
    for w_i, w in enumerate(words):
        if w_i:
            out.append(seps[w_i - 1])
        out += [t[c] for c in w]
    return out

def decode(nums, k):
    """Return (text, rows) or (None, reason)."""
    t = table(k)
    inv = {v: c for c, v in t.items()}
    if len(inv) != 36:
        return None, 'table not injective'
    seps = separators(k, 200)
    s_i, words, cur, rows = 0, [], '', []
    for pos, v in enumerate(nums):
        if v in inv:
            c = inv[v]; i = ALPHA.index(c) + 1
            n = i + k
            cur += c
            rows.append(dict(pos=pos + 1, value=v, kind='digit' if c.isdigit() else 'letter', char=c,
                             index=i, n=n, p_n=P[n - 1], m=2 * n - 1, sq=math.isqrt(2 * n - 1) ** 2,
                             resid=resid(2 * n - 1)))
        elif v == seps[s_i]:
            words.append(cur); cur = ''
            rows.append(dict(pos=pos + 1, value=v, kind='separator', char=' ', sep_no=s_i + 1,
                             root=math.isqrt(v), skipped=[j * j for j in range(1, math.isqrt(v)) if j * j in inv]))
            s_i += 1
        else:
            return None, f'token {pos+1} value {v} is neither a key-{k} character nor separator #{s_i+1} ({seps[s_i]})'
    words.append(cur)
    return ' '.join(words), rows

MSGS = {
 1: "51 1 21 2 74 51 4 5 11 5 11 78 9 74 51 10 51 16 51 49 44 11 24 74 11 64 10 2 81 6 2 68 2 121 25 51 32 11 144 10 11 169 41 2 45 25 2",
 2: "2 1 71 2 59 51 68 2 4 2 103 78 44 9 59 78 44 51 78 16 51 49 41 78 71 51 64 11 81 2 6 25 51 78 121 78 41 144 74 11 68 51 78 71 51 169 11 68 6 51 45 10 24 10 51",
 3: "71 1 25 67 15 71 67 92 78 71 4 86 25 15 78 25 92 71 9 86 25 78 10 16 67 10 49 25 86 92 10 15 10 71 64 15 25 67 92 78 10 51 81 10 86 121 145 145 144 36 71 78 10 86",
 4: "25 1 32 51 25 117 44 4 41 59 78 25 68 9 44 103 107 25 16 45 113 25 97 36 25 36 25 49 78 86 64 32 86 41 97 44 81 78 113 74 44 97 86 121 179 174 195",
}
# plaintexts as posted by u/Remarkable_Call3360 (split into the four sentences)
CLAIMED = {
 1: "O GATO BEBEU TODO O LEITE DA CASA HOJE DE MANHA",
 2: "A RAPOSA AZUL PULOU O MURO E ACHOU UM TESOURO ESCONDIDO",
 3: "O ENCONTRO SECRETO SERA NA ESTACAO CENTRAL AS 22 HORAS",
 4: "A CHAVE FINAL ESTA GUARDADA NO COFRE NUMERO 749",
}

def main():
    out = {'formula': 'f(n) = p_n + (2n-1) - floor(sqrt(2n-1))^2', 'alphabet': ALPHA, 'messages': {}}
    # 1. key recovery from ciphertext alone: which keys 0..60 give a clean parse?
    for m, s in MSGS.items():
        nums = list(map(int, s.split()))
        ok = []
        for k in range(0, 61):
            txt, rows = decode(nums, k)
            if txt is not None:
                ok.append((k, txt, rows))
        # every structurally consistent key is a Caesar shift of the same reading (the key only
        # slides the 36-value window along f); the right one is the one that reads as Portuguese
        print(f'Message {m}: keys giving a clean parse: ' + '; '.join(f'k={o[0]}: {o[1]}' for o in ok))
        good = [o for o in ok if o[1] == CLAIMED[m]]
        assert len(good) == 1
        k, txt, rows = good[0]
        enc = encode(CLAIMED[m], k)
        exact = enc == nums
        print(f'   -> {len(nums)} tokens, key k={k}; decode = {txt}')
        print(f'   matches claimed plaintext: {txt == CLAIMED[m]}; re-encode reproduces OP numbers exactly: {exact}')
        seps = [r['value'] for r in rows if r['kind'] == 'separator']
        print(f'   separators: {seps}; squares skipped as collisions: '
              f'{sorted(set(j*j for j in range(1, 15)) & set(table(k).values()))}')
        out['messages'][m] = dict(key=k, consistent_keys=[(o[0], o[1]) for o in ok], ciphertext=nums, plaintext=txt, claimed=CLAIMED[m],
                                  plaintext_matches=txt == CLAIMED[m], reencode_exact=exact,
                                  separators=seps, tokens=rows)
    # 2. tables
    out['f'] = [dict(n=n, p_n=P[n - 1], m=2 * n - 1, sq=math.isqrt(2 * n - 1) ** 2, resid=resid(2 * n - 1), f=f(n))
                for n in range(1, 61)]
    out['tables'] = {k: table(k) for k in (0, 3, 7)}
    # 3. injectivity / collision checks
    bad = [k for k in range(0, 200) if len(set(table(k).values())) != 36]
    print('keys 0..199 with a non-injective 36-char table:', bad)
    img = set(f(n) for n in range(1, 300))
    sq_in_image = [j * j for j in range(1, 40) if j * j in img]
    print('perfect squares (<1600) that are values of f for some n:', sq_in_image)
    # alternative collision rules for the separator progression
    alt = {}
    for m in MSGS:
        k = out['messages'][m]['key']
        used = set(table(k)[c] for c in CLAIMED[m].replace(' ', ''))
        nw = len(CLAIMED[m].split()) - 1
        def seps_with(vals):
            o, j = [], 1
            while len(o) < nw:
                if j * j not in vals: o.append(j * j)
                j += 1
            return o
        alt[m] = dict(full_table=seps_with(set(table(k).values())) == out['messages'][m]['separators'],
                      global_image=seps_with(img) == out['messages'][m]['separators'],
                      used_chars_only=seps_with(used) == out['messages'][m]['separators'],
                      no_skip=seps_with(set()) == out['messages'][m]['separators'])
    print('collision-rule check (does rule reproduce the separators?):', alt)
    out['collision_rule_check'] = alt
    out['noninjective_keys_0_199'] = bad
    out['squares_in_image_of_f'] = sq_in_image
    json.dump(out, open(os.path.join(RES, 'results.json'), 'w'), indent=1)
    print('combined plaintext:', ', '.join(o['plaintext'] for o in out['messages'].values()))

if __name__ == '__main__':
    main()
