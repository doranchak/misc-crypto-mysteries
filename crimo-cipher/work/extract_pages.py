import re, json, sys
src = open('/Users/doranchak/projects/github/zodiac-killer-ciphers/src/main/java/com/zodiackillerciphers/ciphers/crimo/CrimoCipher.java').read()
block = src[src.index('cipherCrimoPages'):src.index('cipherCrimo9;')]
pages = re.findall(r'"([^"]*)"', block)
print(len(pages), [len(p) for p in pages])
for i,p in enumerate(pages):
    odd = [(j,c) for j,c in enumerate(p) if not c.isdigit()]
    if odd: print('page',i+1,'non-digits',odd)
for i in range(9):
    print(i+1, pages[i]==pages[i+9], pages[i]==pages[i+18])
clean = [re.sub(r'[^0-9]','',p) for p in pages]
print([len(c) for c in clean[:9]], sum(len(c) for c in clean[:9]))
json.dump({'pages_raw':pages[:9],'pages':clean[:9]}, open('pages.json','w'))
