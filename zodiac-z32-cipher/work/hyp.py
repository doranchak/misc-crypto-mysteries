"""Hypothesis battery: ways the Z32 key space could be reduced, each run on
  (a) the real Z32, and
  (b) planted ciphers built so the hypothesis is TRUE (Zodiac's own sentences), to
      measure whether that hypothesis could single out a message at all.
Writes results/hyp.json."""
import json, math, os, random, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zdata
from zdata import *

zdata.DICT = os.path.join(CACHE, 'dict2.txt')
zdata.W = 20.0
SA = dict(iters=200000, restarts=30, t0=25, t1=0.3, topk=30)
LATIN = set('CJ|OkAMfRTGXFDVHELPW')
NONLATIN = [g for g in dict.fromkeys(Z32) if g not in LATIN]   # 9 # [ 8 ? 6 j % z
READS_AS = {'|': 'I', 'k': 'K', 'f': 'F'}
LOOKALIKE = {'9': 'A', '8': 'A', '6': 'O', 'z': 'O', '?': 'O', 'j': 'T', '[': 'J'}
NPLANT = int(os.environ.get('NPLANT', '12'))


def shift_key(key, k, atbash=False):
    out = {}
    for s, l in key.items():
        x = ord(l) - 65
        if atbash:
            x = 25 - x
        out[s] = chr(65 + (x + k) % 26)
    return out


def key_bits(cipher, merge=(), allowed=None, distinct=0):
    cls, al = build_classes(cipher, merge, allowed)
    sizes = [26 if a == '*' else len(a) for a in al]
    if distinct:
        free = sum(1 for s in sizes if s > 1)
        return sum(math.log2(26 - i) for i in range(free))
    return sum(math.log2(s) for s in sizes)


# ---------------------------------------------------------------- hypotheses
# Each returns dict(kind, merge, allowed, distinct, variants)

def H(id, title, why, **kw):
    d = dict(id=id, title=title, why=why, merge=(), allowed=None, distinct=0, mode='sa', variants=None, plant='generic')
    d.update(kw)
    return d


def agreed():
    return {s: K408[s] for s in set(Z32) if s in K408 and s in K340 and K408[s] == K340[s]}


