import json, sys, numpy as np, itertools
g = np.array(json.load(open(sys.argv[1])))
ors = {
 'rows_down': g, 'rows_up': g[::-1], 'cols_right': g.T, 'cols_left': g.T[::-1],
}
def check(m, radius, order, bc):
    T, n = m.shape
    table = {}; conf = 0; obs = 0
    for t in range(order-1, T-1):
        a = m[t]
        for i in range(n):
            nb = []
            ok = True
            for d in range(-radius, radius+1):
                j = i+d
                if 0 <= j < n: nb.append(int(a[j]))
                elif bc == 'periodic': nb.append(int(a[j % n]))
                elif bc == 'zero': nb.append(0)
                elif bc == 'one': nb.append(1)
                else: ok = False
            if not ok: continue
            v = int(m[t+1][i])
            if order == 2: v ^= int(m[t-1][i])
            key = tuple(nb); obs += 1
            if key in table and table[key] != v: conf += 1
            table.setdefault(key, v)
    return conf, obs, len(table), table
for name, m in ors.items():
    for radius in [1, 2]:
        for order in [1, 2]:
            for bc in ['window', 'periodic', 'zero', 'one']:
                conf, obs, k, table = check(m, radius, order, bc)
                flag = '  <==' if conf == 0 else ''
                print(f'{name:10s} r={radius} ord={order} {bc:8s} conflicts={conf:3d} obs={obs:3d} keys={k}{flag}')
