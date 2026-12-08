#!/usr/bin/env python3
"""Build ../index.html from template.html + transcription + results.json + thread.json.

Run analyze.py first (it writes ../results.json), then this script.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze  # noqa: E402

ROOT = os.path.join(HERE, "..")

# Text-line centres (y, in px of the 1512 x 2016 photos), from a dark-pixel row profile
# (page 2 line 18 is a short line merged with 17 in the profile and was placed by eye).
LINE_Y = {
    "1": [487, 564, 636, 704, 775, 849, 923, 1005, 1080, 1163, 1240, 1318, 1395, 1472, 1543, 1622],
    "2": [305, 374, 443, 515, 585, 659, 729, 803, 883, 974, 1054, 1130, 1201, 1278, 1357, 1436, 1497, 1532, 1609],
    "3": [288, 352, 412, 476, 545, 617, 694, 768, 837, 909, 981, 1053, 1130, 1202, 1280, 1357, 1430, 1500, 1589],
    "14": [358, 420, 488, 553, 619, 685, 748, 812, 875, 943, 1012, 1082, 1156, 1226, 1294, 1360, 1429, 1506, 1581],
}
LINE_X = {"1": (120, 1420), "2": (190, 1470), "3": (110, 1400), "14": (170, 1395)}
PHOTO = {"1": "images/photo1.jpg", "2": "images/photo2.jpg", "3": "images/photo3.jpg", "14": "images/photo4.jpg"}


def main():
    res = json.load(open(os.path.join(ROOT, "results.json")))
    pages = analyze.parse(os.path.join(HERE, "transcription.txt"))
    out_pages = []
    for pg in pages:
        lines = []
        for ln in pg["lines"]:
            items = analyze.decode_line(ln["tokens"])
            slim = []
            for it in items:
                d = {"k": it["k"]}
                for f in ("v", "p", "t"):
                    if it.get(f) not in (None, ""):
                        d[f] = it[f]
                for f in ("null", "doubt", "apo"):
                    if it.get(f):
                        d[f] = 1
                slim.append(d)
            lines.append({"n": ln["n"], "raw": " ".join(ln["tokens"]), "items": slim,
                          "plain": analyze.render(items)})
        p = pg["page"]
        assert len(LINE_Y[p]) == len(lines), (p, len(LINE_Y[p]), len(lines))
        out_pages.append({"page": p, "label": pg["label"], "head": pg["head"], "photo": PHOTO[p],
                          "ys": LINE_Y[p], "x": LINE_X[p], "lines": lines})

    thread = json.load(open(os.path.join(HERE, "thread.json")))
    data = {"pages": out_pages, "stats": res["stats"], "solver": res["solver"], "key": res["key"],
            "thread": thread["tweets"]}
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = tpl.replace("/*__DATA__*/null", blob)
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(html)
    print("wrote index.html", len(html), "bytes")


if __name__ == "__main__":
    main()
