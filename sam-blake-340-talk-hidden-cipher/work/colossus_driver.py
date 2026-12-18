#!/usr/bin/env python3
"""Run Sam Blake's colossus transposition solvers on the hidden 11x26 block of his
Z340-talk slides, on reversed / 260-letter variants, on shuffled-letter nulls and on
synthetic positive controls. One subprocess per job, N in parallel.

usage: colossus_driver.py SUITE [NPROC]     (SUITE names are defined in suites())
Writes logs/<job>.log (full colossus output) and results/colossus_<SUITE>.tsv
(score, recomputed quadgram score, keys, wall time, plaintext).
Prints only scores and keys.
"""
import os, sys, re, time, subprocess, shlex
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(HERE + "/..")
sys.path.insert(0, HERE)
from qscore import score as qscore

COL = "/Users/doranchak/projects/github/colossus"
BIN = BASE + "/colossus"                       # built from COL sources (see buildcmd.txt)
COMMON = (f"-ngramsize 4 -ngramfile {COL}/ngram_data/english/english_quadgrams.txt "
          f"-logprob -dictionary {COL}/OxfordEnglishWords.txt")
REAL = ["ct286", "ct286rev", "ct286col", "ct260", "ct260rev"]
NULL286 = ["null286_1", "null286_2", "null286_3"]
NULL260 = ["null260_1", "null260_2", "null260_3"]

def J(jid, typ, inp, args, common=True):
    return dict(id=jid, type=typ, inp=inp, args=args, common=common)

