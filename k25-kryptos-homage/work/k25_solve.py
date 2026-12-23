"""Decrypt all K+25 sections and verify by re-encrypting K4 from the recovered plaintext."""
import sys, json; sys.path.insert(0, 'work')
from k25lib import *
U = keyed('UNMASKED')          # UNMASKEDBCFGHIJLOPQRTVWXYZ
u = U.index; s = AZ.index

def k4_decrypt(ct):
    D, P = ct[0::2], ct[1::2]
    out = ''
    for k in range(1, len(D)):
        S = U[(s(D[k-1]) + s(D[k])) % 26]                    # even plaintext letter: tableau cell (row D[k-1], col D[k])
        T = U[(u(P[k]) + u(P[k-1]) - u(S)) % 26]             # odd plaintext letter
        out += T + S
    return out

def k4_encrypt(pt, primer='EL'):
    D, P = [primer[0]], [primer[1]]
    for k in range(len(pt) // 2):
        T, S = pt[2*k], pt[2*k+1]
        D.append(AZ[(u(S) - s(D[-1])) % 26])                  # in row D[k-1] find S, take its column label
        P.append(U[(u(T) + u(S) - u(P[-1])) % 26])            # K1-style Quagmire III of T keyed by S, minus previous pale
    return ''.join(d + p for d, p in zip(D, P))

if __name__ == '__main__':
    res = {}
    res['K1'] = tab_decrypt(K1, 'QUADRIPARTITE', U)
    res['K2'] = playfair_decrypt(K2, 'VOCABULARY')
    res['K3'] = tab_decrypt(K3, 'WELTANSCHAUUNG', U)
    res['K4'] = k4_decrypt(K4)
    assert tab_encrypt(res['K1'], 'QUADRIPARTITE', U) == K1
    assert tab_encrypt(res['K3'], 'WELTANSCHAUUNG', U) == K3
    assert k4_encrypt(res['K4'], K4[:2]) == K4, 'K4 round trip failed'
    for k, v in res.items(): print(k, len(v), 'letters')
    json.dump(res, open('results/plaintexts.json', 'w'), indent=1)
    print('round trips OK')
