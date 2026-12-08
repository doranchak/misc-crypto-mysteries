"""Full-resolution (4K) crops following one tracked insect, every 4th frame at 60 fps."""
import json, sys, subprocess, numpy as np, cv2
V, tracks_json, out = sys.argv[1], sys.argv[2], sys.argv[3]
t0_want = float(sys.argv[4])
tr = [r for r in json.load(open(tracks_json)) if abs(r["t0"] - t0_want) < 0.01][0]
pts = tr["pts"][::4][:9]
W, H, C = 3840, 2160, 200
tiles = []
for t, x, y in pts:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.4f}", "-i", V, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    fr = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout[:W*H*3], np.uint8).reshape(H, W, 3)
    cx, cy = int(x*2), int(y*2)
    cx0, cy0 = int(pts[0][1]*2), int(pts[0][2]*2)
    # fixed window around the track's mid-point so the insect visibly moves
    mx = int(np.mean([p[1] for p in pts])*2); my = int(np.mean([p[2] for p in pts])*2)
    x0, y0 = max(0, mx-C), max(0, my-2*C)
    crop = fr[y0:y0+4*C, x0:x0+2*C].copy()
    cv2.circle(crop, (cx-x0, cy-y0), 14, (60, 220, 255), 2)
    cv2.putText(crop, f"{t:.2f}s", (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    tiles.append(crop)
strip = np.hstack([cv2.copyMakeBorder(c, 0, 0, 0, 4, cv2.BORDER_CONSTANT, value=(30, 30, 30)) for c in tiles])
cv2.imwrite(out, strip, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(strip.shape, len(tiles))
