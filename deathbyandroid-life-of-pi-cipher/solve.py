#!/usr/bin/env python3
"""
Solver / verifier for r/codes 18pzruq, "A new cipher I made based on the last. Can you decode it?"
by u/deathbyandroid (2023-12-24).

Recovered pipeline (encryption order):
  1. lowercase, delete line breaks (paragraphs run together: 'water."I' -> 'water."i')
  2. collapse doubled letters: re.sub(r'(.)\\1', r'\\1')  (one pass, so 'eeeeee' -> 'eee')
  3. split on spaces; a token already present as a SUBSTRING of the output so far becomes
     "[offset of its first occurrence]" (offset counted in that output, with earlier
     [n] markers in place); new tokens stay literal
  4. literal tokens only: replace the digraphs below with numbers (greedy, left to right);
     sh and ea both become 4
  5. literal tokens only: substitute letters through a 26 -> 52-value hash, printed as a..z for 0-25 and
     (a)..(z) for 26-51 ("flatten")

The plaintext is a copyrighted novel passage (Yann Martel, Life of Pi, ch. 37), so this
script prints statistics only. Use --show to print the decryption on your own terminal.
"""
import json, re, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
CT = open(os.path.join(HERE, 'work', 'ciphertext.txt')).read().strip()

# ---- layer 5 key: plaintext letter -> cipher symbol ----------------------------------
ENC = {'a': 'a', 'b': 'n', 'c': 'c', 'd': '(a)', 'e': 'g', 'f': 'h', 'g': '(h)', 'h': 'l',
       'i': 'i', 'j': 'j', 'k': 'm', 'l': '(c)', 'm': '(d)', 'n': '(g)', 'o': 'o', 'p': 'v',
       'q': 'w', 'r': 'r', 's': '(n)', 't': 't', 'u': 'u', 'v': 'd', 'w': 's', 'x': 'x',
       'y': 'k', 'z': 'z'}
DEC = {v: k for k, v in ENC.items()}
# ---- layer 4: digraph codes (4 is shared by sh and ea) --------------------------------
DIGRAPHS = [('th', '0'), ('ch', '1'), ('ck', '3'), ('sh', '4'), ('ea', '4'), ('wh', '5'),
            ('ay', '8'), ('ai', '11'), ('ue', '12'), ('ie', '15'), ('oa', '16'), ('ee', '17')]
DG_DEC = {}
for d, c in DIGRAPHS:
    DG_DEC.setdefault(c, []).append(d)

# ---- layer 3 references: [n] -> shortest token that starts at n (doubles collapsed) ---
REF = {0: 'the', 1: 'he', 6: 'i', 10: 'a', 15: 'it', 18: 'made', 28: 'so', 45: 'on', 54: 'me',
       68: 'thing', 70: 'in', 82: 'at', 89: 'surface', 97: 'and', 109: 'is', 116: 'every',
       127: 'was', 135: 'am', 146: 'se', 161: 'my', 164: 'hear', 171: 'from', 180: 'life',
       181: 'if', 216: 'water', 232: 'richard', 235: 'hard', 240: 'parker,', 254: 'that',
       259: 'you', 264: "it's", 280: 'to', 297: 'this', 298: 'his', 307: 'would',
       325: 'parker?', 437: 'of', 477: 'vishnu,', 505: 'you,', 524: 'do', 530: 'give',
       535: 'up', 605: 'treee!', 688: 'not', 713: 'had', 729: 'loked', 763: 'swiming',
       845: 'hel', 868: 'can', 886: 'what', 891: 'has', 913: 'tel', 984: "i'm", 988: 'stil',
       1100: 'are', 1312: 'me,', 1359: "can't", 1420: 'any', 1479: 'such', 1662: 'we',
       1695: 'kep', 1878: 'kick!', 2248: 'reason', 2290: 'than', 2372: 'why'}
# references whose token differs between occurrences (same start offset, different length)
REF_OCC = {524: ['do', "don't"], 1662: ['were', 'we', 'we']}
# words whose doubled letters were destroyed by layer 2 (restoration only, not part of the key)
FIX = {'acount': 'account', 'alah': 'allah', 'alowed': 'allowed', 'bubled': 'bubbled',
       'childhod': 'childhood', 'dazling': 'dazzling', 'diping': 'dipping', 'geting': 'getting',
       'god': 'good', 'hapened': 'happened', 'hapy': 'happy', 'helples': 'helpless',
       'litle': 'little', 'loked': 'looked', 'metalic': 'metallic', 'muhamad': 'muhammad',
       'riping': 'ripping', 'smal': 'small', 'stil': 'still', 'stired': 'stirred',
       'strugling': 'struggling', 'sufer': 'suffer', 'swimer': 'swimmer', 'swiming': 'swimming',
       'tel': 'tell', 'tosing': 'tossing', 'worywart': 'worrywart', 'se': 'see', 'fet': 'feet',
       'sen': 'seen', 'ben': 'been', 'son': 'soon', 'fod': 'food', 'pul': 'pull', 'l': 'll',
       'hel': 'hell', 'kep': 'keep', 'treee': 'treeeeee'}

TOK = re.compile(r'\[\d+\]|\([a-z]\)|\d+|[a-z]|.', re.S)


def collapse(s):
    return re.sub(r'(.)\1', r'\1', s)


# ======================================================================================
# forward (encryption) model
# ======================================================================================
def digraph_code(tok):
    out, i = '', 0
    while i < len(tok):
        for d, c in DIGRAPHS:
            if tok.startswith(d, i):
                out += '\x00' + c + '\x00'; i += 2; break
        else:
            out += tok[i]; i += 1
    return out


