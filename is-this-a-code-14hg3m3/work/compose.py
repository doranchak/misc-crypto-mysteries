# Compose a jamo sequence into Hangul syllables like a 2-set IME would; report how much forms blocks
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
JONG = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']
VV = {('ㅗ', 'ㅏ'): 'ㅘ', ('ㅗ', 'ㅐ'): 'ㅙ', ('ㅗ', 'ㅣ'): 'ㅚ', ('ㅜ', 'ㅓ'): 'ㅝ', ('ㅜ', 'ㅔ'): 'ㅞ', ('ㅜ', 'ㅣ'): 'ㅟ', ('ㅡ', 'ㅣ'): 'ㅢ'}
CC = {('ㄱ', 'ㅅ'): 'ㄳ', ('ㄴ', 'ㅈ'): 'ㄵ', ('ㄴ', 'ㅎ'): 'ㄶ', ('ㄹ', 'ㄱ'): 'ㄺ', ('ㄹ', 'ㅁ'): 'ㄻ', ('ㄹ', 'ㅂ'): 'ㄼ', ('ㄹ', 'ㅅ'): 'ㄽ', ('ㄹ', 'ㅌ'): 'ㄾ', ('ㄹ', 'ㅍ'): 'ㄿ', ('ㄹ', 'ㅎ'): 'ㅀ', ('ㅂ', 'ㅅ'): 'ㅄ'}
CCsplit = {v: k for k, v in CC.items()}
def syl(c, v, f=''): return chr(0xAC00 + (CHO.index(c) * 21 + JUNG.index(v)) * 28 + JONG.index(f))
def compose(seq):
    # n counts every letter absorbed into the current block (vowel pairs such as o+a count 2)
    out = []; c = v = f = None; n = 0
    def flush():
        nonlocal c, v, f, n
        if c and v: out.append(('S', syl(c, v, f or ''), n))
        elif c: out.append(('J', c, 1))
        elif v: out.append(('J', v, 1))
        c = v = f = None; n = 0
    for g in seq:
        if g == '\n': flush(); continue          # a line end closes the open block
        if g in JUNG:
            if c and not v: v = g; n += 1
            elif c and v and not f and (v, g) in VV: v = VV[(v, g)]; n += 1
            elif c and v and f:
                if f in CCsplit: f1, f2 = CCsplit[f]; f = f1; n -= 1; flush(); c, v = f2, g; n = 2
                else: nf = f; f = None; n -= 1; flush(); c, v = nf, g; n = 2
            else: flush(); v = g; n = 1; flush()
        else:
            if c and v and not f and g in JONG and g: f = g; n += 1
            elif c and v and f and (f, g) in CC: f = CC[(f, g)]; n += 1
            else: flush(); c = g; n = 1
    flush(); return out
if __name__ == '__main__':
    import random
    G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'glyphs.json'), encoding='utf-8'))['glyphs']
    lines = {}
    for g in G: lines.setdefault(g['line'], []).append(g['j'])
    L = [lines[k] for k in sorted(lines)]
    def with_breaks(ls):
        s = []
        for x in ls: s += x + ['\n']
        return s
    def stats(seq):
        r = compose(seq); return sum(1 for t in r if t[0] == 'S'), sum(t[2] for t in r if t[0] == 'S'), sum(1 for t in r if t[0] == 'J')
    N = sum(len(x) for x in L)
    nsyl, used, alone = stats(with_breaks(L)); assert used + alone == N
    print(f"page, line by line: {N} letters -> {nsyl} syllable blocks using {used} letters ({used/N:.1%}); {alone} left over")
    flat = [g for x in L for g in x]
    nsyl2, used2, alone2 = stats(flat)
    print(f"page, lines run together: {nsyl2} blocks using {used2} letters ({used2/N:.1%})")
    rr = []
    for k in range(200):
        t = list(flat); random.Random(k).shuffle(t); pos = 0; ls = []
        for x in L: ls.append(t[pos:pos + len(x)]); pos += len(x)
        rr.append(stats(with_breaks(ls))[1] / N)
    print(f"shuffled page (same line lengths, 200 shuffles): letters in blocks mean {sum(rr)/len(rr):.1%}, min {min(rr):.1%}, max {max(rr):.1%}")
    from korean_ref import decompose
    ko = decompose(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'ko_reference', 'kowiki_hangul.txt'), encoding='utf-8').read())[:5000]
    r = compose(ko); print(f"real Korean (decomposed then recomposed, 5000 letters): left over {sum(1 for x in r if x[0]=='J')/len(ko):.1%}")
    json.dump(dict(n=N, syllables=nsyl, used=used, leftover=alone, used_share=used / N,
                   joined_lines=dict(syllables=nsyl2, used=used2),
                   shuffled_used_share=sum(rr) / len(rr), shuffled_min=min(rr), shuffled_max=max(rr)),
              open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'compose.json'), 'w'), indent=1)
