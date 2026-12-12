import json, sys, numpy as np
g = np.array(json.load(open(sys.argv[1])))
def orients(g):
    out = {}
    out['rows_top_down'] = g
    out['rows_bottom_up'] = g[::-1]
    out['cols_left_right'] = g.T
    out['cols_right_left'] = g.T[::-1]
    return out
for name, m in orients(g).items():
    for bc in ['periodic','zero','one']:
        for radius in [1]:
            table = {}
            conflicts = 0
            n = m.shape[1]
            for t in range(m.shape[0]-1):
                a = m[t]
                for i in range(n):
                    nb = []
                    for d in range(-radius, radius+1):
                        j = i+d
                        if 0 <= j < n: nb.append(a[j])
                        elif bc=='periodic': nb.append(a[j % n])
                        elif bc=='zero': nb.append(0)
                        else: nb.append(1)
                    key = tuple(nb)
                    v = m[t+1][i]
                    if key in table and table[key] != v: conflicts += 1
                    table.setdefault(key, v)
            rule = sum(v<<(k[0]*4+k[1]*2+k[2]) for k,v in table.items())
            print(name, bc, 'conflicts', conflicts, 'known', len(table), 'rule(partial)', rule)
