"""Wilson's (1979) hand tests for placing a probable word in a Littlewood cryptogram, run by machine.
Test A (Part II sec. 5): the implied progression indices s[n+1]-s[n] must all lie in one set {I, I+1, I+4, I+5} mod 26.
Test B (Appendix, paper-strip): C_n - M_n must be 0, +-1, +-3, +-4 or +-5 mod 26, where
C_n = c[n+1]-2c[n]+c[n-1] and M_n = m[n+1]-2m[n]+m[n-1]."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def L(s): return [ord(c)-65 for c in s.upper() if c.isalpha()]
def testA(c, w, p):
    s = [(c[p+i]-w[i]) % 26 for i in range(len(w))]
    idx = {(s[i+1]-s[i]) % 26 for i in range(len(s)-1)}
    return any(idx <= {I % 26, (I+1) % 26, (I+4) % 26, (I+5) % 26} for I in range(26))
OK = {0, 1, 25, 3, 23, 4, 22, 5, 21}
def testB(c, w, p):
    for i in range(1, len(w)-1):
        C = (c[p+i+1]-2*c[p+i]+c[p+i-1]) % 26
        M = (w[i+1]-2*w[i]+w[i-1]) % 26
        if (C-M) % 26 not in OK: return False
    return True
if __name__ == '__main__':
    ct = L(open(os.path.join(HERE, '..', 'results', 'ciphertext_restored.txt')).read())
    words = ['COMMANDER','ATION','NAPOLEON','RUSSIA','FRENCH','BATTLE','KUTUZOV','MOSCOW','MILITARY','MARSHAL',
             'BORODINO','GENERAL','COSSACK','ATTACK','COLONEL','BARCLAY','BAGRATION','WITHTHE','CALCULATION']
    res = {}
    for word in words:
        w = L(word); n = len(w)
        A = [p+1 for p in range(len(ct)-n+1) if testA(ct, w, p)]
        B = [p+1 for p in range(len(ct)-n+1) if testB(ct, w, p)]
        res[word] = {'testA': A, 'testB': B, 'positions_tested': len(ct)-n+1}
        print('%-12s A: %3d survive %-40s B: %3d survive %s' % (word, len(A), str(A[:8]), len(B), str(B[:8])))
    json.dump(res, open(os.path.join(HERE, '..', 'results', 'wilson_word_tests.json'), 'w'), indent=1)
