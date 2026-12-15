"""Convert scrollmapper/bible_databases JSON (KJV Pure Cambridge Edition, ASV) into compact
JS files for the report: BIBLES[<id>] = [book][chapter][verse] strings (66 books, KJV order).
KJV keeps its pilcrows (paragraph marks); 4 verses missing in the PCE file are filled from scrollmapper KJV.json.
Sources (deleted after conversion to keep the repo small; re-download into data/ to rebuild):
  https://raw.githubusercontent.com/scrollmapper/bible_databases/master/formats/json/KJVPCE.json -> data/sm_KJVPCE.json
  https://raw.githubusercontent.com/scrollmapper/bible_databases/master/formats/json/KJV.json    -> data/sm_KJV.json
  https://raw.githubusercontent.com/scrollmapper/bible_databases/master/formats/json/ASV.json    -> data/sm_ASV.json"""
import json, os, sys, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
def books(fn):
    d = json.load(open(fn))
    return [[[re.sub(r"\s+", " ", v["text"]).strip() for v in c["verses"]] for c in b["chapters"]] for b in d["books"][:66]]
kjv = books(os.path.join(D, "sm_KJVPCE.json"))
alt = books(os.path.join(D, "sm_KJV.json"))
for bi, b in enumerate(kjv):
    for ci, c in enumerate(b):
        for vi, v in enumerate(c):
            if not v: c[vi] = alt[bi][ci][vi]
asv = books(os.path.join(D, "sm_ASV.json"))
for name, data, label in [("KJV", kjv, "King James Version (Pure Cambridge Edition text)"),
                          ("ASV", asv, "American Standard Version 1901 (American edition of the 1881/85 Revised Version)")]:
    js = ('window.BIBLES=window.BIBLES||{};BIBLES[%s]={"label":%s,"b":%s};\n' %
          (json.dumps(name), json.dumps(label), json.dumps(data, ensure_ascii=False, separators=(",", ":"))))
    open(os.path.join(D, f"bible_{name.lower()}.js"), "w", encoding="utf-8").write(js)
    print(name, len(js))
