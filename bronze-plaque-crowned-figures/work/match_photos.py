"""Check that the Reddit photo and the Barnes Foundation photo show the same object.

SIFT keypoints + ratio test + RANSAC homography. Prints match/inlier counts and the
homography (Reddit coords -> Barnes coords). Also writes an aligned overlay image.
Usage: python3.11 match_photos.py REDDIT_JPG BARNES_JPG OUT_DIR
"""
import sys, json
import cv2, numpy as np

red_p, bar_p, out = sys.argv[1:4]
A = cv2.imread(red_p, cv2.IMREAD_GRAYSCALE)
B = cv2.imread(bar_p, cv2.IMREAD_GRAYSCALE)
# work on the plaque region of the Reddit photo, at reduced scale for speed
sa, sb = 0.5, 0.5
Ar = cv2.resize(A, None, fx=sa, fy=sa, interpolation=cv2.INTER_AREA)
Br = cv2.resize(B, None, fx=sb, fy=sb, interpolation=cv2.INTER_AREA)
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
Ar, Br = clahe.apply(Ar), clahe.apply(Br)
sift = cv2.SIFT_create(nfeatures=20000)
ka, da = sift.detectAndCompute(Ar, None)
kb, db = sift.detectAndCompute(Br, None)
bf = cv2.BFMatcher(cv2.NORM_L2)
raw = bf.knnMatch(da, db, k=2)
good = [m for m, n in raw if m.distance < 0.75 * n.distance]
pa = np.float32([ka[m.queryIdx].pt for m in good]) / sa
pb = np.float32([kb[m.trainIdx].pt for m in good]) / sb
H, mask = cv2.findHomography(pa, pb, cv2.RANSAC, 12.0)
inl = int(mask.sum())
print(f"keypoints reddit={len(ka)} barnes={len(kb)}  ratio-test matches={len(good)}  RANSAC inliers={inl}")
# control: shuffle correspondences -> how many inliers by chance
rng = np.random.default_rng(1)
ctrl = []
for _ in range(20):
    pb2 = pb[rng.permutation(len(pb))]
    _, m2 = cv2.findHomography(pa, pb2, cv2.RANSAC, 12.0)
    ctrl.append(int(m2.sum()) if m2 is not None else 0)
print(f"control (shuffled pairs, 20 runs): max inliers={max(ctrl)}, mean={np.mean(ctrl):.1f}")
json.dump({"H_reddit_to_barnes": H.tolist(), "inliers": inl, "matches": len(good),
           "control_max": max(ctrl)}, open(f"{out}/homography.json", "w"), indent=1)
# aligned overlay of the plaque area (Reddit warped into Barnes frame)
Acol = cv2.imread(red_p); Bcol = cv2.imread(bar_p)
warped = cv2.warpPerspective(Acol, H, (Bcol.shape[1], Bcol.shape[0]))
x0, y0, x1, y1 = 700, 250, 2700, 2700
pair = np.hstack([warped[y0:y1, x0:x1], Bcol[y0:y1, x0:x1]])
pair = cv2.resize(pair, None, fx=0.3, fy=0.3, interpolation=cv2.INTER_AREA)
cv2.imwrite(f"{out}/aligned_pair.jpg", pair, [cv2.IMWRITE_JPEG_QUALITY, 82])
