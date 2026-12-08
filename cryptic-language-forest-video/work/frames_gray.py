"""Pipe grayscale frames of a time window out of ffmpeg into a .npy stack."""
import sys, subprocess, numpy as np
V, t0, t1, W, H, fps, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6], sys.argv[7]
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(t0), "-to", str(t1), "-i", V,
       "-vf", f"fps={fps},scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"]
raw = subprocess.run(cmd, capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, H, W)
np.save(out, a); print(a.shape)
