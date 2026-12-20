# Test keyboard-layout swaps and Caesar/Atbash on the ugperw ciphertext.
CT = """CQDT SWA MD -GMD TT-FTT
W-VTEG WHXED WLAA SWA
EDB-PW UQ-PTE-PGU PEM-CBZ
W-DTW UQ JX-MDL - VWA
M-SHT PEM-CBZ W-DTW
GM-WL-FOH-EE"""
Q = "`1234567890-=qwertyuiop[]\\asdfghjkl;'zxcvbnm,./"
LAY = {
 'qwerty': Q,
 'dvorak': "`1234567890[]',.pyfgcrl/=\\aoeuidhtns-;qjkxbmwvz",
 'colemak':"`1234567890-=qwfpgjluy;[]\\arstdhneio'zxcvbkm,./",
 'azerty': "²&é\"'(-è_çà)=azertyuiop^$*qsdfghjklmùwxcvbn,;:!",
 'workman':"`1234567890-=qdrwbjfup;[]\\ashtgyneoi'zxmcvkl,./",
 'qwertz': "^1234567890ß´qwertzuiopü+#asdfghjklöäyxcvbnm,.-",
}
def conv(s, a, b):
    A, B = LAY[a], LAY[b]
    m = {A[i]: B[i] for i in range(min(len(A), len(B)))}
    return ''.join(m.get(c, c) for c in s.lower())
for a in LAY:
    for b in LAY:
        if a != b:
            print(f'{a:8s}->{b:8s}', conv(CT, a, b).replace('\n', ' / '))
