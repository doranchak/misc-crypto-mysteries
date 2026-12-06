"""Step 2: exhaustive simple-substitution test with word breaks kept.
Every ciphertext word must map to a dictionary word with the same letter pattern, and the
letter mapping must be one-to-one across the whole scroll. Up to K words may be 'names'
(unconstrained). Dictionaries: top-60k frequency list (A/I/O as 1-letter words) and web2."""
import sys, json, itertools, collections, math, time
sys.path.insert(0, '.')
from common import *

def pattern(w):
    m = {}; return tuple(m.setdefault(c, len(m)) for c in w)

def load_dicts():
    top = {w: c for w, c in load_words(60000) if (len(w) > 1 or w in 'AIO')}
    web2 = {l.strip().upper() for l in open('/usr/share/dict/web2') if l.strip().isalpha()}
    web2 = {w for w in web2 if len(w) > 1 or w in ('A', 'I', 'O')}
    lex = set(open(os.path.join(DATA, 'game_lexicon.txt')).read().split())
    for w in lex: top.setdefault(w, 1)
    return top, web2 | lex

def candidates(words, dic):
    byp = collections.defaultdict(list)
    for w in dic: byp[(len(w), pattern(w))].append(w)
    return [byp[(len(w), pattern(w))] for w in words]

def solve(words, cands, wild, limit=200000):
    """Backtracking; words in `wild` are skipped. Returns list of solutions (tuples)."""
    order = sorted([i for i in range(len(words)) if i not in wild], key=lambda i: len(cands[i]))
    sols = []
    def rec(k, fwd, inv, chosen):
        if len(sols) >= limit: return
        if k == len(order):
            sols.append(dict(chosen)); return
        i = order[k]; cw = words[i]
        for pw in cands[i]:
            f2, v2, ok = dict(fwd), dict(inv), True
            for c, p in zip(cw, pw):
                if f2.get(c, p) != p or v2.get(p, c) != c: ok = False; break
                f2[c] = p; v2[p] = c
            if ok:
                chosen[i] = pw; rec(k + 1, f2, v2, chosen); del chosen[i]
    rec(0, {}, {}, {})
    return sols

def solve_timed(words, cands, wild, limit, tlimit):
    """MRV + forward checking. Returns (solutions, timed_out)."""
    idx = [i for i in range(len(words)) if i not in wild]
    sols = []; t0 = time.time(); state = {'timeout': False, 'nodes': 0}
    def consistent(cw, pw, fwd, used):
        loc = {}
        for c, p in zip(cw, pw):
            m = fwd.get(c)
            if m is None:
                if p in used and loc.get(c) != p: return False
                if loc.setdefault(c, p) != p: return False
            elif m != p: return False
        return True
    def rec(dom, fwd, used, chosen):
        if len(sols) >= limit or state['timeout']: return
        state['nodes'] += 1
        if state['nodes'] % 2000 == 0 and time.time() - t0 > tlimit: state['timeout'] = True; return
        if not dom: sols.append(dict(chosen)); return
        i = min(dom, key=lambda k: len(dom[k]))
        rest = {k: v for k, v in dom.items() if k != i}
        for pw in dom[i]:
            f2 = dict(fwd); u2 = set(used)
            for c, p in zip(words[i], pw):
                f2[c] = p; u2.add(p)
            nd = {}
            ok = True
            for k, lst in rest.items():
                f = [w for w in lst if consistent(words[k], w, f2, u2)]
                if not f: ok = False; break
                nd[k] = f
            if ok:
                chosen[i] = pw; rec(nd, f2, u2, chosen); del chosen[i]
            if len(sols) >= limit or state['timeout']: return
    rec({i: list(cands[i]) for i in idx}, {}, set(), {})
    return sols, state['timeout']

if __name__ == '__main__':
    top, web2 = load_dicts()
    freq = dict(load_words(60000))
    out = {}
    for dname, dic in (('top60k', top), ('web2', web2)):
        cands = candidates(CT_WORDS, dic)
        out[dname] = {'n_candidates': {w: len(c) for w, c in zip(CT_WORDS, cands)},
                      'aquantana_matches': cands[-1][:20], 'runs': []}
        print(dname, out[dname]['n_candidates'], flush=True)
        zero = [i for i, c in enumerate(cands) if not c]
        print('  words with NO pattern match:', [CT_WORDS[i] for i in zero], flush=True)
        for K in (1, 2):
            others = [i for i in range(12) if i not in zero]
            need = len(zero)
            if K < need: continue
            for extra in itertools.combinations(others, K - need):
                wild = set(zero) | set(extra)
                sols, to = solve_timed(CT_WORDS, cands, wild, 2000, 60)
                def fs(sol): return sum(math.log(freq.get(w, 1)) for w in sol.values())
                best = sorted(sols, key=fs, reverse=True)[:3]
                rec = dict(K=K, wild=[CT_WORDS[i] for i in sorted(wild)], n=len(sols), capped=len(sols) >= 2000,
                           timeout=to, best=[[sol.get(i, '?' * len(CT_WORDS[i])) for i in range(12)] for sol in best])
                out[dname]['runs'].append(rec)
                print(f"  K={K} names={rec['wild']} solutions={len(sols)}{'+' if rec['capped'] else ''}{' (timeout)' if to else ''}", flush=True)
        json.dump(out, open('out_monosub_csp.json', 'w'), indent=1)
