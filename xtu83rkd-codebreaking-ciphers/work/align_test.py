# Test whether Part 1 segments are a (reversed) re-encipherment of the "Hardest to come" segments:
# count position pairs that repeat a cipher->cipher mapping, compared with shuffled controls.
import random, collections
segs = {
 'handle': ("CX R' UT Th PI CX CB Y SQ CX PI TRI CX R' PI CX Y", "O B TRI SQ Z S TRI B DEL E' S B TRI Q P SQ Z"),
 'around601': ("SQ F' V F' R' Th O Y # C' UT Y Q' F' Y", "E' B Y CX CB Q' # E' C' Q SQ B DEL B R"),
 'dashline': ("PI CX CB Y Q CB A CB CB", "TRI TRI CX TRI Y Q TRI A /"),
}
def score(pairs):
    # number of pairs whose (a,b) occurs more than once, minus conflicts
    c = collections.Counter(pairs)
    rep = sum(v for v in c.values() if v > 1)
    return rep
def run(a, b, rev_cogi=False, rev_p1=False):
    A = a.split(); B = b.split()
    if rev_cogi: A = A[::-1]
    if rev_p1: B = B[::-1]
    if len(A) != len(B): return None
    pairs = [(x, y) for x, y in zip(A, B) if x != '#']
    s = score(pairs)
    ctrl = []
    for _ in range(20000):
        Bs = [y for y in B if y != '#']; random.shuffle(Bs)
        As = [x for x in A if x != '#']
        ctrl.append(score(list(zip(As, Bs))))
    p = sum(1 for v in ctrl if v >= s) / len(ctrl)
    return s, sum(ctrl)/len(ctrl), p
for k, (a, b) in segs.items():
    for rv in (False, True):
        r = run(a, b, rev_p1=rv)
        print(k, 'P1 reversed' if rv else 'same order', r)
