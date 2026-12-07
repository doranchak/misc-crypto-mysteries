"""Cell-level check of the marks with the shared key (this transcription, reconstructed wording).
Counts only."""
import re, sys, json, random
import ct, blocks, key13, reconstruct_check as rc, verify_song as vs

# reconstructed wording with word ends
words = [vs.fold_text(w) for w in [rc.vs.fold_text('Einheitslied')] + rc.reconstructed(rc.W)]
text, ends = '', set()
for w in words:
    text += w; ends.add(len(text) - 1)

# per-square symbol list with marks, in copy order
squares = []
cur = []
for lab, w in ct.words():
    dotted = bool(re.fullmatch(r"([a-zäöüêA-Z]'?\.)+'?", w)) or bool(re.fullmatch(r"[a-z]'?\.[a-z]+\.", w))
    toks = []
    for ch in w:
        if ch.isalpha():
            toks.append({'ch': ct.base(ch), 'tick': 0, 'hat': ch == 'ê', 'dot': dotted, 'cap': ch.isupper()})
        elif ch == "'" and toks: toks[-1]['tick'] += 1
        elif ch == '"' and toks: toks[-1]['tick'] += 2
    cur += toks
    if re.search(r'[_=]\.?$', w) or w == "rf'üaf'np.":
        squares.append(cur); cur = []
order = key13.order(True)
rank = {rc_: i for i, rc_ in enumerate(order)}
res = {'tick_total': 0, 'tick_on_word_end': 0, 'hat_total': 0, 'hat_on_word_end_e': 0,
       'dot_total': 0, 'dot_match_ref': 0, 'per_square': []}
for k, sq in enumerate(squares[:6]):
    gaps = rc.GAPS.get(k + 1, set())
    cells = [(r, c) for r in range(13) for c in range(13) if (r, c) not in gaps]
    t = tt = h = hh = d = dd = 0
    for sym, cell in zip(sq, cells):
        i = 169 * k + rank[cell]
        if k == 5 and rank[cell] >= 124: i -= 1  # the one unknown inserted reference position in S6
        if sym['tick']:
            t += 1; tt += i in ends
        if sym['hat']:
            h += 1; hh += (i in ends and text[i] == 'e')
        if sym['dot']:
            d += 1; dd += text[i] == sym['ch']
    res['per_square'].append({'square': k + 1, 'ticks': t, 'ticks_on_word_end': tt, 'hats': h, 'hats_on_final_e': hh,
                              'dotted': d, 'dotted_match': dd})
    res['tick_total'] += t; res['tick_on_word_end'] += tt; res['hat_total'] += h
    res['hat_on_word_end_e'] += hh; res['dot_total'] += d; res['dot_match_ref'] += dd
# base rate: fraction of reconstructed text letters that are word-final
res['word_end_rate'] = len(ends) / len(text)
json.dump(res, open('marks_key_check.json', 'w'), indent=1)
for r in res['per_square']: print(r)
print({k: v for k, v in res.items() if k != 'per_square'})