def hypotheses():
    g408 = [sorted(v) for v in groups(K408).values()]
    g340 = [sorted(v) for v in groups(K340).values()]
    hs = [
        H('H0', 'No reduction: free homophonic key', 'Baseline. 29 distinct glyphs in 32 positions, any glyph any letter.', plant='generic'),
        H('H1', 'Z408 key as published', 'Zodiac reused the key of his solved 1969 cipher. Unknown glyphs C, |, ɺ, Ω free.',
          allowed=K408, mode='exh', plant='key408'),
        H('H2', 'Z340 key (solved 2020)', 'Zodiac reused his most recent key (Nov 1969). Only ɺ and Ω free.',
          allowed=K340, mode='exh', plant='key340'),
        H('H3', 'Each glyph keeps its Z408 or its Z340 letter', 'A mixed key sheet: every glyph means what it meant in one of the two solved ciphers.',
          allowed={s: ''.join(sorted({K408.get(s), K340.get(s)} - {None})) for s in Z32 if s in K408 or s in K340}, plant='either'),
        H('H4', 'Z408 key with letters shifted (Caesar 0-25 or Atbash)', 'Same glyph groups as Z408, alphabet slid by a fixed amount.',
          variants=[('shift %d' % k, shift_key(K408, k)) for k in range(26)] + [('atbash+%d' % k, shift_key(K408, k, True)) for k in range(26)],
          mode='exh-var', plant='shift408'),
        H('H5', 'Z340 key with letters shifted (Caesar 0-25 or Atbash)', 'Same idea with the Z340 key.',
          variants=[('shift %d' % k, shift_key(K340, k)) for k in range(26)] + [('atbash+%d' % k, shift_key(K340, k, True)) for k in range(26)],
          mode='exh-var', plant='shift340'),
        H('H6', 'Z408 homophone groups, letters reassigned', 'Glyphs that were homophones in Z408 stay homophones, but each group gets a new letter (different groups, different letters).',
          merge=g408, distinct=1, plant='part408'),
        H('H7', 'Z340 homophone groups, letters reassigned', 'Same with the Z340 groups.', merge=g340, distinct=1, plant='part340'),
        H('H8', 'Homophone pairs shared by both keys', '■=◪, ꓘ=P and T=X are homophones in Z408 and Z340 alike; keep only those ties.',
          merge=[['#', '%'], ['k', 'P'], ['T', 'X']], plant='generic'),
        H('H9', '■ = ◪ (filled squares)', 'The only look-alike pair both solved keys treat as one letter (L in Z408, T in Z340).',
          merge=[['#', '%']], plant='generic'),
        H('H10', 'All filled glyphs are one letter (■ ▲ ◪)', 'The suggestion in the request: solid fill marks one letter.',
          merge=[['#', '8', '%']], plant='generic'),
        H('H11', 'Shape families: triangles, squares, circles', '△=▲, ■=◪, O=⊙=⊕=Ω.',
          merge=[['9', '8'], ['#', '%'], ['O', '6', 'z', '?']], plant='generic'),
        H('H12', 'Reversed letter = normal letter', 'ꟻ (reversed F) = F. ꓘ has no normal K in Z32.', merge=[['f', 'F']], plant='generic'),
        H('H13', 'Every non-letter glyph is the same letter', 'The 9 symbol types (△ ■ ɺ ▲ Ω ⊙ ʈ ◪ ⊕) all stand for one letter, e.g. E or a space.',
          merge=[NONLATIN], plant='generic'),
        H('H14', 'Non-letter glyphs are word spaces; letters = simple substitution',
          'Reading C | J| | Oꓘ | AMꟻ | ORTGX | FDV | HCEL | PW as 8 words of a one-to-one substitution.', mode='pattern', plant='pattern'),
        H('H15', 'Non-letter glyphs are nulls; letters = simple substitution', '22 letters, one-to-one key, no spaces.', mode='nulls', plant='nulls'),
        H('H16', 'Letters read as themselves (Caesar 0-25 / Atbash), symbols free',
          'C, J, A… mean themselves after a fixed shift (ꓘ=K, ꟻ=F, |=I); the 9 symbols are free.', mode='latin', plant='latin'),
        H('H17', 'Look-alike reading (△▲=A, ⊙⊕Ω=O, ʈ=T, ɺ=J), shifted', 'Every glyph is the letter it resembles, then one Caesar/Atbash shift; ■ ◪ free.',
          mode='lookalike', plant='latin'),
        H('H18', 'Only what both keys agree on', 'ꓘ=P=I and D=N (both keys agree), plus ■=◪ and T=X; rest free.',
          merge=[['#', '%'], ['k', 'P'], ['T', 'X']], allowed=agreed(), plant='generic'),
    ]
    return hs


# ---------------------------------------------------------------- solving

