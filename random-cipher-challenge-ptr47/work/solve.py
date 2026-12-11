"""Random Cipher Challenge (r/codes 3xfuo1, u/PTR47, 2015) -- solve + verify.

1. Split the 202 digits into 101 pairs (all 00-25) and read A=0..Z=25.
2. Scan simple numeric keystreams / chaining rules and rank them by the
   index of coincidence (IC, normalised so English ~1.73, random ~1.00).
3. The running (cumulative) sum mod 26 is the only one that gives an
   English-like IC; a Caesar shift of -4 on it reads as English.
4. Re-encrypt the plaintext forward and check that it reproduces the
   ciphertext digit for digit.

Run:  /opt/homebrew/bin/python3.11 work/solve.py > results/solve_output.txt
"""
from collections import Counter

CT = ("08030701151514191903112309061423040505122417250107102010070913021423"
      "18180320181614232024120300061308180815031305121114251109191511010901"
      "030708000815210022091423081411032519082513110003062324192011212016")
N_ = [int(CT[i:i + 2]) for i in range(0, len(CT), 2)]
L = lambda xs: ''.join(chr(65 + x % 26) for x in xs)


def ic(xs):
    c = Counter(xs)
    n = len(xs)
    return 26 * sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def main():
    n = N_
    print("digits:", len(CT), " pairs:", len(n), " max pair:", max(n), " min:", min(n))
    odd = [int(CT[i:i + 2]) for i in range(1, len(CT) - 1, 2)]
    print("pairs read at odd offset that exceed 25:", sum(x > 25 for x in odd), "of", len(odd))
    print("pairs as letters (A=0):", L(n))
    print("IC of raw pairs: %.3f" % ic(n))
    print()

    res = []
    N = len(n)
    for k in range(1, 26):
        res.append((ic([(n[i] - k * i) % 26 for i in range(N)]), "progressive key -%d*i" % k))
        res.append((ic([(n[i] - k * i * i) % 26 for i in range(N)]), "quadratic key -%d*i^2" % k))
    fib = [0, 1]
    while len(fib) < N + 5:
        fib.append(fib[-1] + fib[-2])
    for sg in (1, -1):
        res.append((ic([(n[i] - sg * fib[i]) % 26 for i in range(N)]), "Fibonacci key sign %+d" % sg))
    primes = [p for p in range(2, 2000) if all(p % q for q in range(2, int(p ** .5) + 1))]
    for sg in (1, -1):
        res.append((ic([(n[i] - sg * primes[i]) % 26 for i in range(N)]), "prime key sign %+d" % sg))
    for lag in range(1, 20):
        res.append((ic([(n[i] - n[i - lag]) % 26 for i in range(lag, N)]), "difference, lag %d" % lag))
        res.append((ic([(n[i] + n[i - lag]) % 26 for i in range(lag, N)]), "sum of neighbours, lag %d" % lag))
    cum, t = [], 0
    for x in n:
        t = (t + x) % 26
        cum.append(t)
    res.append((ic(cum), "running (cumulative) sum mod 26"))
    res.sort(reverse=True)
    print("top 8 transforms by IC (English ~1.73, random ~1.00):")
    for r in res[:8]:
        print("  %.3f  %s" % r)
    print("  (%d transforms tried)" % len(res))
    print()

    print("running sum, letters:", L(cum))
    print("Caesar shifts of the running sum that look like English (first 30 letters):")
    common = set("ETAOINSHR")
    for k in range(26):
        s = L([x - k for x in cum])
        score = sum(ch in common for ch in s) / len(s)
        if score > 0.6:
            print("  shift -%d  (ETAOINSHR share %.2f): %s..." % (k, score, s[:30]))
    pt_body = L([x - 4 for x in cum])
    print()
    print("plaintext (running sum, Caesar -4), 101 letters:")
    print(pt_body)
    print("the implied start value 0 decodes (with -4) to 'W' -> full text 'W' + above")
    print()

    pt = "W" + pt_body
    q = [(ord(c) - 65 + 4) % 26 for c in pt]
    d = [(q[i] - q[i - 1]) % 26 for i in range(1, len(q))]
    print("forward check  Caesar+4 -> A0..Z25 -> successive differences:", ''.join('%02d' % x for x in d) == CT)
    a = [25 - (ord(c) - 65) for c in pt]
    d2 = [(a[i - 1] - a[i]) % 26 for i in range(1, len(a))]
    print("forward check  Atbash -> A0..Z25 -> previous minus current:  ", ''.join('%02d' % x for x in d2) == CT)
    q2 = q[1:]
    d3 = [q2[0]] + [(q2[i] - q2[i - 1]) % 26 for i in range(1, len(q2))]
    print("forward check  (no W) Caesar+4, keep first value, differences:", ''.join('%02d' % x for x in d3) == CT)


if __name__ == "__main__":
    main()
