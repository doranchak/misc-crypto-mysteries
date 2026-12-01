"""Blind solve: English 5-gram simulated annealing (AZdecrypt table, the solver from
../../minecraft-art-cipher/work/homophonic_solver.py) on
 (1) the first-draft transcription of page 1 (25 symbol classes, M/N merged, lines in a wrong order),
 (2) the final transcription of all three pages, every glyph class renamed to an anonymous symbol.
The solver is told nothing about letters; it only sees which glyphs are alike."""
import random, importlib.util
spec = importlib.util.spec_from_file_location('hs', '/Users/doranchak/projects/github/misc-crypto-mysteries/minecraft-art-cipher/work/homophonic_solver.py')
hs = importlib.util.module_from_spec(spec); spec.loader.exec_module(hs)
SKIP = {'/', '|', '_', '@', '-', '#', ','}

def lines(path):
    return [l.split(':', 1) for l in open(path) if not l.startswith('#') and ':' in l]

draft_order = 'R1,R2,R3,R4,C1,C2,C3,C4,C5,B1,B2,B3,C6,C7,C8,C9'.split(',')   # order guessed before reading
D = {k.strip(): [t for t in v.split() if t not in SKIP] for k, v in lines('draft1.txt')}
draft = sum((D[k] for k in draft_order), [])
final = []
for p in ('p1.txt', 'p2.txt', 'p3.txt'):
    for head, toks in lines(p):
        final += [t for t in toks.split() if t not in SKIP]
ids = {}
anon = [ids.setdefault(t, 'g%02d' % len(ids)) for t in final]
rng = random.Random(1)
with open('solver_runs.txt', 'w') as f:
    for name, seq in (('page 1, first draft', draft), ('all three pages, final (anonymised)', anon)):
        sc, pt, key = hs.solve(seq, rng, iters=150000, restarts=6)
        f.write(f'== {name}: {len(seq)} glyphs, {len(set(seq))} classes, mean 5-gram score {sc:.1f}\n{pt}\n')
        if name.startswith('all'):
            truth = ''.join(t[0] for t in final)
            agree = sum(a == b for a, b in zip(pt, truth)) / len(pt)
            f.write(f'letters agreeing with the hand reading: {agree:.3f}\n')
            wrong = sorted({(t, pt[i]) for i, t in enumerate(final) if pt[i] != t[0]})
            f.write(f'disagreements (class -> solver letter): {wrong}\n')
        f.write('\n')
print(open('solver_runs.txt').read())
