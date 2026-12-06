"""Step 3: keyed letter-cipher families, word breaks kept. For every family:
  scroll best score  vs  same search on 100 English-like gibberish nulls (same word lengths)
  plus planted controls: real English (12 words) enciphered with a random key of the family.
Score = word-aware char 5-gram log-prob per char; dictionary coverage is reported for the best."""
import sys, json, random, itertools, time, math
sys.path.insert(0, '.')
from common import *
import numpy as np

lm = CharLM(); LP = lm.lp; V = 27
corpus = load_corpus(); words60 = load_words(60000); ws = wordset()
rnd = random.Random(5)

def to_ids(words):            # letters 0..25, with word-start flags
    return np.array([A.index(c) for c in ''.join(words)]), [len(w) for w in words]

def score_batch(P, lens):
    """P: (n, L) plaintext letters 0..25. Returns per-char LM score for each row."""
    n, L = P.shape
    # insert spaces: build (n, L + nwords + 4 + ...) id array with 0 = space, letters 1..26
    cols = [np.zeros((n, 4), dtype=np.int64)]
    i = 0
    for k, l in enumerate(lens):
        cols.append(P[:, i:i + l] + 1); i += l
        cols.append(np.zeros((n, 1), dtype=np.int64))
    a = np.concatenate(cols, axis=1)
    idx = (((a[:, :-4] * V + a[:, 1:-3]) * V + a[:, 2:-2]) * V + a[:, 3:-1]) * V + a[:, 4:]
    return LP[idx].sum(axis=1) / (L + len(lens))

def words_of(row, lens):
    s = ''.join(A[x] for x in row); out = []; i = 0
    for l in lens: out.append(s[i:i + l]); i += l
    return out

# ---------- family generators: each returns (P matrix, labels) for a given ciphertext ----------
def fam_affine(c, lens):
    rows, labs = [], []
    for a in (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25):
        ai = pow(a, -1, 26)
        for b in range(26):
            if a == 1 and b == 0: continue
            rows.append((ai * (c - b)) % 26); labs.append(f'affine a={a} b={b}')
    rows.append(25 - c); labs.append('atbash')
    return np.array(rows), labs

def reverse_words(c, lens):
    out, i = [], 0
    for l in lens: out.append(c[i:i + l][::-1]); i += l
    return np.concatenate(out)
def fam_reversals(c, lens):
    rows, labs, L2 = [], [], []
    rw = reverse_words(c, lens)
    rt = c[::-1]
    for name, base, ll in (('each word reversed', rw, lens), ('whole text reversed', rt, lens[::-1])):
        for b in range(26):
            rows.append((base - b) % 26); labs.append(f'{name}, Caesar -{b}'); L2.append(ll)
    return rows, labs, L2

VOW5 = 'AEIOU'; VOW6 = 'AEIOUY'
def fam_vcshift(c, lens):
    rows, labs = [], []
    for vow in (VOW5, VOW6):
        con = [x for x in A if x not in vow]
        for i in range(len(vow)):
            for j in range(len(con)):
                if i == 0 and j == 0: continue
                m = {}
                for k, v in enumerate(vow): m[v] = vow[(k - i) % len(vow)]
                for k, v in enumerate(con): m[v] = con[(k - j) % len(con)]
                rows.append(np.array([A.index(m[A[x]]) for x in c])); labs.append(f'vowels({vow}) -{i}, consonants -{j}')
    return np.array(rows), labs

KB = {
 'qwerty': ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM'],
 'dvorak': ["',.PYFGCRL", 'AOEUIDHTNS', ';QJKXBMWVZ'],
 'azerty': ['AZERTYUIOP', 'QSDFGHJKLM', 'WXCVBN'],
 'qwertz': ['QWERTZUIOP', 'ASDFGHJKL', 'YXCVBNM'],
 'colemak': ['QWFPGJLUY', 'ARSTDHNEIO', 'ZXCVBKM'],
}
def kbmap(src, dst):
    m = {}
    for rs, rd in zip(KB[src], KB[dst] if dst != 'qwerty_pad' else KB['qwerty']):
        for a, b in zip(rs, rd):
            if a in A and b in A: m[a] = b
    return m
def fam_keyboard(c, lens):
    rows, labs = [], []
    for s, d in itertools.permutations(KB, 2):
        m = kbmap(s, d)   # typed on layout s, read as layout d  (key position preserved)
        rows.append(np.array([A.index(m.get(A[x], A[x])) for x in c])); labs.append(f'keyboard {s}->{d}')
    q = KB['qwerty']
    for name, dr, dc in (('left', 0, -1), ('right', 0, 1), ('up', -1, 0), ('down', 1, 0)):
        m = {}
        for r, row in enumerate(q):
            for k, ch in enumerate(row):
                r2, k2 = r + dr, k + dc
                if 0 <= r2 < 3 and 0 <= k2 < len(q[r2]): m[ch] = q[r2][k2]
        rows.append(np.array([A.index(m.get(A[x], A[x])) for x in c])); labs.append(f'qwerty shift {name}')
    return np.array(rows), labs

