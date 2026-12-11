import json, re, glob, difflib, sys
s = json.load(open(sys.argv[1]))
pages = s['pages']
ops = [('p1','g6j7byw'),('p2','g6j7ma6'),('p3','g6kvi9n'),('p4','g6mw5fq'),('p5','g6mwitm'),('p67','g6p3foh'),('h1','g6pcjvm'),('h2','g6pcnrg'),('early','g6ip9ox')]
for name, cid in ops:
    t = open(glob.glob('source/comment_%s_*' % cid)[0]).read()
    t = re.sub(r'^\D*(Page|Pages)[^:]*:', '', t)
    if cid == 'g6ip9ox': t = t.split('have', 1)[1]
    nums = [n for n in map(int, re.findall(r'\d+', t)) if 1 <= n <= 26]
    best = None
    for pi, p in enumerate(pages):
        sm = difflib.SequenceMatcher(None, nums, p, autojunk=False)
        r = sum(b.size for b in sm.get_matching_blocks()) / max(1, len(nums))
        if best is None or r > best[0]: best = (r, pi, sm)
    r, pi, sm = best
    ops_ = [o for o in sm.get_opcodes() if o[0] != 'equal']
    print(f'{name:6s} n={len(nums):5d} best video page {pi+1} match {r:.3f} edits {len(ops_)}', ops_[:6])
