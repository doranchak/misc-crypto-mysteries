import json,re,sys
sys.path.insert(0,'work'); from ct import CT
B='../(unresolved)/beale-ciphers/data/'
pw=[d['w'] for d in json.load(open(B+'doi_pamphlet_words.json'))]
std=re.findall(r"[A-Za-z’']+",open(B+'doi_standard_gutenberg.txt').read())
for name,w in [('pamphlet',pw),('gutenberg',std)]:
    for off in (0,1,-1):
        print(name,off,''.join(w[n-1+off][0].upper() if 0<=n-1+off<len(w) else '?' for n in CT))
