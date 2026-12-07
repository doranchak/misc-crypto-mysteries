"""Score the shared key against (a) the printed song and (b) the writer's wording as reconstructed by
Vander Galien (edits listed in his README), for this folder's transcription and for Zaytsev's v3.4.
Prints counts only."""
import re, sys, json, collections
import ct, blocks, key13, verify_song as vs
SONG = sys.argv[1]
_, body = vs.song_letters(SONG)
W = re.findall(r"[A-Za-zÄÖÜäöüß]+", body)

def reconstructed(words):
    w = list(words)
    out = []
    i = 0
    seen_rufen = 0
    while i < len(w):
        x = w[i]
        lx = x.lower()
        if lx == 'unsrer' and i + 1 < len(w) and w[i + 1].lower() == 'kinder':
            out.append('unserer'); i += 1; continue
        if lx == 'unserm':
            out.append('useem'); i += 1; continue
        if lx == 'dämmt':
            out.append('dammt'); i += 1; continue
        if lx == 'rufen':
            seen_rufen += 1
            out.append(x)
            # verses 2 and 3: third invocation after "Wir rufen X X"
            if seen_rufen in (2, 3):
                inv = w[i + 1]
                out += [w[i + 1], w[i + 2], inv]
                i += 3; continue
            i += 1; continue
        if lx == 'alle' and i > 140 and w[i - 1].lower() == 'wollen':
            i += 1; continue  # omit "alle" in the Frieden verse
        out.append(x); i += 1
    return out

GAPS = {1: {(7, 9), (8, 7), (11, 12)},
        3: {(2, c) for c in range(8, 13)} | {(7, 10), (7, 11)},
        6: {(r, c) for r in (2, 3) for c in range(13)}}

def cells_of(letters, gaps):
    cells, i = {}, 0
    for r in range(13):
        for c in range(13):
            if (r, c) in gaps: continue
            if i < len(letters): cells[(r, c)] = letters[i]
            i += 1
    return cells

def sections_from_lines(lines):
    secs, cur = [], ''
    for t in lines:
        for w in t.split():
            if set(w) <= set('.'): continue
            cur += ct.letters_of(w.replace('f2', 'f'))
            if re.search(r'[_=]\.?$', w) or w in ("rf'üaf'np.", "rf'uaf'np.") or (w.endswith('.') and re.search(r"(se|ain|eu|en|me|mn)\.$", w) and not re.fullmatch(r"([a-zäöüê]'?\.)+'?", w)):
                secs.append(cur); cur = ''
    if cur: secs.append(cur)
    return secs

def score_all(secs, ref, slip=True, s6_insert=True):
    res = []
    for k in range(6):
        s = secs[k]
        pt = key13.decipher(cells_of(s, GAPS.get(k + 1, set())), slip)
        r = ref[169 * k:169 * k + 169]
        if k == 5 and s6_insert:
            r = r[:124] + '#' + r[124:]   # one unknown reference position inside "erringen"
        res.append(sum(a == b for a, b in zip(pt, r) if a != '?'))
    return res

title = vs.fold_text('Einheitslied')
printed = title + ''.join(vs.fold_text(x) for x in W)
recon = title + ''.join(vs.fold_text(x) for x in reconstructed(W))
mine = blocks.section_letters()[:6]
zl = [l.strip() for l in open('zaytsev_transcript_v3.4.txt', encoding='utf-8') if l.strip()]
z = sections_from_lines(zl)[:6]
print('section lengths mine', list(map(len, mine)), 'v3.4', list(map(len, z)))
out = {}
for tname, secs in (('this transcription', mine), ('Zaytsev v3.4', z)):
    for rname, ref in (('printed lyrics + title', printed), ('reconstructed wording', recon)):
        for slip in (False, True):
            sc = score_all(secs, ref, slip)
            print('%-20s %-24s slip=%-5s %s total %d/%d' % (tname, rname, slip, sc, sum(sc), sum(map(len, secs))))
            out['%s|%s|%s' % (tname, rname, slip)] = sc
json.dump(out, open('reconstruct_check.json', 'w'), indent=1)
