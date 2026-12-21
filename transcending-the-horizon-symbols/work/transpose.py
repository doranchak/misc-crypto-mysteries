"""Josephus word-group transposition of the three essay paragraphs.

Each decrypted paragraph's words (minus the trailing plain hint) are cut into groups of
`s` words (the last group may be short).  The groups stand in a circle; counting
1..k around the circle, every k-th group is taken out and written down, the count
carrying on around the circle (classic Josephus).  The ciphertext is the groups in
removal order, then the hint word(s).

Fitted parameters (see index.html):
  para 2: s=4, k=2, 39 groups, one counting slip: removal #33 skipped 2 extra groups
  para 3: s=3, k=3, 52 slots, slot 16 empty (no words), no slip  -> exact Josephus
  para 4: s=2, k=4, 64 slots, slots 37,38 empty, one counting slip: removal #43 skipped 1 extra
"""
import json, sys

PARAMS = {
    2: dict(s=4, k=2, n=39, empty=(), slips={33: 2}, hint=2),
    3: dict(s=3, k=3, n=52, empty=(16,), slips={}, hint=1),
    4: dict(s=2, k=4, n=64, empty=(37, 38), slips={43: 1}, hint=1),
}


def josephus(n, k, slips=None):
    """Removal order of slots 0..n-1; slips = {removal number (1-based): extra groups skipped}."""
    slips = slips or {}
    circle = list(range(n)); out = []; i = 0
    while circle:
        i = (i + k - 1 + slips.get(len(out) + 1, 0)) % len(circle)
        out.append(circle.pop(i))
    return out


def slot_sizes(n_words, s, n, empty):
    sizes = []; left = n_words
    for u in range(n):
        if u in empty:
            sizes.append(0); continue
        sizes.append(min(s, left)); left -= sizes[-1]
    assert left == 0, left
    return sizes


def restore(cipher_words, para):
    p = PARAMS[para]
    hint = cipher_words[-p['hint']:]
    body = cipher_words[:-p['hint']]
    sizes = slot_sizes(len(body), p['s'], p['n'], p['empty'])
    order = josephus(p['n'], p['k'], p['slips'])
    pos = 0; slot = {}
    for u in order:
        slot[u] = body[pos:pos + sizes[u]]; pos += sizes[u]
    groups = [slot[u] for u in range(p['n'])]
    # cipher position (word index) of every slot, for the visualiser
    pos = 0; where = {}
    for u in order:
        where[u] = pos; pos += sizes[u]
    return groups, hint, order, where


def scramble(groups, hint, para):
    p = PARAMS[para]
    order = josephus(p['n'], p['k'], p['slips'])
    return [w for u in order for w in groups[u]] + hint


if __name__ == '__main__':
    dec = json.load(open(sys.argv[1]))['decryption']
    out = {}
    for para in (2, 3, 4):
        cw = dec[f'para{para}'].split()
        groups, hint, order, where = restore(cw, para)
        assert scramble(groups, hint, para) == cw
        pure = josephus(PARAMS[para]['n'], PARAMS[para]['k'])
        out[para] = dict(groups=groups, hint=hint, order=order, where=where,
                         pure_josephus_matches=(order == pure))
        print(para, 'roundtrip ok; identical to slip-free Josephus:', order == pure)
        print('  ', ' '.join(w for g in groups for w in g)[:160], '...')
    json.dump(out, open(sys.argv[2], 'w'), indent=1)
