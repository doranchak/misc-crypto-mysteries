"""Build results/*.csv|json|txt and ../index.html (from work/template.html).

Run:  /opt/homebrew/bin/python3.11 -I work/build_report.py
"""
import csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import decode as D
import fronts as F
from diagnose import expected

HERE = Path(__file__).resolve().parent.parent
RES = HERE / "results"
STUB = lambda names, chunk, high, rank: (set(), [None] * 10, list(range(10)))

msg, detail = D.decode(m6=STUB)
EXP = expected()
nmatch = sum(a == b for a, b in zip(msg, D.KNOWN))
assert nmatch == 333, nmatch

# Cards the Codemaster evidently used where our reconstruction cannot pick one.
DISC = {
    (2, 5): dict(year=2009, why="text"), (2, 6): dict(year=2014, why="text"),
    (5, 2): dict(year=2009, why="name", slip=(2012, 28, "Dustin Ackley")),
    (7, 6): dict(year=2012, why="name", slip=(2008, 37, "Martinez")),
    (25, 2): dict(year=2010, why="name", slip=(2010, 147, "Cristian Guzman")),
}
M6_CAND = {}  # (tweet, chunk) -> list of years whose letter equals the plaintext letter

minute_pos = {}
pos = 0
for r in sorted(D.TWEETS, key=lambda r: r["minute"]):
    minute_pos[r["n"]] = pos
    pos += len(r["perm"])

rows = []
for d in detail:
    t, c = d["tweet"], d["chunk"]
    r = next(x for x in D.TWEETS if x["n"] == t)
    want = EXP[(t, c)]
    msgpos = minute_pos[t] + r["perm"][c - 1] - 1
    if d["method"] == 6:
        years = [2006 + j for j in range(10) if d["chunk_text"][j] == want]
        M6_CAND[(t, c)] = years
        status, chosen_years = "method 6 (rule unknown)", years
    elif d["letter"] == want:
        status, chosen_years = "ok", [2006 + j for j in d["chosen"]]
    else:
        status, chosen_years = "discrepancy", [DISC[(t, c)]["year"]]
    rows.append(dict(tweet=t, chunk=c, card=d["card"], A=d["a"], B=d["b"] or 1, method=d["method"],
                     end="high" if d["high"] else "low", chunk_text=d["chunk_text"],
                     decoded=d["letter"], plaintext=want, status=status, message_pos=msgpos + 1,
                     years=chosen_years,
                     names=[F.front(y, d["card"]) for y in chosen_years]))

# ---- results files -------------------------------------------------------
RES.mkdir(exist_ok=True)
(RES / "decoded_message.txt").write_text(
    "Decoded by work/decode.py (methods 1-5; '?' = method 6):\n" + msg +
    f"\n\n{nmatch}/350 letters equal the published plaintext.\n\nPublished plaintext:\n" + D.KNOWN + "\n")

with open(RES / "selections.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tweet", "chunk", "card", "A", "B", "method", "end", "chunk_text", "decoded", "plaintext",
                "status", "message_pos", "years", "front_names"])
    for x in rows:
        w.writerow([x["tweet"], x["chunk"], x["card"], x["A"], x["B"], x["method"], x["end"], x["chunk_text"],
                    x["decoded"], x["plaintext"], x["status"], x["message_pos"],
                    " / ".join(map(str, x["years"])), " / ".join(x["names"])])

master = sorted(rows, key=lambda x: x["card"])
with open(RES / "master_set.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["card", "year", "front_name", "checklist_name", "letter", "status"])
    for x in master:
        for y in x["years"]:
            w.writerow([x["card"], y, F.front(y, x["card"]), F.checklist_name(y, x["card"]), x["plaintext"], x["status"]])

with open(RES / "front_names.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["card"] + [f"{y}" for y in range(2006, 2016)])
    for n in range(1, 351):
        w.writerow([n] + [F.front(y, n) for y in range(2006, 2016)])

disc_out = []
for d in detail:
    k = (d["tweet"], d["chunk"])
    if k in DISC:
        disc_out.append(dict(tweet=k[0], chunk=k[1], card=d["card"], method=d["method"],
                             end="high" if d["high"] else "low", B=d["b"] or 1, decoded=d["letter"],
                             plaintext=EXP[k], intended_year=DISC[k]["year"], cause=DISC[k]["why"],
                             slip=DISC[k].get("slip")))
(RES / "discrepancies.json").write_text(json.dumps(disc_out, indent=1))
(RES / "selections.json").write_text(json.dumps(rows, indent=1))

# ---- report data ---------------------------------------------------------
sens = []
for key, alts in F.UNCERTAIN.items():
    for i, alt in enumerate(alts[1:], 1):
        F.CHOICE[key] = i
        try:
            m2, _ = D.decode(m6=STUB)
            diff = sum(a != b for a, b in zip(m2, msg))
            n2 = sum(a == b for a, b in zip(m2, D.KNOWN))
            tag = "no change" if not diff else f"changes {diff} letter, {n2}/350"
        except ZeroDivisionError:
            tag = "no letters"
        sens.append([key[0], key[1], alts[0], alt, tag])
        F.CHOICE.pop(key)

tw = json.loads((RES / "tweets.json").read_text())
tweets = []
for r in sorted(tw["tweets"], key=lambda r: r["n"]):
    tweets.append(dict(n=r["n"], id=r["id"], et=r["edt"][:19].replace("T", " "), hour=r["hour_et"],
                       minute=r["minute"], text=r["text"], letters=r["letters"], ab=r["ab"], perm=r["perm"]))
others = [dict(id=r["id"], et=r["edt"][:19].replace("T", " "), text=r["raw"])
          for r in sorted(tw["other_tweets"], key=lambda r: r["utc"])]

DATA = dict(
    known=D.KNOWN,
    tweets=tweets,
    others=others,
    names={y: [F.front(y, n) for n in range(1, 351)] for y in range(2006, 2016)},
    full={y: [F.checklist_name(y, n) for n in range(1, 351)] for y in range(2006, 2016)},
    py=dict(decoded=msg, matches=nmatch),
    m6=[[t, c, ys] for (t, c), ys in M6_CAND.items()],
    fixes=[[y, n, v] for (y, n), v in F.FIXES.items()],
    titles={y: sorted(v) for y, v in F.TITLES.items()},
    uncertain=[[y, n, v] for (y, n), v in F.UNCERTAIN.items()],
    sens=sens,
)
tpl = (HERE / "work" / "template.html").read_text()
html = tpl.replace("/*__DATA__*/null", json.dumps(DATA, ensure_ascii=False, separators=(",", ":")))
(HERE / "index.html").write_text(html)
print(f"index.html {len(html)//1024} KB; {nmatch}/350; first card #1 {master[0]['years']} {master[0]['names']}; "
      f"last #350 {master[-1]['years']} {master[-1]['names']}")
