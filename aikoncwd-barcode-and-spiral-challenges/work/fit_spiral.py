"""Fit a logarithmic spiral r = a*exp(b*theta) to the ordered message tokens; report growth per quarter turn."""
import sys, json, math
import numpy as np
from scipy.optimize import least_squares
toks = json.load(open(sys.argv[1]))
# message chain = traced curve (first 30) + the two tokens the tracer missed at the tight end
chain_spec = [("68",82,536),("74",86,481),("74",95,426),("70",109,374),("73",130,320),("3A",156,276),("2F",186,234),
 ("2F",218,200),("69",256,162),("2E",296,134),("69",338,108),("6D",383,88),("67",434,70),("75",486,58),("72",535,53),
 ("2E",584,52),("63",632,58),("6F",676,72),("6D",727,96),("2F",770,128),("76",804,166),("55",834,211),("50",852,260),
 ("75",864,320),("59",864,387),("41",844,444),("73",806,490),("2E",756,520),("70",691,536),("6E",612,512),("67",572,454)]
def find(txt, x, y):
    c = [t for t in toks if t["text"] == txt and abs(t["cx"] - x) < 3 and abs(t["cy"] - y) < 3]
    assert len(c) == 1, (txt, x, y, c); return c[0]
pad_spec = [("00",582,378),("00",639,352),("00",682,398),("0",650,407)]   # NUL padding running on into the centre
WITH_PAD = len(sys.argv) > 3 and sys.argv[3] == "pad"
chain = [find(*s) for s in chain_spec + (pad_spec if WITH_PAD else [])]
xy = np.array([[t["cx"], t["cy"]] for t in chain])
msg = "".join(chr(int(t["text"], 16)) for t in chain)
if WITH_PAD: print("(fit includes the 3 x 00 and the lone 0 at the centre)")
print("message:", msg)
def unwrap_theta(c):
    th = np.unwrap(np.arctan2(xy[:, 1] - c[1], xy[:, 0] - c[0])); return th
def resid(p):
    cx, cy, la, b = p
    th = unwrap_theta((cx, cy)); r = np.hypot(xy[:, 0] - cx, xy[:, 1] - cy)
    return np.log(r) - (la + b * th)
best = None
for cx0 in range(450, 800, 50):
    for cy0 in range(250, 500, 50):
        for b0 in (-0.3, 0.3):
            try:
                s = least_squares(resid, [cx0, cy0, 5.5, b0])
            except Exception: continue
            if best is None or s.cost < best.cost: best = s
cx, cy, la, b = best.x
phi = (1 + 5 ** .5) / 2
q = math.exp(abs(b) * math.pi / 2)
th = unwrap_theta((cx, cy))
r = np.hypot(xy[:, 0] - cx, xy[:, 1] - cy)
fit_r = np.exp(la + b * th)
print("centre (%.1f, %.1f)  b=%.4f  growth per quarter turn %.4f (phi=%.4f)  total turn %.0f deg" % (cx, cy, b, q, phi, math.degrees(abs(th[-1] - th[0]))))
print("rms radial error px %.1f, max %.1f" % (np.sqrt(((r - fit_r) ** 2).mean()), abs(r - fit_r).max()))
# constrained fit: force b = ln(phi)/(pi/2)
bphi = math.copysign(math.log(phi) / (math.pi / 2), b)
def resid2(p): return resid([p[0], p[1], p[2], bphi])
s2 = least_squares(resid2, [cx, cy, la])
th2 = unwrap_theta(s2.x[:2]); r2 = np.hypot(xy[:, 0] - s2.x[0], xy[:, 1] - s2.x[1]); f2 = np.exp(s2.x[2] + bphi * th2)
print("golden-spiral fit (b fixed): centre (%.1f, %.1f) rms %.1f px, max %.1f px" % (s2.x[0], s2.x[1], np.sqrt(((r2 - f2) ** 2).mean()), abs(r2 - f2).max()))
steps = np.hypot(*np.diff(xy, axis=0).T)
print("token spacing px: min %.0f median %.0f max %.0f" % (steps.min(), np.median(steps), steps.max()))
json.dump({"message": msg, "tokens": [{"text": t["text"], "cx": t["cx"], "cy": t["cy"]} for t in chain],
           "free_fit": {"cx": cx, "cy": cy, "ln_a": la, "b": b, "quarter_turn_growth": q},
           "golden_fit": {"cx": s2.x[0], "cy": s2.x[1], "ln_a": s2.x[2], "b": bphi},
           "theta_range": [float(th2[0]), float(th2[-1])]}, open(sys.argv[2], "w"), indent=1)