def suites():
    S = {}
    # --- calibration of double-columnar solvers on synthetic 286-letter ciphers ---
    syn = [f"syn_dbl_{p}_{a}_{b}" for p in ("gett", "decl", "zod")
           for a, b in ((9, 11), (12, 14), (13, 17), (16, 19), (20, 23))]
    S["cal_dc"] = [J(f"caldc_{s}", "transcol2-dc", s,
                     f"-mincols {int(s.split('_')[3])-2} -maxcols {int(s.split('_')[4])+2} "
                     f"-nrestarts 120 -nhillclimbs 30000 -seed 7") for s in syn]
    S["cal_t2"] = [J(f"calt2_{s}", "transcol2", s,
                     f"-mincols {int(s.split('_')[3])} -maxcols {int(s.split('_')[4])} "
                     f"-nrestarts 2000 -nhillclimbs 40000 -nthreads 1 -seed 7") for s in syn]
    # --- one-key and keyless families, real texts + nulls ---
    ALL = REAL + NULL286 + NULL260
    fast = []
    for x in ALL:
        fast += [J(f"rail_{x}", "railfence", x, "-mincols 2 -maxcols 143"),
                 J(f"railv_{x}", "railfence", x, "-mincols 2 -maxcols 143 -variant"),
                 J(f"route_{x}", "route", x, "-mincols 2 -maxcols 143"),
                 J(f"routev_{x}", "route", x, "-mincols 2 -maxcols 143 -variant"),
                 J(f"tpo_{x}", "transperoffset", x, "-nrestarts 500 -nhillclimbs 3000 -seed 11"),
                 J(f"tmx_{x}", "transmatrix", x, "-nrestarts 1000 -nhillclimbs 3000 -seed 11"),
                 J(f"pcol_{x}", "pcol", x, "-depth 2"),
                 J(f"st_{x}", "st", x, "-nrestarts 40 -nhillclimbs 20000 -seed 11")]
    S["fast"] = fast
    S["transcol"] = [J(f"tc_{x}_K{K:02d}", "transcol", x,
                       f"-mincols {K} -maxcols {K} -readdir both -nrestarts 300 -nhillclimbs 20000 -seed 11")
                     for x in ALL for K in range(2, 46)]
    mid = []
    for x in ALL:
        mid += [J(f"amsco_{x}", "amsco", x, "-mincols 3 -maxcols 25 -nrestarts 100 -nhillclimbs 20000 -seed 11"),
                J(f"mysz_{x}", "myszkowski", x, "-mincols 3 -maxcols 30 -nrestarts 100 -nhillclimbs 20000 -seed 11"),
                J(f"rede_{x}", "redefence", x, "-mincols 3 -maxcols 15 -nrestarts 40 -nhillclimbs 5000 -seed 11"),
                J(f"perm_{x}", "transposition", x, "-nrestarts 2000 -nhillclimbs 6000 -seed 11")]
        if x.startswith(("ct260", "null260")):
            mid.append(J(f"swag_{x}", "swagman", x, "-nrestarts 300 -nhillclimbs 6000 -seed 11"))
    S["mid"] = mid
    grid = []
    for x in ALL:
        n = 260 if "260" in x else 286
        for W in ((20, 26) if n == 260 else (22, 26)):   # rows <= 14 (Held-Karp cap)
            grid.append(J(f"tcl_{x}_W{W}", "transcol-l", x,
                          f"-mincols {W} -maxcols {W} -readdir both -readrowdir both -nrestarts 60 -nhillclimbs 20000 -seed 11"))
        grid.append(J(f"rcol_{x}", "routecol", x, "-readrowdir both -nrestarts 20 -nhillclimbs 20000 -seed 11"))
        for h, w in ((2, 2), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)):
            grid.append(J(f"tile{h}x{w}_{x}", "tile", x,
                          f"-tile {h} {w} -mincols 2 -maxcols 100 -nrestarts 40 -nhillclimbs 20000 -seed 11"))
    S["grid"] = grid
    # --- pair-merge (reads the file's line layout as the grid) ---
    PMARGS = f"-nthreads 2 -spacesngramfile {BASE}/english_spaces_sixgrams.ngbin -spacesngramsize 6"
    S["pairmerge"] = [J(f"pm_{g}", "pairmerge", g, PMARGS) for g in
                      ("grid286_26", "gridnull286_1_26", "gridnull286_2_26", "gridnull286_3_26",
                       "grid260_26", "gridnull260_1_26", "gridnull260_2_26", "gridnull260_3_26")]
    # --- position-free cribs: the seven victims' surnames (speculative content hint) ---
    CD = "-cribdrag FARADAY|JENSEN|FERRIN|MAGEAU|HARTNELL|SHEPARD|STINE"
    crib = []
    for x in ["ct286", "ct286rev", "ct286col"] + NULL286:
        crib += [J(f"cdtc_{x}_K{K:02d}", "transcol", x,
                   f"-mincols {K} -maxcols {K} -readdir both -nrestarts 200 -nhillclimbs 20000 -seed 11 {CD}")
                 for K in range(5, 31)]
        crib += [J(f"cdmysz_{x}", "myszkowski", x, f"-mincols 3 -maxcols 30 -nrestarts 60 -nhillclimbs 20000 -seed 11 {CD}"),
                 J(f"cdamsco_{x}", "amsco", x, f"-mincols 3 -maxcols 25 -nrestarts 60 -nhillclimbs 20000 -seed 11 {CD}"),
                 J(f"cdt2_{x}", "transcol2", x, f"-mincols 4 -maxcols 20 -nrestarts 4000 -nhillclimbs 30000 -seed 11 {CD}")]
    S["crib"] = crib
    # tile again, restricted to near-square grids (widths 10..26) so 4x65-type layouts cannot overfit
    S["tile_sq"] = [J(f"tsq{h}x{w}_{x}", "tile", x,
                      f"-tile {h} {w} -mincols 10 -maxcols 26 -nrestarts 60 -nhillclimbs 20000 -seed 11")
                    for x in ALL for h, w in ((2, 2), (1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2))]
    syn2 = [f"syn_dbl_{p}_{a}_{b}" for p in ("gett", "decl", "zod") for a, b in ((10, 12), (11, 13))]
    S["cal_dc2"] = ([J(f"caldc_{s}", "transcol2-dc", s,
                       f"-mincols {int(s.split('_')[3])-1} -maxcols {int(s.split('_')[4])+1} "
                       f"-nrestarts 120 -nhillclimbs 30000 -seed 7") for s in syn2] +
                    [J(f"caldcpin_{s}", "transcol2-dc", s, "-mincols 12 -maxcols 14 -nrestarts 300 -nhillclimbs 50000 -seed 7")
                     for s in ("syn_dbl_gett_12_14", "syn_dbl_decl_12_14", "syn_dbl_zod_12_14")])
    S["cal_t2"] = [j for j in S["cal_t2"] if not j["id"].endswith(("16_19", "20_23"))]
    # positive controls for the per-width transcol jobs (same settings, true width)
    S["cal_tc"] = [J(f"caltc_syn_col_{p}_{K}", "transcol", f"syn_col_{p}_{K}",
                     f"-mincols {K} -maxcols {K} -readdir both -nrestarts 300 -nhillclimbs 20000 -seed 11")
                   for p in ("gett", "decl", "zod") for K in (13, 22, 26)]
    # --- real double-columnar runs ---
    S["dc"] = [J(f"dc_{x}", "transcol2-dc", x, "-mincols 4 -maxcols 13 -nrestarts 120 -nhillclimbs 30000 -seed 7")
               for x in REAL + NULL286 + NULL260]
    S["dc_wide"] = [J(f"dcw_{x}", "transcol2-dc", x, "-mincols 12 -maxcols 24 -nrestarts 60 -nhillclimbs 20000 -seed 7")
                    for x in ("ct286", "ct286rev", "ct260", "null286_1", "null286_2", "null260_1")]
    # everything still to run after the crib suite, longest jobs first; one driver, load-gated
    S["rest"] = (S["dc"] + [j for j in S["crib"] if j["id"].startswith("cdtc_null286_3_")]
                 + S["pairmerge"] + S["transcol"])
    S["t2"] = [J(f"t2_{x}_{lo}-{hi}", "transcol2", x,
                 f"-mincols {lo} -maxcols {hi} -nrestarts 3000 -nhillclimbs 40000 -seed 7")
               for x in REAL + NULL286 + NULL260 for lo, hi in ((4, 12), (10, 16), (14, 22))]
    # --- GSK/DNA hint (Sam Blake, 2026-12-17): crib calibration on a synthetic GSK paragraph ---
    CG = "-cribdrag GOLDENSTATE"
    gc = []
    for rep in (1, 2):
        for a, b in ((12, 14), (14, 16), (16, 19)):
            sname = f"syn_dbl_gsk{rep}_{a}_{b}"
            gc.append(J(f"gcdcC_{sname}", "transcol2-dc", sname, f"-mincols {a} -maxcols {b} -nrestarts 120 -nhillclimbs 30000 -seed 7 {CG}"))
            gc.append(J(f"gct2C_{sname}", "transcol2", sname, f"-mincols {a} -maxcols {b} -nrestarts 2000 -nhillclimbs 40000 -nthreads 1 -seed 7 {CG}"))
            if (a, b) == (12, 14):
                gc.append(J(f"gcdcN_{sname}", "transcol2-dc", sname, f"-mincols {a} -maxcols {b} -nrestarts 120 -nhillclimbs 30000 -seed 7"))
    S["gsk_cal"] = gc
    # --- GSK/DNA hint: real runs with position-free cribs (GOLDENSTATE; GOLDENSTATE|DNA; ZODIAC) ---
    CRIBS = {"G": "-cribdrag GOLDENSTATE", "GD": "-cribdrag GOLDENSTATE|DNA", "Z": "-cribdrag ZODIAC"}
    gk = []
    for x in ["ct286", "ct286rev", "ct286col"] + NULL286:
        for tag, CD in CRIBS.items():
            gk += [J(f"g{tag}tc_{x}_K{K:02d}", "transcol", x,
                     f"-mincols {K} -maxcols {K} -readdir both -nrestarts 200 -nhillclimbs 20000 -seed 13 {CD}")
                   for K in range(5, 31)] if tag != "GD" else []
            gk += [J(f"g{tag}mysz_{x}", "myszkowski", x, f"-mincols 3 -maxcols 30 -nrestarts 60 -nhillclimbs 20000 -seed 13 {CD}"),
                   J(f"g{tag}amsco_{x}", "amsco", x, f"-mincols 3 -maxcols 25 -nrestarts 60 -nhillclimbs 20000 -seed 13 {CD}"),
                   J(f"g{tag}t2_{x}", "transcol2", x, f"-mincols 4 -maxcols 20 -nrestarts 4000 -nhillclimbs 30000 -seed 13 {CD}"),
                   J(f"g{tag}dc_{x}", "transcol2-dc", x, f"-mincols 4 -maxcols 13 -nrestarts 120 -nhillclimbs 30000 -seed 13 {CD}"),
                   J(f"g{tag}rcol_{x}", "routecol", x, f"-readrowdir both -nrestarts 20 -nhillclimbs 20000 -seed 13 {CD}"),
                   J(f"g{tag}rede_{x}", "redefence", x, f"-mincols 3 -maxcols 15 -nrestarts 40 -nhillclimbs 5000 -seed 13 {CD}")]
            gk += [J(f"g{tag}tcl_{x}_W{W}", "transcol-l", x,
                     f"-mincols {W} -maxcols {W} -readdir both -readrowdir both -nrestarts 60 -nhillclimbs 20000 -seed 13 {CD}")
                   for W in (22, 26)]
    gk.sort(key=lambda j: 0 if j["type"] in ("transcol2", "transcol2-dc", "amsco") else 1)   # long jobs first
    S["gsk"] = gk
    return S