def solve(h, cipher=Z32, seed=1, override=None):
    """Returns list of candidates (dicts) for hypothesis h on `cipher` (glyph string or list)."""
    m, al, dist = h['merge'], h['allowed'], h['distinct']
    if override:
        m, al, dist = override.get('merge', m), override.get('allowed', al), override.get('distinct', dist)
    mode = h['mode']
    if mode == 'sa':
        return sa(cipher, m, al, seed=seed, distinct=dist, **SA)
    if mode == 'exh':
        return exh(cipher, m, al, topk=30)
    if mode == 'exh-var':
        var = override.get('variants') if override else h['variants']
        allc = []
        for name, key in var:
            for c in exh(cipher, (), key, topk=3):
                c['variant'] = name; allc.append(c)
        return sorted(allc, key=lambda x: -x['total'])[:30]
    if mode in ('latin', 'lookalike'):
        base = override['base'] if override else None
        allc = []
        for at in (0, 1):
            for k in range(26):
                alw = {}
                for i, gl in enumerate(cipher):
                    src = (base[i] if base else (READS_AS.get(gl, gl) if gl in LATIN else (LOOKALIKE.get(gl) if mode == 'lookalike' else None)))
                    if src:
                        x = ord(src) - 65
                        x = (25 - x) if at else x
                        alw[gl] = chr(65 + (x + k) % 26)
                r = sa(cipher, (), alw, seed=seed, iters=60000, restarts=8, t0=25, t1=0.3, topk=3)
                for c in r:
                    c['variant'] = ('atbash+' if at else 'shift ') + str(k); allc.append(c)
        return sorted(allc, key=lambda x: -x['total'])[:30]
    if mode == 'nulls':
        seq = [c for c in cipher if (c in LATIN) or (override and c != '_')] if not override else override['seq']
        return sa(seq, (), None, seed=seed, distinct=1, **SA)
    if mode == 'pattern':
        from pattern import solve_words
        words = override['words'] if override else latin_words(cipher)
        return solve_words(words)
    raise ValueError(mode)


def latin_words(cipher):
    words, cur = [], ''
    for c in cipher:
        if c in LATIN:
            cur += c
        elif cur:
            words.append(cur); cur = ''
    if cur:
        words.append(cur)
    return words


# ---------------------------------------------------------------- planted controls
WIN = None


def windows(n=32):
    global WIN
    if WIN is None:
        WIN = {}
    if n not in WIN:
        WIN[n] = zodiac_windows(n)
    return WIN[n]


def tok(i):
    return chr(0x2460 + i)   # glyph token for planted ciphers


def plant_generic(P, R, h):
    """Z32-like homophonic cipher of P that satisfies an analogue of h's merges:
    the same number of classes as Z32 under h, merges of the same sizes among equal letters."""
    cls_z, al_z = build_classes(Z32, h['merge'], h['allowed'])
    target = len(set(cls_z))
    sizes = sorted([len([g for g in grp if g in Z32]) for grp in h['merge']], reverse=True)
    cls = list(range(32))
    def letters_free():
        return {}
    merged = set()
    for m in sizes:
        if m < 2:
            continue
        by = defaultdict(list)
        for i, ch in enumerate(P):
            if i not in merged:
                by[ch].append(i)
        cand = [v for v in by.values() if len(v) >= m]
        if not cand:
            return None
        pos = R.sample(R.choice(cand), m)
        for p in pos[1:]:
            cls[p] = cls[pos[0]]
        merged.update(pos)
    # extra repeated glyphs until the class count matches
    guard = 0
    while len(set(cls)) > target and guard < 1000:
        guard += 1
        i, j = R.sample(range(32), 2)
        if P[i] == P[j] and cls[i] != cls[j]:
            a, b = cls[i], cls[j]
            cls = [a if c == b else c for c in cls]
    if len(set(cls)) != target:
        return None
    ids = {c: k for k, c in enumerate(dict.fromkeys(cls))}
    glyphs = [tok(ids[c]) for c in cls]
    allowed = None
    if h['allowed']:  # reveal as many letters as Z32 has fixed by the hypothesis
        nfix = sum(1 for a in al_z if a != '*' and len(a) == 1)
        allowed = {}
        for g in R.sample(sorted(set(glyphs)), nfix):
            allowed[g] = P[glyphs.index(g)]
    return glyphs, {'merge': (), 'allowed': allowed}


def plant_key(P, R, key, nnew):
    g = groups(key)
    if not all(ch in g for ch in P):
        return None
    used = Counter(); glyphs = []
    for ch in P:
        hs = sorted(g[ch]); s = hs[(used[ch] + R.randrange(len(hs))) % len(hs)] if used[ch] == 0 else hs[used[ch] % len(hs)]
        used[ch] += 1; glyphs.append(s)
    newg = R.sample(sorted(set(glyphs)), nnew)
    for i, s in enumerate(glyphs):
        if s in newg:
            glyphs[i] = tok(newg.index(s))
    return glyphs, {'allowed': {s: key[s] for s in glyphs if s in key}}