# game vocabulary for keys
GAME = ('GOR SAR KU ROS DAIN NETA RA LO UM ON EE PAL MON YA VI OH FUL DES ZO VEN EW KATH IR BRO '
        'CHAOS LORDCHAOS FULYA VEXIRK CORBUM GRYNIX AQUANTANA ONYX MAGNIFIER COIN COINS GORCOIN '
        'DUNGEON MASTER DUNGEONMASTER CHAOSSTRIKESBACK STRIKES BACK FTL HOLDER WAYNE NANCY DOUG BELL '
        'ANDY JAROS DENNIS WALKER MIKE NEWTON BRUCE WEBSTER THERON LIBRASULUS GOTHMOG FIRESTAFF '
        'DANGER DANGERTHUSREVEALSITSFACE REVEAL FACE SCROLL ORACLE HINT KEY SECRET MONGOR DRAGON '
        'VEXIRKCULT RETELLE SOFTWAREHEAVEN OASIS ATARI AMIGA HALK GONZO MAGICMAP OHGORKU').split()

def vig_keys():
    keys = set(GAME)
    for w, c in words60:
        if 2 <= len(w) <= 12: keys.add(w)
    return sorted(k for k in keys if set(k) != {'A'})

def shifts_for(key, L, per_word=None):
    k = [A.index(x) for x in key]
    if per_word:
        out = []
        for l in per_word: out += [k[i % len(k)] for i in range(l)]
        return out
    return [k[i % len(k)] for i in range(L)]

def fam_vig(c, lens, keys, per_word=False):
    L = len(c)
    S = np.array([shifts_for(k, L, lens if per_word else None) for k in keys])
    rows, labs = [], []
    out = []
    for mode in ('vigenere', 'beaufort', 'variant'):
        if mode == 'vigenere': P = (c[None] - S) % 26
        elif mode == 'beaufort': P = (S - c[None]) % 26
        else: P = (c[None] + S) % 26
        out.append((P, [f'{mode}{" per-word" if per_word else ""} key={k}' for k in keys]))
    return out

def running_texts():
    import json as _j
    t = [x['text'] for x in _j.load(open('csb_texts.json'))
         if x['offset'] not in (15062, 14960, 15226)]   # skip the scroll, champion stats, ASCII map
    texts = {'Gor coin: DANGER THUS REVEALS ITS FACE': 'DANGERTHUSREVEALSITSFACE' * 3,
             'Gor coin both sides: GOR DANGER THUS REVEALS ITS FACE': 'GORDANGERTHUSREVEALSITSFACE' * 3,
             'CSB dungeon texts (concatenated)': re.sub('[^A-Z]', '', ' '.join(t))}
    return texts
def fam_running(c, lens):
    out = []
    for name, src in running_texts().items():
        src = [A.index(x) for x in src]; L = len(c)
        S = np.array([src[o:o + L] for o in range(0, len(src) - L + 1)])
        for mode in ('vigenere', 'beaufort', 'variant'):
            P = (c[None] - S) % 26 if mode == 'vigenere' else ((S - c[None]) % 26 if mode == 'beaufort' else (c[None] + S) % 26)
            out.append((P, [f'running key {mode} [{name}] offset {o}' for o in range(len(S))]))
    return out

def fam_autokey(c, keys):
    out = []
    for mode in ('vigenere', 'beaufort'):
        rows = []
        for k in keys:
            kk = [A.index(x) for x in k]; p = []
            for i, x in enumerate(c):
                s = kk[i] if i < len(kk) else p[i - len(kk)]
                p.append((x - s) % 26 if mode == 'vigenere' else (s - x) % 26)
            rows.append(p)
        out.append((np.array(rows), [f'autokey {mode} primer={k}' for k in keys]))
    return out

FAMILIES = ['Caesar / affine / Atbash', 'Reversals (+ Caesar)', 'Vowel-ring / consonant-ring shifts',
            'Keyboard layout swaps / shifts', 'Vigenere/Beaufort, dictionary + game keys',
            'Same, key restarting each word', 'Running key (Gor coin, game texts)', 'Autokey, dictionary + game primers']

def gen(fam, c, lens, keys, akeys):
    """yield (P, labels, lens) batches for a family"""
    if fam == FAMILIES[0]:
        P, l = fam_affine(c, lens); yield P, l, lens
    elif fam == FAMILIES[1]:
        rows, labs, L2 = fam_reversals(c, lens)
        for r, l, ll in zip(rows, labs, L2): yield np.array([r]), [l], ll
    elif fam == FAMILIES[2]:
        P, l = fam_vcshift(c, lens); yield P, l, lens
    elif fam == FAMILIES[3]:
        P, l = fam_keyboard(c, lens); yield P, l, lens
    elif fam == FAMILIES[4]:
        for P, l in fam_vig(c, lens, keys): yield P, l, lens
    elif fam == FAMILIES[5]:
        for P, l in fam_vig(c, lens, keys, per_word=True): yield P, l, lens
    elif fam == FAMILIES[6]:
        for P, l in fam_running(c, lens): yield P, l, lens
    elif fam == FAMILIES[7]:
        for P, l in fam_autokey(c, akeys): yield P, l, lens

