"""Do the specks share the camera's shake?  Real insects filmed hand-held
inherit every camera jolt; dots composited onto the finished video would not.
Regress each track's frame-to-frame jerk (displacement minus its own smooth
motion) on the camera's frame-to-frame shift.  Slope ~1 = in the scene."""
import json, sys, numpy as np, cv2
g = np.load(sys.argv[1]).astype(np.float32); tracks = json.load(open(sys.argv[2]))
fps, sc = 60.0, 1920/320
cam = {}
for i in range(1, len(g)):
    (dx, dy), _ = cv2.phaseCorrelate(g[i-1], g[i]); cam[i] = (dx*sc, dy*sc)
X, Y = [], []
for tr in tracks:
    p = np.array(tr["pts"]); idx = np.round(p[:, 0]*fps).astype(int)
    ok = np.diff(idx) == 1
    d = np.diff(p[:, 1:], axis=0)[ok]; ii = idx[1:][ok]
    if len(d) < 8: continue
    # remove the insect's own smooth flight (5-frame running mean)
    k = np.ones(5)/5
    sm = np.column_stack([np.convolve(d[:, j], k, mode="same") for j in (0, 1)])
    r = (d - sm)[2:-2]; c = np.array([cam.get(int(i), (0, 0)) for i in ii])
    csm = np.column_stack([np.convolve(c[:, j], k, mode="same") for j in (0, 1)])
    cr = (c - csm)[2:-2]
    X.append(cr); Y.append(r)
X = np.vstack(X); Y = np.vstack(Y)
for j, name in ((0, "x"), (1, "y")):
    slope = np.sum(X[:, j]*Y[:, j]) / np.sum(X[:, j]**2); cc = np.corrcoef(X[:, j], Y[:, j])[0, 1]
    print(f"{name}: n={len(X)} camera-jerk sd {X[:, j].std():.2f}px  speck-jerk sd {Y[:, j].std():.2f}px  slope {slope:.2f}  corr {cc:.2f}")
# permutation null: shuffle camera jerks
rng = np.random.default_rng(1); cs = []
for _ in range(2000):
    Xp = X[rng.permutation(len(X))]
    cs.append(np.corrcoef(Xp[:, 0], Y[:, 0])[0, 1] + np.corrcoef(Xp[:, 1], Y[:, 1])[0, 1])
obs = np.corrcoef(X[:, 0], Y[:, 0])[0, 1] + np.corrcoef(X[:, 1], Y[:, 1])[0, 1]
print("sum of corr %.3f; permutation p = %.4f" % (obs, (np.sum(np.array(cs) >= obs)+1)/2001))