def plant_either(P, R):
    both = defaultdict(set)
    for s in set(K408) | set(K340):
        for key in (K408, K340):
            if s in key:
                both[key[s]].add(s)
    if not all(ch in both for ch in P):
        return None
    glyphs = [R.choice(sorted(both[ch])) for ch in P]
    al = {s: ''.join(sorted({K408.get(s), K340.get(s)} - {None})) for s in glyphs}
    newg = R.sample(sorted(set(glyphs)), 2)
    glyphs = [tok(newg.index(s)) if s in newg else s for s in glyphs]
    return glyphs, {'allowed': {s: al[s] for s in glyphs if s in al}}


def plant_shift(P, R, key, h):
    k = R.randrange(52)
    var = h['variants']
    name, sk = var[k]
    r = plant_key(P, R, sk, 2)
    if not r:
        return None
    glyphs, _ = r
    return glyphs, {'variants': var}


def plant_partition(P, R, key):
    g = groups(key)
    letters = sorted(set(P))
    keyl = sorted(g)
    if len(letters) > len(keyl):
        return None
    tgt = R.sample(keyl, len(letters))
    pi = dict(zip(letters, tgt))
    used = Counter(); glyphs = []
    for ch in P:
        hs = sorted(g[pi[ch]]); glyphs.append(hs[used[ch] % len(hs)]); used[ch] += 1
    merge = [sorted(v) for v in g.values()]
    newg = R.sample(sorted(set(glyphs)), 2)
    glyphs = [tok(newg.index(s)) if s in newg else s for s in glyphs]
    return glyphs, {'merge': merge}


def plant_nulls(R):
    P = R.choice(windows(22))
    perm = list(ALPHA); R.shuffle(perm)
    seq = [perm[ord(c) - 65] for c in P]
    return P, seq, {'seq': seq}


def plant_latin(P, R, h):
    # positions of letter glyphs in Z32 get their (shifted) plaintext letter revealed
    k = R.randrange(26); at = R.randrange(2)
    base = []
    for i, gl in enumerate(Z32):
        known = gl in LATIN or (h['mode'] == 'lookalike' and gl in LOOKALIKE)
        if known:
            x = ord(P[i]) - 65
            # the solver applies (atbash?) then +k to base, so store the inverse
            y = (x - k) % 26
            y = (25 - y) if at else y
            base.append(chr(65 + y))
        else:
            base.append(None)
    glyphs = [tok(i) if base[i] else tok(40 + i) for i in range(32)]
    return glyphs, {'base': base}


