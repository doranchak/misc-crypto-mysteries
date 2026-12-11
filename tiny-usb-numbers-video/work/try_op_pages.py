import re, sys, glob
sys.path.insert(0, 'work')
from chain import *
pages = [('p1','g6j7byw'),('p2','g6j7ma6'),('p3','g6kvi9n'),('p4','g6mw5fq'),('p5','g6mwitm'),('p67','g6p3foh'),('p8a','g6pcjvm'),('p8b','g6pcnrg')]
for name, cid in pages:
    t = open(glob.glob('source/comment_%s_*' % cid)[0]).read()
    t = re.sub(r'^\D*(Page|Pages)[^:]*:', '', t)
    nums = [int(x) for x in re.findall(r'\d+', t)]
    nums = [n for n in nums if 1 <= n <= 26]
    r = decode_any(nums)
    print(name, len(nums), r["scheme"], "ph", r["ph"], "bad", len(r["bad"]), '| L4', r['L4'][:40], '| plain:', r['plain'][:90].replace('\n', ' '))
