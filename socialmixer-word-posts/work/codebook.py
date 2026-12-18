"""Rebuild the complete SocialMixer codebook and check it.

Hypothesis: payload bytes -> standard Base64 -> pairs of Base64 characters -> word.
The word for a pair (c1, c2) is SORTED_WORDS[64*j(c1) + j(c2)], where j() is the position of the
character in string.ascii_letters + string.digits + '+/' (lowercase first) and SORTED_WORDS is the
4096-word list sorted with key (w.lower(), w.swapcase()).
Final pairs with '=' padding use 17 extra words: 'X=' (16 words, X in AEIMQUYcgkosw048) and '==' (June).
usage: python3 -I work/codebook.py results/main_table_words.json results/posts_all.json results/
"""
import sys, json, string, base64, collections
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from smcode import load_messages

STD = string.ascii_uppercase + string.ascii_lowercase + string.digits + '+/'
DEV = string.ascii_letters + string.digits + '+/'

def build(words):
    srt = sorted(words, key=lambda w: (w.lower(), w.swapcase()))
    pair2word = {}
    for r, w in enumerate(srt):
        pair2word[DEV[r // 64] + DEV[r % 64]] = w
    return srt, pair2word

def crc24(data):
    crc = 0xB704CE
    for b in data:
        crc ^= b << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000: crc ^= 0x1864CFB
    return crc & 0xFFFFFF

def main(words_path, posts_path, outdir):
    words = json.load(open(words_path))
    srt, pair2word = build(words)
    word2pair = {w: p for p, w in pair2word.items()}
    # anchors found independently by constraint propagation (values = 12-bit numbers)
    anchors = json.load(open(outdir + '/val_csp1.json'))
    ok = sum(1 for w, v in anchors.items() if w in word2pair and word2pair[w] == STD[v >> 6] + STD[v & 63])
    print('independent CSP anchors matching:', ok, 'of', sum(1 for w in anchors if w in word2pair))
    msgs = load_messages(posts_path)
    TERM = {}
    # learn the 16 'X=' words + June ('==') from fields whose decoded text is known to end in '-----\n'
    stats = collections.Counter()
    unknown_final = collections.Counter()
    armour = []
    for m in msgs:
        for f in m['fields']:
            if not f: continue
            body, last = f, None
            if f[-1] not in word2pair: body, last = f[:-1], f[-1]
            if any(w not in word2pair for w in body):
                stats['field with unknown inner word'] += 1; continue
            b64 = ''.join(word2pair[w] for w in body)
            if last is not None: unknown_final[last] += 1
            if f[:4] == ['fais', 'Haye', 'fais', 'hemm']:
                armour.append((m, f, b64, last))
            stats['fields'] += 1
    print(dict(stats)); print('final non-table words:', dict(unknown_final))
    # terminator learning from armour fields: decoded text must end with '-\n' (len%3==2) or '\n' (len%3==1)
    for m, f, b64, last in armour:
        if last is None: continue
        if len(b64) % 4 == 0:      # '==' case handled as: last pair XY then '==' -> June
            pass
        if len(b64) % 4 == 2:
            # remaining: either 'XY==' (June after a pair) or 'X=' style (handled below)
            TERM.setdefault(last, set()).add('==')
    # nibble terminators: the pair is 'X=' with X unknown; brute force the 16 candidates using the footer
    nib = {}
    for m, f, b64, last in armour:
        if last is None or last == 'June': continue
        good = [x for x in 'AEIMQUYcgkosw048' if base64.b64decode(b64 + x + '=').endswith(b'-----\n')]
        nib.setdefault(last, set()).update(good if len(good) == 1 else [])
    print('terminators from footers:', {k: sorted(v) for k, v in nib.items()})
    json.dump(dict(sorted_words=srt, pair2word=pair2word, terminators={k: sorted(v)[0] + '=' for k, v in nib.items() if len(v) == 1} | {'June': '=='}),
              open(outdir + '/codebook_full.json', 'w'), indent=0)
    return srt, pair2word, word2pair, armour

if __name__ == '__main__':
    main(*sys.argv[1:4])