def run_plant(args):
    hid, seed = args
    h = {x['id']: x for x in hypotheses()}[hid]
    R = random.Random(seed * 7919 + int(hid[1:]))
    for _ in range(200):
        kind = h['plant']
        if kind == 'pattern':
            from pattern import plant_words, solve_words, words_score
            pw = plant_words(R)
            if not pw:
                continue
            P, words, truth_words = pw
            res = solve_words(words)
            truth = words_score(truth_words)
            if not res:
                return {'hid': hid, 'P': P, 'top': '', 'acc': 0.0, 'exact': False, 'spurious': False, 'nsol': 0, 'truth_score': truth}
            top = res[0]['pt']
            acc = sum(a == b for a, b in zip(top, P)) / len(P)
            return {'hid': hid, 'P': ' '.join(truth_words), 'top': res[0]['seg'], 'acc': acc, 'exact': top == P,
                    'truth_score': truth, 'top_score': res[0]['total'],
                    'spurious': top != P and res[0]['total'] >= truth - 1e-6, 'nsol': res[0].get('nsol', 0),
                    'nsol_capped': res[0].get('nsol_capped')}
        if kind == 'nulls':
            P, seq, ov = plant_nulls(R)
            res = solve(h, seq, seed=seed, override=ov)
        else:
            P = R.choice(windows())
            if kind == 'generic':
                r = plant_generic(P, R, h)
            elif kind == 'key408':
                r = plant_key(P, R, K408, 4)
            elif kind == 'key340':
                r = plant_key(P, R, K340, 2)
            elif kind == 'either':
                r = plant_either(P, R)
            elif kind == 'shift408':
                r = plant_shift(P, R, K408, h)
            elif kind == 'shift340':
                r = plant_shift(P, R, K340, h)
            elif kind == 'part408':
                r = plant_partition(P, R, K408)
            elif kind == 'part340':
                r = plant_partition(P, R, K340)
            elif kind == 'latin':
                r = plant_latin(P, R, h)
            else:
                raise ValueError(kind)
            if not r:
                continue
            glyphs, ov = r
            res = solve(h, glyphs, seed=seed, override=ov)
        if not res:
            continue
        top = res[0]['pt']
        truth = score([P])[0]['total']
        acc = sum(a == b for a, b in zip(top, P)) / len(P)
        return {'hid': hid, 'P': P, 'top': res[0]['seg'], 'acc': acc, 'exact': top == P,
                'truth_score': truth, 'top_score': res[0]['total'], 'spurious': top != P and res[0]['total'] >= truth - 1e-6}
    return {'hid': hid, 'P': None}


def run_z32(hid):
    h = {x['id']: x for x in hypotheses()}[hid]
    t = time.time()
    res = solve(h, Z32, seed=11)
    bits = None
    if h['mode'] in ('sa', 'exh'):
        bits = key_bits(Z32, h['merge'], h['allowed'], h['distinct'])
    return {'hid': hid, 'top': res[:30], 'bits': bits, 'secs': time.time() - t}


def main():
    hs = hypotheses()
    only = sys.argv[1:] or [h['id'] for h in hs]
    out = {}
    path = os.path.join(HERE, 'results', 'hyp.json')
    if os.path.exists(path):
        out = json.load(open(path))
    with Pool(16) as pool:
        zres = pool.map(run_z32, only)
        pres = pool.map(run_plant, [(hid, s) for hid in only for s in range(NPLANT)])
    real = sorted(x['total'] for x in score(random.Random(1).sample(windows(), 300)))
    out['_real_english'] = {'median': real[150], 'p10': real[30], 'p90': real[270]}
    for h in hs:
        if h['id'] not in only:
            continue
        z = [x for x in zres if x['hid'] == h['id']][0]
        pl = [x for x in pres if x['hid'] == h['id'] and x.get('P')]
        out[h['id']] = {
            'title': h['title'], 'why': h['why'], 'mode': h['mode'],
            'merge': [list(m) for m in h['merge']] if h['id'] not in ('H6', 'H7') else 'key groups',
            'bits': z['bits'], 'z32_top': z['top'], 'secs': z['secs'],
            'planted': pl,
            'planted_exact': sum(x['exact'] for x in pl) / max(1, len(pl)),
            'planted_acc': sum(x['acc'] for x in pl) / max(1, len(pl)),
            'planted_spurious': sum(bool(x.get('spurious')) for x in pl) / max(1, len(pl)),
        }
        o = out[h['id']]
        print(h['id'], h['title'], '| bits', None if o['bits'] is None else round(o['bits'], 1),
              '| planted exact %.2f acc %.2f spurious %.2f' % (o['planted_exact'], o['planted_acc'], o['planted_spurious']), flush=True)
        for c in o['z32_top'][:3]:
            print('     %.1f %s %s' % (c['total'], c['seg'], c.get('variant', '')))
    json.dump(out, open(path, 'w'), indent=1)


if __name__ == '__main__':
    main()