def best_of(fam, words, keys, akeys):
    c, lens = to_ids(words); best = None
    for P, labs, ll in gen(fam, c, lens, keys, akeys):
        sc = score_batch(P, ll); j = int(np.argmax(sc))
        if best is None or sc[j] > best[0]:
            best = (float(sc[j]), labs[j], words_of(P[j], ll))
    return best

# ---- planted controls: encipher English with a random member of the family ----
def encipher(fam, words, keys, akeys, rnd):
    c, lens = to_ids(words)
    if fam == FAMILIES[0]:
        a = rnd.choice((3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25)); b = rnd.randrange(26)
        return words_of((a * c + b) % 26, lens)
    if fam == FAMILIES[1]:
        b = rnd.randrange(26)
        if rnd.random() < .5: return words_of((reverse_words(c, lens) + b) % 26, lens)
        return words_of((c[::-1] + b) % 26, lens[::-1])
    if fam == FAMILIES[2]:
        vow = rnd.choice((VOW5, VOW6)); con = [x for x in A if x not in vow]
        i, j = rnd.randrange(len(vow)), rnd.randrange(len(con)); m = {}
        for k, v in enumerate(vow): m[v] = vow[(k + i) % len(vow)]
        for k, v in enumerate(con): m[v] = con[(k + j) % len(con)]
        return [''.join(m[x] for x in w) for w in words]
    if fam == FAMILIES[3]:
        s_, d_ = rnd.sample(list(KB), 2); m = kbmap(d_, s_)
        return [''.join(m.get(x, x) for x in w) for w in words]
    if fam in (FAMILIES[4], FAMILIES[5]):
        k = rnd.choice(keys); S = np.array(shifts_for(k, len(c), lens if fam == FAMILIES[5] else None))
        mode = rnd.choice(('vigenere', 'beaufort', 'variant'))
        C = (c + S) % 26 if mode == 'vigenere' else ((S - c) % 26 if mode == 'beaufort' else (c - S) % 26)
        return words_of(C, lens)
    if fam == FAMILIES[6]:
        src = rnd.choice(list(running_texts().values())); o = rnd.randrange(len(src) - len(c))
        S = np.array([A.index(x) for x in src[o:o + len(c)]]); return words_of((c + S) % 26, lens)
    if fam == FAMILIES[7]:
        k = [A.index(x) for x in rnd.choice(akeys)]; C = []
        for i, x in enumerate(c):
            sft = k[i] if i < len(k) else c[i - len(k)]; C.append((x + sft) % 26)
        return words_of(np.array(C), lens)

def shuffled(words, rnd):
    t = list(''.join(words)); rnd.shuffle(t); out = []; i = 0
    for w in words: out.append(''.join(t[i:i + len(w)])); i += len(w)
    return out

if __name__ == '__main__':
    t0 = time.time()
    keys = vig_keys(); akeys = [k for k in keys if len(k) <= 8][:20000] + [k for k in GAME if k not in keys]
    NN = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    NC = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    gib = Gibberish(seed=21); eng = english_samples(corpus, NC * len(FAMILIES), seed=9)
    nulls_g = [gib.text() for _ in range(NN)]; nulls_s = [shuffled(CT_WORDS, rnd) for _ in range(NN)]
    out = {'n_null': NN, 'n_control': NC, 'families': {}}
    for fi, fam in enumerate(FAMILIES):
        s, lab, w = best_of(fam, CT_WORDS, keys, akeys)
        g = np.array([best_of(fam, x, keys, akeys)[0] for x in nulls_g])
        sh = np.array([best_of(fam, x, keys, akeys)[0] for x in nulls_s])
        ok, csc = 0, []
        for k in range(NC):
            pt = eng[fi * NC + k]; ct = encipher(fam, pt, keys, akeys, rnd)
            b = best_of(fam, ct, keys, akeys); csc.append(b[0]); ok += (b[2] == pt)
        out['families'][fam] = dict(best=s, label=lab, cover=dict_cover(w, ws),
            gib_mean=float(g.mean()), gib_sd=float(g.std()), gib_max=float(g.max()),
            shuf_mean=float(sh.mean()), shuf_sd=float(sh.std()), shuf_max=float(sh.max()),
            ctrl_solved=ok, ctrl_n=NC, ctrl_score_mean=float(np.mean(csc)), ctrl_score_min=float(np.min(csc)))
        print(f'{fam:43s} scroll best {s:.3f} (cover {dict_cover(w, ws):.2f}) | gibberish-null max {g.max():.3f} | '
              f'shuffled-null max {sh.max():.3f} | controls solved {ok}/{NC}, score {np.mean(csc):.2f} (min {np.min(csc):.2f})'
              f' | {time.time() - t0:.0f}s', flush=True)
    json.dump(out, open('out_keyfamilies.json', 'w'), indent=1)
