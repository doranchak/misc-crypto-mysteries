#!/usr/bin/env python3
"""Pull the decoding-relevant comments out of the archived r/WTF threads.
Usage: python3.11 -I work/extract_solver_comments.py results/wtf_1rxwmt_comments.json.gz results/wtf_1ro3cy_comments.json.gz > results/solver_comments.json
"""
import gzip, json, sys, datetime

IDS = {
    # update thread 1rxwmt
    "cds0cvn": "first ASCII reading of the hex",
    "cds0p0e": "hex string + ASCII",
    "cds0ttf": "Caesar +1 -> tinyurl (reply)",
    "cds0z1k": "Caesar +1 -> tinyurl (top reply)",
    "cds0xgk": "independent Caesar-25 decode, link dead",
    "cds16j8": "unsure 4b vs 46",
    "cds19v9": "it is a b, not a 6",
    "cds0fwy": "OP: HDD password protected",
    "cds0rvc": "OP: tried the decoded text (as HDD password), nothing",
    "cds3cl8": "nhl4k29 -> facebook people roulette",
    "cds6we0": "nhl6k41 -> meme wallpaper",
    "cds3jsr": "nhl5k30 now leads to this thread",
    "cds5474": "tinyurls were never set up; claimed afterwards",
    "cds80vn": "tinyurl originally unused",
    "cdsiest": "0-as-O misreading -> nhl6k4p robin poem",
    "cds5thy": "TheChosenHalfBlood summary",
    "cdssis6": "OP: keys missing",
    # original thread 1ro3cy
    "cdpakfl": "OP: SIM card SMS",
    "cdpbe8q": "OP: Cementerio Aleman",
    "cdp8sq6": "OP: going to look at the SIM",
}

def ts(t):
    return datetime.datetime.fromtimestamp(int(t), datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

out = []
for path in sys.argv[1:]:
    for c in json.load(gzip.open(path)):
        if c["id"] in IDS:
            out.append({
                "id": c["id"], "note": IDS[c["id"]], "author": c["author"],
                "time": ts(c["created_utc"]), "score": c["score"],
                "permalink": "https://www.reddit.com/r/WTF/comments/%s/_/%s/" % (c["link_id"][3:], c["id"]),
                "body": c["body"],
            })
out.sort(key=lambda c: c["time"])
json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
missing = set(IDS) - {c["id"] for c in out}
print("\nmissing:", sorted(missing), file=sys.stderr)
