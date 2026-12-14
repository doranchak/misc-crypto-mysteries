import json
G = json.load(open('results/groups.json'))
base = {1:30,2:18,3:11}; STEPS='CDEFGAB'
def pos(n):
    nm = n['name']; return 7*int(nm[-1]) + STEPS.index(nm[0]) - base[n['staff']]
seq = []
for gi, g in enumerate([g for g in G if g['n']>0]):
    for k, n in enumerate(g['notes']):
        seq.append(dict(g=gi, k=k, m=g['m'], b=g['b'], key=g['key'], s=n['staff'], p=pos(n), acc=n['acc'] or '-', cue=n['cue'], name=n['name'], midi=n['midi'], last=k==len(g['notes'])-1, marks=n['marks']))
json.dump(seq, open('results/seq.json','w'), indent=0)
if __name__ == '__main__':
    import collections
    for order in ([1,2,3],[3,2,1]):
        idx = [order.index(x['s'])*9 + x['p'] for x in seq]
        print(order, idx)
        c = collections.Counter(idx); print(len(c), sorted(c.items(), key=lambda t:-t[1]))
