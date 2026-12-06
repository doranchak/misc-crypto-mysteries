"""Step 7: exact anagrams of the 56 letters from common English words (randomised DFS, time box).
Shows how cheap anagram 'solutions' are: the letter multiset is far below the unicity point."""
import sys, random, collections, time, json
sys.path.insert(0, '.')
from common import *
BAD = set('SEX SEXY SEXUAL NUDE NAKED PORN KILL DEAD DIE DRUG DRUGS GUN WAR BOMB RAPE NAZI JEW GAY BOOB ANUS NIGER NEGRO'.split())
top = [w for w, c in load_words(12000) if len(w) >= 2 or w in ('A', 'I')]
web2 = {l.strip().upper() for l in open('/usr/share/dict/web2')}
words = [w for w in top if w in web2 and w not in BAD]
base = collections.Counter(CT)
def fits(w, rem): 
    c = collections.Counter(w); return all(rem[k] >= v for k, v in c.items())
rare = [k for k in 'QXKWYBCFGTDMS' if base[k]]       # cover rare letters first
def search(rnd, budget):
    sols = set(); t0 = time.time()
    while time.time() - t0 < budget:
        rem = base.copy(); phrase = []
        ok = True
        while sum(rem.values()) > 0:
            need = next((k for k in rare if rem[k] > 0), None)
            pool = [w for w in words if (need is None or need in w) and fits(w, rem)]
            if not pool: ok = False; break
            pool.sort(key=len, reverse=True); w = rnd.choice(pool[:40])
            phrase.append(w); rem.subtract(w)
        if ok: sols.add(' '.join(sorted(phrase)))
    return sols
if __name__ == '__main__':
    rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    sols = search(rnd, float(sys.argv[2]) if len(sys.argv) > 2 else 90)
    print(len(sols), 'distinct exact anagram word-sets found')
    json.dump(sorted(sols), open('out_anagrams.json', 'w'), indent=0)
