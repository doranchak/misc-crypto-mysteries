"""Check the worked examples printed in Storch (1875), as transcribed by K. Schmeh (2019), against Beaufort C = K - P.
   Writes results/examples.json."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
A = 'abcdefghijklmnopqrstuvwxyz'
def n(c): return A.index(c)
def beau(k, x): return A[(n(k) - n(x)) % 26]
out = []
def check(name, groups, key, cts, restart):
    pt = ''.join(groups).lower(); ct = ''.join(cts).lower()
    if restart: ks = ''.join((key * 9)[:len(g)] for g in groups)
    else: ks = (key * 40)[:len(pt)]
    dec = ''.join(beau(k, c) for k, c in zip(ks, ct))
    mism = [dict(i=i, plain=p, key=k, printed=c, expected=beau(k, p)) for i, (p, k, c) in enumerate(zip(pt, ks, ct)) if beau(k, p) != c]
    ok = len(pt) - len(mism)
    print(f'{name}: {ok}/{len(pt)} letters agree with Beaufort; decrypt = {dec}')
    for m in mism: print('   ', m)
    out.append(dict(name=name, plain=pt, key=ks, cipher=ct, beaufort_decrypt=dec, agree=ok, total=len(pt), mismatches=mism, groups=groups, cipher_groups=cts))
P1 = ['TheodorHuberfallirtdieserTagegewisssalvirteuch']
check('ROMA', P1, 'roma', ['yhimoavtxnijmobpjxtxjkuwavmuniiejwvirdrsavigyh'], False)
check('ABRAHAM', P1, 'abraham', ['hunmemvthqwqvmpqjjoxewjnjoagwvnezivibgfzjtwhpt'], False)
G = ['Riegler', 'Charakter', 'ibel', 'beleumundet', 'Vorsicht', 'Nordwestbahn', 'Sidbahn', 'MMuellersAccepte']
C = 'FAAHLLN UBEWUGLJW WHAC VETJCWKATLL BUNVFGXV JUNKAEMIVIXQ EABMWBR KWKJLXAWEICLSTLF'.split()
check('WIEN (key restarts at each word group)', G, 'wien', C, True)
json.dump(out, open(os.path.join(HERE, '..', 'results', 'examples.json'), 'w'), indent=1)