def scramble(coded):
    out = ''
    for part in re.split(r'(\x00\d+\x00)', coded):
        if part.startswith('\x00'):
            out += part.strip('\x00')
        else:
            out += ''.join(ENC.get(ch, ch) for ch in part)
    return out


def encrypt(text):
    text = collapse(text.lower().replace('\r', '').replace('\n', ''))
    buf, out = '', []
    for tok in text.split(' '):
        if buf:
            buf += ' '
        f = buf.find(tok) if tok else -1
        if f >= 0:
            emit = '[%d]' % f
            buf += emit; out.append(emit)
        else:
            buf += tok; out.append(scramble(digraph_code(tok)))
    return ' '.join(out)


# ======================================================================================
# decryption
# ======================================================================================
def load_words():
    w = set()
    for p in ('/usr/share/dict/web2', '/usr/share/dict/words'):
        if os.path.exists(p):
            w |= {x.strip().lower() for x in open(p)}
    return w | {'tsimtsum', 'muhammad', 'allah', 'worrywart', 'vishnu', 'treeeeee', 'beasts',
                'heard', 'vanished', 'things', 'eyes'}


def decode_literal(piece, words, four_log):
    """cipher letter-run -> destroyed plaintext (doubles still collapsed)"""
    raw = []
    for t in TOK.findall(piece):
        if t in DEC: raw.append(DEC[t])
        elif t.isdigit(): raw.append(DG_DEC[t] if t in DG_DEC else ['?'])
        else: raw.append(t)
    opts = ['']
    for r in raw:
        opts = [o + c for o in opts for c in (r if isinstance(r, list) else [r])]
    if len(opts) == 1:
        return opts[0]
    ok = [o for o in opts if FIX.get(o, o) in words]
    assert len(ok) == 1, (piece, opts)
    four_log.append(ok[0])
    return ok[0]


def decrypt(ct, words):
    """returns (destroyed buffer with refs, resolved token list, choices for code 4)"""
    four_log, segs = [], []
    for m in re.finditer(r"\[\d+\]|[a-z0-9()]+|.", ct, re.S):
        s = m.group()
        if s.startswith('['): segs.append(('ref', s))
        elif re.fullmatch(r'[a-z0-9()]+', s): segs.append(('lit', decode_literal(s, words, four_log)))
        else: segs.append(('p', s))
    buf = ''.join(x[1] for x in segs)
    occ, toks = {}, []
    for m in re.finditer(r'\S+', buf):
        t = m.group()
        if re.fullmatch(r'\[\d+\]', t):
            n = int(t[1:-1]); k = occ.get(n, 0); occ[n] = k + 1
            word = REF_OCC[n][k] if n in REF_OCC else REF[n]
            assert buf[n:n + len(word)] == word, (n, word)
            toks.append(('ref', n, word, m.start()))
        else:
            toks.append(('lit', None, t, m.start()))
    return buf, toks, four_log


def restore(word):
    """put destroyed double letters back (dictionary-based, per word piece)"""
    m = re.match(r"^([^a-z]*)([a-z']*?)([^a-z]*)$", word)
    if not m:
        parts = re.split(r'([^a-z]+)', word)
        return ''.join(FIX.get(p, p) for p in parts)
    pre, core, post = m.groups()
    pieces = re.split(r"(')", core)
    return pre + ''.join(FIX.get(p, p) for p in pieces) + post


def main():
    words = load_words()
    buf, toks, four = decrypt(CT, words)
    nlit = sum(1 for t in toks if t[0] == 'lit'); nref = len(toks) - nlit
    # invariant 1: every literal token is new (not a substring of the output before it)
    lit_bad = [t for t in toks if t[0] == 'lit' and buf[:t[3]].find(t[2]) >= 0]
    # invariant 2: every reference points backwards, to the FIRST occurrence of its token
    ref_bad = [t for t in toks if t[0] == 'ref' and not (t[1] < t[3] and buf.find(t[2]) == t[1])]
    # round trip: restore doubles, re-encrypt, compare with the posted ciphertext
    restored = ' '.join(restore(t[2]) for t in toks)
    rt = encrypt(restored)
    stats = {
        'ciphertext_chars': len(CT), 'tokens': len(toks), 'literal_tokens': nlit,
        'reference_tokens': nref, 'distinct_references': len(set(t[1] for t in toks if t[0] == 'ref')),
        'literal_tokens_found_earlier': len(lit_bad), 'bad_references': len(ref_bad),
        'code4_choices': {'sh': sum(1 for w in four if 'sh' in w and 'ea' not in w),
                          'ea': sum(1 for w in four if 'ea' in w and 'sh' not in w)},
        'round_trip_exact': rt == CT,
        'digraph_code_counts': {c: len(re.findall(r'(?<![\[\d])%s(?![\]\d])' % c,
                                                   re.sub(r'\[\d+\]', ' ', CT)))
                                for c in sorted(set(c for _, c in DIGRAPHS), key=int)},
    }
    print(json.dumps(stats, indent=1))
    if not stats['round_trip_exact']:
        for i, (a, b) in enumerate(zip(rt, CT)):
            if a != b:
                print('first difference at', i, repr(CT[max(0, i - 30):i + 30])); break
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump({'stats': stats, 'letter_key_plain_to_cipher': ENC,
               'digraph_codes': DIGRAPHS, 'references': {str(k): v for k, v in REF.items()},
               'reference_occurrence_overrides': REF_OCC,
               'code4_sequence': ['sh' if ('sh' in w and 'ea' not in w) else 'ea' for w in four],
               'double_letter_restorations': FIX},
              open(os.path.join(HERE, 'results', 'results.json'), 'w'), indent=1)
    if '--show' in sys.argv:
        print(restored)


if __name__ == '__main__':
    main()
