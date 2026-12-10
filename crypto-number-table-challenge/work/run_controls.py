"""Run the blind SA solver (sa.c) on the control ciphers and on the challenge.
Success = the best key of a restart decrypts the whole cipher to the right letter string.
usage: python run_controls.py SA_BINARY EN5_BIN [RESTARTS ITERS]
Writes results/blind_controls.json.
"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from data import decrypt, CIPHER

SA, LM = sys.argv[1], sys.argv[2]
RESTARTS = int(sys.argv[3]) if len(sys.argv) > 3 else 16
ITERS = int(sys.argv[4]) if len(sys.argv) > 4 else 2000000
CDIR = os.path.join(HERE, "..", "results", "controls")
meta = json.load(open(os.path.join(CDIR, "controls.json")))
jobs = []
for m in meta:
    ct = open(os.path.join(CDIR, m["name"] + ".txt")).read().split()
    truth = "".join(decrypt(ct, m["rowkey"], m["colkey"]))
    jobs.append((m["name"], os.path.join(CDIR, m["name"] + ".txt"), ct, truth))
jobs.append(("challenge", None, CIPHER, "".join(decrypt(CIPHER, "8231465097", "3819507246"))))


def run(args):
    (name, path, ct, truth), lpen, seed = args
    cmd = [SA, LM, "5", str(RESTARTS), str(ITERS), str(seed), "1", "0.05", "40", str(lpen)]
    if path:
        cmd.append(path)
    out = subprocess.run(cmd, capture_output=True, text=True).stdout.split("\n")
    ok = 0
    for line in out:
        if line.strip():
            _, rk, ck = line.split()
            ok += "".join(decrypt(ct, rk, ck)) == truth
    return name, lpen, ok


tasks = [(j, L, 1000 + i * 7 + L) for i, j in enumerate(jobs) for L in (0, 20, 60)]
res = {}
with ThreadPoolExecutor(max_workers=os.cpu_count()) as ex:
    for name, L, ok in ex.map(run, tasks):
        res.setdefault(name, {})[f"LPEN={L}"] = ok
        print(name, L, f"{ok}/{RESTARTS}", flush=True)
json.dump({"restarts": RESTARTS, "iters": ITERS, "results": res}, open(
    os.path.join(HERE, "..", "results", "blind_controls.json"), "w"), indent=1)
