"""Best columnar-transposition decryption per key width (SA restarts, parallel), printed (85) vs corrected (84)."""
import json, random, os
from multiprocessing import Pool
from cipher import B, B_FIXED, B_KEY_ORDER
TEXTS = {"printed_85": B, "corrected_84": B_FIXED}
def job(args):
    label, k, dname, seed = args
    import columnar_lib as L
    random.seed(seed); L.set_ct(TEXTS[label])
    fn = L.dec_cols if dname == "dec" else L.enc_cols
    b = max((L.sa(k, fn) for _ in range(5)), key=lambda x: x[0])
    return {"text_label": label, "k": k, "dir": dname, "score": round(b[0] / (len(TEXTS[label]) - 3), 3), "key": b[1], "text": fn(b[1])}
if __name__ == "__main__":
    jobs = [(lab, k, dn, 1935 + 100 * k + (dn == "enc")) for lab in TEXTS for k in range(2, 26) for dn in ("dec", "enc")]
    with Pool(os.cpu_count()) as p: rows = p.map(job, jobs)
    import columnar_lib as L
    L.set_ct(B_FIXED); true = L.dec_cols(B_KEY_ORDER)
    out = {"rows": rows, "true_key_score_corrected": round(L.sc(true) / (len(B_FIXED) - 3), 3)}
    json.dump(out, open("../results_width_scan.json", "w"), ensure_ascii=False, indent=1)
    for lab in TEXTS:
        for r in sorted([r for r in rows if r["text_label"] == lab], key=lambda r: -r["score"])[:3]:
            print(lab, r["k"], r["dir"], r["score"], r["text"])
    print("true", out["true_key_score_corrected"])
