import re, sys
exec(open('tools/chase_check.py').read().split('# tolerant alignment')[0].replace("print(","(lambda *a,**k:None)("))
M2 = dict(M); M2.update(w='z', v='j', x='x', y='y', z='Z')
raw = open('chase/chase_sec.txt', encoding='utf-8', errors='replace').read()
toks = re.findall(r'[a-z]+(?: [a-z]+)*', raw)
alltext = ' '.join(toks)
dec_all = ''.join(M2.get(c, c if c == ' ' else '?') for c in alltext)
for pat in ['ari', 'sori', 'thob', 'agemo', 'aphal', 'soth', 'aoth', 'zanod', 'anoda', 'alatm', 'holae', 'hola', 'mihol', 'miol', 'nolic', 'pedi', 'therr', 'ilib', 'llib', 'batran', 'leia', 'elina', 'amig', 'oth', 'seign', 'pao', 'auxh', 'joth', 'loth', 'calg', 'janael', 'leciab', 'heriba', 'notam', 'soig', 'theos', 'yeur', 'touh']:
    for m in re.finditer(pat, dec_all):
        s = dec_all[max(0, m.start()-12): m.end()+14]
        c = alltext[max(0, m.start()-12): m.end()+14]
        print(f'{pat:7s} | {s:40s} | chase: {c}')
print('----')
for pat in ['bdg', 'gfcmgdbe', 'cagfea', 'ajgfb', 'hdkg', 'bhm', 'bhx', 'vie', 'ehv', 'lieuo', 'ylbnah', 'yapieu']:
    for m in re.finditer(pat, alltext):
        print(f'{pat:9s} | {dec_all[max(0,m.start()-15):m.end()+15]:45s} | {alltext[max(0,m.start()-15):m.end()+15]}')
