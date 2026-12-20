# Test the hypothesis C[i] = C[i-1] + P[i] (mod 26): difference consecutive letters and check the IC.
import sys, collections
t = open(sys.argv[1]).read()
L = [ord(c.lower())-97 for c in t if c.isascii() and c.isalpha()]
def ic(seq):
    c = collections.Counter(seq); n = len(seq)
    return sum(v*(v-1) for v in c.values())/(n*(n-1))*26
for name, f in [("c[i]-c[i-1]", lambda a,b: (b-a)%26), ("c[i-1]-c[i]", lambda a,b: (a-b)%26), ("c[i]+c[i-1]", lambda a,b: (a+b)%26)]:
    D = [f(L[i-1], L[i]) for i in range(1, len(L))]
    print(name, "IC", round(ic(D),3), "".join(chr(97+d) for d in D[:120]))
