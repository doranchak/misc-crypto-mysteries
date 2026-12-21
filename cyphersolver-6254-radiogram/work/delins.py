import sys, swet_batch as sb
path, code = sys.argv[1], sys.argv[2]
p = sb.parse(path); body = p['body']
ind = sb.swet.indicators(body)
L = int(sys.argv[3]) if len(sys.argv) > 3 else int(ind['c'] if ind['c'].isdigit() else ind['e'])
exp, fill = sb.expected_groups(L)
orders = [x for x in sb.ALL_ORDERS if x[0] == code]
res = []
n = len(body)
for _, lab, o in orders:
    for d in range(10, n - 3):
        b1 = body[:d] + body[d+1:]
        for i in range(10, n - 3):
            b2 = b1[:i] + ['?????'] + b1[i:]
            t, _ = sb.decode(b2, o, fill); s, _ = sb.score_text(t)
            res.append((s, lab, d + 1, i + 1, t))
res.sort(key=lambda x: -x[0])
for r in res[:6]:
    print(round(r[0], 3), r[1], 'del', r[2], 'ins', r[3], r[4][:100])
