"""Score the final key with the same dictionary score the blind solver maximises (one ARPAbet symbol per sign,
so fear/there/importantly cannot match: their signs stand for vowel+r sounds that CMUdict writes as two symbols)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phon_dict, transcription as T
D = phon_dict.load(sys.argv[1], sys.argv[2])
base = {'a':'L','T':'AY','K':'K','f':'S','z':'IH','c':'EY','L':'EY','J':'D','D':'AX','S':'Z','m':'W','p':'TH','x':'T','Y':'IY',
        'd':'NG','U':'N','B':'B','b':'P','W':'OW','I':'UW','3':'F','g':'G','l':'DH','9':'R','R':'M','Q':'AW','s':'AE','q':'AA',
        'O':'AA','i':'IH','e':'EH','j':'HH'}
for wv in ['EH', 'ER']:
    k = dict(base, w=wv)
    words = T.words(); s = 0; hit = []
    for w in words:
        e = D.get(tuple(k[g] for g in w)); s += e[0] if e else -11.0; hit.append(bool(e))
    used = {}
    for g, p in k.items(): used[p] = used.get(p, 0) + 1
    s -= 2.0 * sum(v - 1 for v in used.values())
    print(f'w={wv}: score {s:.2f}, {sum(hit)}/36 words in dictionary')