def parse(out):
    lines = [l for l in out.splitlines() if l.startswith(">>>")]
    if not lines: return None
    f = [x.strip() for x in lines[-1][3:].split(",")]
    return dict(score=float(f[0]), fields=f[1:-1], pt=f[-1])

# Optional global gate: MAXLOAD=n waits until fewer than n colossus processes (from any
# driver) are running before starting a job, so several drivers can share the machine.
MAXLOAD = int(os.environ.get("MAXLOAD", "0"))
_gate = threading.Lock()
def nrunning():
    r = subprocess.run(["pgrep", "-f", BIN + " "], capture_output=True, text=True)
    return len(r.stdout.split())

def run(job):
    cmd = f"{BIN} -type {job['type']} -cipher in/{job['inp']}.txt {job['args']}"
    if job["common"]: cmd += " " + COMMON
    if MAXLOAD:
        _gate.acquire()
        while nrunning() >= MAXLOAD: time.sleep(5)
    t0 = time.time()
    p = subprocess.Popen(shlex.split(cmd), cwd=BASE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if MAXLOAD:
        time.sleep(0.5); _gate.release()
    out, _ = p.communicate()
    dt = time.time() - t0
    open(f"{BASE}/logs/{job['id']}.log", "w").write("$ " + cmd + "\n" + out)
    r = parse(out)
    keys = " | ".join(l.strip() for l in out.splitlines()
                      if re.search(r"(order:|order =|\[params\]|key:|Key:|L =|rows A|rails|route)", l))[:300]
    if r is None:
        return dict(job, cmd=cmd, rc=p.returncode, time=dt, score=None, q=None, pt="", keys=keys, fields=[])
    q = qscore(r["pt"]) if re.fullmatch(r"[A-Z]+", r["pt"]) and len(r["pt"]) > 10 else None
    return dict(job, cmd=cmd, rc=p.returncode, time=dt, score=r["score"], q=q, pt=r["pt"],
                keys=keys, fields=r["fields"])

def main():
    suite = sys.argv[1]; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    jobs = suites()[suite]
    if len(sys.argv) > 3: jobs = [j for j in jobs if re.search(sys.argv[3], j["id"])]
    os.makedirs(BASE + "/logs", exist_ok=True); os.makedirs(BASE + "/results", exist_ok=True)
    res = []
    with ThreadPoolExecutor(nproc) as ex:
        futs = [ex.submit(run, j) for j in jobs]
        for fu in as_completed(futs):
            r = fu.result()
            res.append(r)
            sc = "FAIL rc=%d" % r["rc"] if r["score"] is None else "%.3f" % r["score"]
            qq = "" if r["q"] is None else "%.3f" % r["q"]
            print(f"{r['id']:<44} {sc:>9} q={qq:>7} {r['time']:7.1f}s  {' '.join(r['fields'][:-1])[:70]}", flush=True)
    tag = suite + ("_" + re.sub(r"[^A-Za-z0-9]+", "", sys.argv[3]) if len(sys.argv) > 3 else "")
    with open(f"{BASE}/results/colossus_{tag}.tsv", "w") as fh:
        fh.write("id\ttype\tinput\tscore\tqscore\ttime_s\tfields\tkeys\tcommand\tplaintext\n")
        for r in res:
            fh.write("\t".join(str(x) for x in (r["id"], r["type"], r["inp"],
                "" if r["score"] is None else "%.3f" % r["score"], "" if r["q"] is None else "%.3f" % r["q"],
                "%.1f" % r["time"], " ".join(r["fields"][:-1]), r["keys"], r["cmd"], r["pt"])) + "\n")

if __name__ == "__main__":
    main()
