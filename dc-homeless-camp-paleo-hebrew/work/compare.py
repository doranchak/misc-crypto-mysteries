"""Check the transcription against (a) the Masoretic text from Sefaria and
(b) the two transcriptions posted in the r/codes thread.
Writes results/comparison.json."""
import json, re, sys, difflib, unicodedata

ROOT = sys.argv[1]
T = json.load(open(f'{ROOT}/results/transcription.json'))
FIN = str.maketrans('ךםןףץ', 'כמנפצ')

def cons(s):
    """strip niqqud/cantillation/markup -> bare consonants (no final forms)"""
    s = re.sub(r'<[^>]+>', '', s)          # e.g. the enlarged <big>ע</big> of the Shema
    s = re.sub(r'&[a-z]+;', ' ', s)
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if not unicodedata.combining(c))
    s = s.replace('\u05be', ' ').replace('׀', ' ').replace('׃', ' ').replace('׆', ' ')
    s = re.sub(r'[^\u05d0-\u05ea ]', '', s)
    return s.translate(FIN).split()

def sefaria(ref):
    d = json.load(open(f'{ROOT}/src/sefaria/{ref}.json'))
    for v in d['versions']:
        if v['language'] == 'he': return cons(v['text'])

refs = {
 'berakhah': ('Standard blessing formula (siddur)', 'ברוך אתה יהוה אלהינו מלך העולם'.translate(FIN).split()),
 'Deut 6:4': ('Deuteronomy 6:4 (Shema), Masoretic text via Sefaria', sefaria('Deuteronomy.6.4')),
 'Num 10:35b': ('Numbers 10:35, second half, Masoretic text via Sefaria', sefaria('Numbers.10.35')[5:]),
 'Ps 68:2': ('Psalm 68:2 (Eng. 68:1), Masoretic text via Sefaria', sefaria('Psalms.68.2')),
}
L, R = T['left_words'], T['right_words']
pairs = [('berakhah', L[:6]), ('Deut 6:4', L[6:]), ('Num 10:35b', R), ('Ps 68:2', R)]
out = {'segments': []}
for key, written in pairs:
    title, ref = refs[key]
    rows = []
    for i in range(max(len(written), len(ref))):
        w = written[i] if i < len(written) else ''
        r = ref[i] if i < len(ref) else ''
        ops = []
        for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, r, w).get_opcodes():
            if tag != 'equal': ops.append([tag, r[a0:a1], w[b0:b1]])
        rows.append({'written': w, 'reference': r, 'same': w == r, 'ops': ops})
    out['segments'].append({'key': key, 'title': title, 'rows': rows})
    print(f'== {key}: {title}')
    for row in rows:
        print('  ', row['reference'].rjust(8), '->', row['written'].rjust(8), 'same' if row['same'] else row['ops'])

# --- the thread's own transcriptions ------------------------------------
# u/AreARedCarrot (25 Dec 2026), square letters, line breaks lost
carrot_left = 'ברוך אתהיהוהאלהנו מלךהעלםשמע ישראליהוהאלהנויהוה אחד'
carrot_right = 'קומהיהוה ויפוצועיבכה וינוסומשנכה מיפנכה'
mine_left = ''.join(L); mine_right = ''.join(R)
c_ok = (carrot_left.replace(' ', '').translate(FIN) == mine_left,
        carrot_right.replace(' ', '').translate(FIN) == mine_right)
print('AreARedCarrot letters identical:', c_ok)
# u/YefimShifrin (2 Sep 2022): one Latin letter per sign, lines copied in visual
# left-to-right order
yef = {'L': 'abc defg|aeah|dij ekaic|jila|icfmh ljm|aeah|ekaic|noc aeah',
       'R': 'ajep|e aeah|eqefh|e adghl|erekh|adkfhj adkmj'}
# infer his sign->letter key from the alignment and check consistency
key = {}
conflicts = []
for col in 'LR':
    his = yef[col].split('|')
    mine = [Lx for Lx in T['lines'] if Lx['line'][0] == col]
    for h, Lx in zip(his, mine):
        hs = h.replace(' ', '')
        gl = [g['letter'] for g in Lx['glyphs'] if g['letter'] != '·']
        assert len(hs) == len(gl), (Lx['line'], h, gl)
        for a, b in zip(hs, gl):
            if a in key and b not in key[a]:
                conflicts.append([Lx['line'], a, '/'.join(key[a]), b])
            key.setdefault(a, [])
            if b not in key[a]: key[a].append(b)
key = {a: '/'.join(v) for a, v in key.items()}
print('YefimShifrin key:', dict(sorted(key.items())))
print('conflicts (his one letter = two of mine):', conflicts)
out['thread'] = {'AreARedCarrot_identical': {'left': c_ok[0], 'right': c_ok[1]},
                 'YefimShifrin_key': key, 'YefimShifrin_conflicts': conflicts}
json.dump(out, open(f'{ROOT}/results/comparison.json', 'w'), ensure_ascii=False, indent=1)
