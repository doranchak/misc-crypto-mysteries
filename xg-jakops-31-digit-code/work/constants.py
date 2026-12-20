"""Is the 31-digit string (or its reverse, or its first/last 10 digits) a run of digits of a famous constant?
Checks the first 200,000 digits of each constant."""
import mpmath
S = "3010283477292919182827789190318"
D = 200_000
mpmath.mp.dps = D + 10
consts = {"pi": lambda: mpmath.pi, "e": lambda: mpmath.e, "sqrt2": lambda: mpmath.sqrt(2),
          "sqrt3": lambda: mpmath.sqrt(3), "phi": lambda: mpmath.phi, "ln2": lambda: mpmath.log(2)}
for name, f in consts.items():
    ds = mpmath.nstr(+f(), D, strip_zeros=False).replace(".", "")
    print(name, "first %d digits: full" % D, ds.find(S), "| reversed", ds.find(S[::-1]),
          "| first 10", ds.find(S[:10]), "| last 10", ds.find(S[-10:]), flush=True)
