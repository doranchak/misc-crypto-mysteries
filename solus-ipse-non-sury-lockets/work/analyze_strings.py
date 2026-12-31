import itertools, math, collections
D = [  # location, string, lat, lon, first report
('Blarney Castle','92y4ru99',51.9291,-8.5709,'2019-07-05'),
('Brasenose College','5ru51u68',51.7533,-1.2545,'2019-07'),
('Balloch Park','014r3ru3',56.0050,-4.5800,'2019-08-15'),
('Bolton Abbey','8u3s3y11',53.9840,-1.8880,'2019-09-08'),
('Caerphilly Castle','62s47y74',51.5761,-3.2200,'2019-09-09'),
('Bootham Bar York','6rs527r5',53.9620,-1.0845,'2019-09-15'),
('Avoncliff Aqueduct','8ry37u83',51.3393,-2.2808,'2021-03-25'),
('Westminster Bridge','43sy84sy',51.5008,-0.1218,'2021-09'),
('Plymouth Hoe','59u84102',50.3650,-4.1420,'2023-02-12'),
('Bath Queen Square','4y49u134',51.3832,-2.3647,'2024-09-06'),
]
S = [d[1] for d in D]
print('letter count per position', [sum(s[i].isalpha() for s in S) for i in range(8)])
print('symbol counts', collections.Counter(''.join(S)).most_common())
# check-digit tests: for every SURY->10..13 permutation and several schemes, is f(code) constant?
letters = 'sury'
hits = []
for perm in itertools.permutations(range(10, 14)):
    val = {**{str(i): i for i in range(10)}, **dict(zip(letters, perm))}
    V = [[val[c] for c in s] for s in S]
    for M in (10, 11, 13, 14, 16, 36, 37, 97):
        for wname, w in [('ones', [1]*8), ('pos', list(range(1, 9))), ('rpos', list(range(8, 0, -1))), ('alt12', [1, 2]*4), ('alt21', [2, 1]*4), ('alt13', [1, 3]*4), ('alt31', [3, 1]*4), ('pow2', [2**i for i in range(8)])]:
            r = [sum(a*b for a, b in zip(v, w)) % M for v in V]
            if len(set(r)) == 1: hits.append((perm, M, wname, r[0]))
            # check char = last symbol vs weighted sum of first 7
            r2 = [(sum(a*b for a, b in zip(v[:7], w[:7])) - v[7]) % M for v in V]
            if len(set(r2)) == 1: hits.append((perm, M, wname + '-last', r2[0]))
print('constant check-sum hits:', hits[:10], len(hits))
# base-14 values in all permutations: look for clustering / ordering by date
for perm in [(10, 11, 12, 13)]:
    val = {**{str(i): i for i in range(10)}, **dict(zip(letters, perm))}
    for d in D:
        n = 0
        for c in d[1]: n = n*14 + val[c]
        print(f'{d[0]:20s} {d[1]} base14(s=10,u=11,r=12,y=13) = {n:>11d}  hex {n:08x}  bin {n:031b}')
