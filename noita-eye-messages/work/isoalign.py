"""List repeat pairs (i,j) in message A whose pattern recurs in B at shift s:
A[i]==A[j] and B[i+s]==B[j+s]. Also literal same-value matches at shift s."""
import sys
sys.path.insert(0, '.')
from noita import load, ascii32
M = load()
def support(a, b, shifts=range(-12, 13), maxd=40):
    A, B = M[a], M[b]
    out = []
    for s in shifts:
        for i in range(len(A)):
            for j in range(i+1, min(len(A), i+maxd+1)):
                if A[i] == A[j] and 0 <= i+s < len(B) and 0 <= j+s < len(B) and B[i+s] == B[j+s]:
                    out.append((s, i, j, A[i], B[i+s]))
    return out
if __name__ == '__main__':
    for a, b in [('E4','W4'), ('E4','E5'), ('E4','E3')]:
        print(a, '->', b)
        for s, i, j, x, y in support(a, b):
            if not (s == 0 and x == y):
                print('   shift %+d  %s[%d]=%s[%d]=%d   %s[%d]=%s[%d]=%d' % (s, a, i, a, j, x, b, i+s, b, j+s, y))
