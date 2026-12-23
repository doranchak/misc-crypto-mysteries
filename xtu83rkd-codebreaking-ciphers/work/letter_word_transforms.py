# For the all-Latin-letter words of "Hardest to come" (cogi3w), try letter transforms x Caesar shifts and
# count how many become dictionary words (only scores printed).
words_needed = ["YLB", "VL", "IL"]          # whole words made only of normal letters
dic = [w.strip().upper() for w in open('/private/tmp/claude-501/s/355975827474/scratchpad/count_1w.txt').read().split()[0::2][:20000]]
top = set(dic[:20000])
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def wrap_pos(c):
    n = A.index(c); return ((n % 7 + 2) % 7, n // 7)  # col (a=0), row
def std_from_wrap(c):  # read wrap-grid coordinate in the standard A1=A grid
    col, row = wrap_pos(c); n = row * 7 + col; return A[n] if n < 26 else '?'
def wrap_from_std(c):
    n = A.index(c); col, row = n % 7, n // 7
    for x in A:
        if wrap_pos(x) == (col, row): return x
    return '?'
keypad = {'A':'C','B':'B','C':'A','D':'F','E':'E','F':'D','G':'I','H':'H','I':'G','J':'L','K':'K','L':'J','M':'O','N':'N','O':'M','P':'S','Q':'R','R':'Q','S':'P','T':'V','U':'U','V':'T','W':'Z','X':'Y','Y':'X','Z':'W'}
T = {'id': lambda c: c, 'atbash': lambda c: A[25 - A.index(c)], 'std<-wrap': std_from_wrap, 'wrap<-std': wrap_from_std, 'keypad-mirror': lambda c: keypad[c]}
res = []
for tn, f in T.items():
    for k in range(26):
        out = []
        for w in words_needed:
            s = ''.join(f(c) for c in w)
            s = ''.join(A[(A.index(c) + k) % 26] if c != '?' else '?' for c in s)
            out.append(s)
        hits = sum(1 for s in out if s in top)
        res.append((hits, tn, k, ' '.join(out)))
res.sort(reverse=True)
for r in res[:8]: print(r)
