"""Encoder lexicon: the 5000 most frequent Norvig words that are in CMUdict, converted to the writer's sound set
(non-rhotic: R after a vowel and before a consonant/end merges into the vowel, as in the poem's fear/there/importantly).
Sounds the poem never shows (sh, ch, j, v, y, oo-in-book, oi, zh, ar) are kept as IPA so the encoder can flag them.
Usage: python3.11 -I build_lexicon.py CMU COUNT1W OUT.json"""
import sys, re, json
cmu, cnt, out = sys.argv[1:4]
V = {'AA': 'ɒ', 'AE': 'æ', 'AH': 'ə', 'AO': 'ɔː', 'AW': 'aʊ', 'AY': 'aɪ', 'EH': 'ɛ', 'ER': 'ɜː', 'EY': 'eɪ', 'IH': 'ɪ',
     'IY': 'i', 'OW': 'oʊ', 'OY': 'ɔɪ', 'UH': 'ʊ', 'UW': 'uː'}
C = {'B': 'b', 'CH': 'tʃ', 'D': 'd', 'DH': 'ð', 'F': 'f', 'G': 'g', 'HH': 'h', 'JH': 'dʒ', 'K': 'k', 'L': 'l', 'M': 'm', 'N': 'n',
     'NG': 'ŋ', 'P': 'p', 'R': 'ɹ', 'S': 's', 'SH': 'ʃ', 'T': 't', 'TH': 'θ', 'V': 'v', 'W': 'w', 'Y': 'j', 'Z': 'z', 'ZH': 'ʒ'}
RV = {'IH': 'ɪə', 'IY': 'ɪə', 'EH': 'ɛə', 'EY': 'ɛə', 'AO': 'ɔː', 'OW': 'ɔː', 'AA': 'ɑː', 'UH': 'ɔː', 'UW': 'ɔː', 'AH': 'ə', 'ER': 'ɜː'}
def conv(ph):
    ph = [p.rstrip('012') for p in ph]
    out = []; i = 0
    while i < len(ph):
        p = ph[i]
        nxt = ph[i + 1] if i + 1 < len(ph) else None
        if p in V and nxt == 'R' and (i + 2 >= len(ph) or ph[i + 2] not in V):
            out.append(RV.get(p, V[p])); i += 2; continue
        if p == 'ER': out.append('ɜː')
        elif p in V: out.append(V[p])
        else: out.append(C[p])
        i += 1
    return out
pron = {}
for line in open(cmu):
    parts = line.split('#')[0].split()
    if parts and '(' not in parts[0] and parts[0] not in pron: pron[parts[0]] = parts[1:]
lex = {}
for line in open(cnt):
    w = line.split('\t')[0]
    if w in pron and (len(w) > 1 or w in ('a', 'i')): lex[w] = conv(pron[w])
    if len(lex) >= 3000: break
# the poem's own spellings override the dictionary
poem = {'like': 'l aɪ k', 'cicadas': 's ɪ k eɪ d ə z', 'cicada': 's ɪ k eɪ d ə', 'with': 'w ɪ θ', 'wet': 'w ɛ t', 'wings': 'w i ŋ z',
        'unable': 'ə n eɪ b oʊ l', 'to': 't uː', 'take': 't eɪ k', 'flight': 'f l aɪ t', 'go': 'g oʊ', 'the': 'ð ə', 'trees': 't ɹ i z',
        'words': 'w ɜː d z', 'remain': 'ɹ i m eɪ n', 'grounded': 'g ɹ aʊ n d ɪ d', 'drowned': 'd ɹ aʊ n d', 'by': 'b aɪ', 'fear': 'f ɪə',
        'complicated': 'k ɒ m p l ə k eɪ t ɪ d', 'and': 'æ n d', 'messy': 'm ɛ s i', 'mercy': 'm ɜː s i', 'but': 'b ə t',
        'importantly': 'ɪ m p ɔː t ɪ n l i', 'there': 'ð ɛə', 'wanting': 'w ɒ n t i ŋ', 'be': 'b i', 'heard': 'h ɜː d', 'so': 's oʊ', 'screams': 's k ɹ i m z'}
for w, p in poem.items(): lex[w] = p.split()
json.dump({w: ' '.join(p) for w, p in lex.items()}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(lex), 'words')
