"""Final key and word alignment for u/TaxxieKab's runic script (r/codes iqlbfe). Writes results/*.json, plaintext.txt."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transcript import TOKENS, PUNCT, LINES
# OP label -> IPA (sound value). 'i' is not a sound but an aspiration mark written after a released t/k.
KEY = {
 'a': 'ð', 'b': 'ɪ', 'c': 's', 'd': 'z', 'e': 'e', 'f': 'r', 'g': 'u', 'h': 'k', 'i': 'ʰ', 'j': 'æ', 'k': 'l',
 'l': 'f', 'm': 'ə', 'n': 'b', 'o': 't', 'p': 'd', 'q': 'a', 'r': 'n', 's': 'i', 't': 'ŋ', 'u': 'ʃ', 'v': 'w',
 'w': 'p', 'x': 'v', 'y': 'ɚ', 'z': 'θ', '1': 'o', '2': 'ə₂', '3': 'm', '4': 'g', '5': 'h', '6': 'j', '7': 'dʒ'}
PUNCT_MEANING = {'.': 'full stop', '//': 'pause / dash (like a comma pair)', ':_': 'face-like mark (two dots over a bar), read as a deadpan emoticon',
                 './': 'sentence end (dot + slash)', '>': 'arrow'}
# (English word as read, number of tokens it spans in the token stream, note)
WORDS = [
 ('This', 3), ('is', 2), ('a', 2), ('runic', 6), ('alphab(e)t', 6), ('designed', 7), ('to', 2), ('write', 5),
 ('English', 5), ('phonetically', 9), ('.', 1),
 ('It', 3), ('contains', 8), ('twenty', 6), ('six', 4), ('letters', 6), ('and', 2), ('ten', 3), ('vowels', 7), ('.', 1),
 ('I', 2), ('was', 3), ('initially', 7), ('inspired', 8),
 ('to', 2), ('create', 7), ('this', 3), ('script', 5), ('when', 3), ('I', 2), ('realized', 8), ('that', 4),
 ('I', 2), ('sing', 3), ('with', 3), ('better', 5), ('technique', 7), ('when', 3), ('reading', 5), ('music in', 6),
 ('languages', 8), ('I', 2), ("don't", 5), ('speak', 4), ('.', 1),
 ('But', 4), ('then', 3), ('of', 2), ('course', 5), ('I', 2),
 ('got', 4), ('carried', 5), ('away', 4), ('and', 3), ('made', 4), ('a', 1), ('whole-ass', 6), ('runic', 5),
 ('alphabet', 8), ('because', 5), ('why', 3), ('not', 4), ('•_•', 1), ('oh', 2), ('//', 1), ('and', 3), ('by', 3), ('the', 2),
 ('way', 3), ('//', 1), ('if', 2), ("you're", 3), ('reading', 4), ('th(is)', 1), ('→', 1), ('congrats', 8), ('./', 1), ('you', 2), ('have', 3), ('no', 3),
 ('life', 4), ('./', 1), ('just', 4), ('like', 4), ('me', 2), ('./', 1)]
NOTES = {
 'alphab(e)t': 'first time written without the e-vowel (æ l f ə b t); the second "alphabet" has it',
 'English': 'written i-ŋ-l-ɪ-ʃ (raised i before ŋ, no separate g)',
 'contains': 'flapped t written as d: kən-d-eɪnz',
 'twenty': 'tw-ɪ-n-t-i (pin/pen merger: ɪ for ɛ)', 'ten': 't-ɪ-n (pin/pen merger)',
 'letters': 'l-e-d-ɚ-r-s: flapped t written d; -ers = ɚ + r', 'better': 'b-e-d-ɚ-r (flap)',
 'vowels': 'v-æ-ə-w-ə-l-s: the aʊ diphthong spelled out as æ+ə+w', 'phonetically': 'f-ə-n-e-d-ɪ-k-l-i (flap)',
 'inspired': 'ɪ-n-s-p-a-ɚ-[l-rune]-d: the l rune stands where r is expected', 'create': 'k-[l-rune]-i-e-i-t-ʰ: the l rune stands where r is expected',
 'script': 's-k-ɪ-p-t: no r written', 'congrats': 'k-ə-n-g-æ-t-ʰ-s: no r written',
 'music in': 'm-w-u-z-ɪ-n: w rune (not the j rune) and the -ɪk of "music" missing', 'languages': 'l-eɪ-ŋ-g-w-ɪ-z: -dʒɪ- missing',
 'realized': 'r-i-[rune 2]-l-aɪ-z-d: rune 2 (once only) = the reduced vowel', 'whole-ass': 'h-o-ʊ-l-æ-s',
 'no': 'n-ə-ʊ (oʊ written ə+ʊ)', 'oh': 'ə-ʊ', 'life': 'l-aɪ-v (v rune)', 'th(is)': 'only ð is written, followed by an arrow',
 'It': 'i-t-ʰ (tense i rune)', 'a': 'e-ɪ ("ay") the first time, ə the second', '•_•': 'drawn face-like mark (two dots over a bar)',
}
seq = [t for l in TOKENS for t in l]
if sum(n for _, n in WORDS) != len(seq):
    p = 0
    for w, n in WORDS: print(w, "".join(KEY.get(t, t) for t in seq[p:p+n]), end=" | "); p += n
    sys.exit("\nmisaligned")
pos = 0; words = []
line_of = [li for li, l in enumerate(TOKENS) for _ in l]
for w, n in WORDS:
    toks = seq[pos:pos + n]
    ipa = ''.join(KEY.get(t, '') for t in toks if t not in PUNCT)
    words.append({'word': w, 'start': pos, 'n': n, 'tokens': toks, 'ipa': ipa, 'note': NOTES.get(w, '')})
    pos += n
os.makedirs('results', exist_ok=True)
json.dump({'key': KEY, 'punct': PUNCT_MEANING}, open('results/key.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'lines': LINES, 'tokens': TOKENS, 'words': words}, open('results/decoding.json', 'w'), ensure_ascii=False, indent=1)
# plain text with punctuation normalised
out = []
for w in words:
    out.append({'.': '.', './': '.', '//': ',', '→': '→'}.get(w['word'], w['word']))
txt = ' '.join(out).replace(' .', '.').replace(' ,', ',')
open('results/plaintext.txt', 'w').write(txt + '\n')
print(txt)
for li, toks in enumerate(TOKENS):
    print(f'L{li+1}', ''.join(KEY.get(t, t) if t not in PUNCT else f' {t} ' for t in toks))
