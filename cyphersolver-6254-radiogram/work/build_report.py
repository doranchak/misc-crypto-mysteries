"""Assemble ../index.html from report_template.html and the result files.
Run after decode590.py and reading.py."""
import csv, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RES = ROOT / "results"
SRC = ROOT / "src" / "swet1921"


def main():
    d = json.loads((RES / "decode590.json").read_text(encoding="utf-8"))
    words = json.loads((RES / "reading.json").read_text(encoding="utf-8"))
    lines = []
    for line in (HERE / "cipher_590.txt").read_text().splitlines():
        if line.startswith("L"):
            lines.append(line.split(":", 1)[1].split())
    bank = {}
    for r in csv.DictReader(open(SRC / "pool.tsv"), delimiter="\t"):
        bank[r["code"]] = [int(x) for x in r["order"].split()]
    bank["090"] = d["order090"]
    bank["090b"] = d["order090b"]
    data = {
        "lines": lines, "typed": d["typed"], "final": d["final"], "pairs": d["pairs"],
        "resolved": d["resolved"], "emended": d["emended"], "key": d["key"],
        "decimal": d["decimal"], "o090": d["order090"], "o090b": d["order090b"],
        "fill": d["fill"], "ind": d["indicators"], "words": words, "bank": bank,
        "literal_typed": (RES / "literal_typed.txt").read_text(encoding="utf-8").strip(),
        "literal_final": (RES / "literal_final.txt").read_text(encoding="utf-8").strip(),
    }
    tpl = (HERE / "report_template.html").read_text(encoding="utf-8")
    html = tpl.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False))
    for name in ("controls.txt", "swapsearch.txt", "word_counts.txt", "reading_ru.txt"):
        html = html.replace("{{" + name + "}}", (RES / name).read_text(encoding="utf-8").strip()
                            .replace("&", "&amp;").replace("<", "&lt;"))
    sec = ROOT / "swet_open" / "results" / "section12.html"
    html = html.replace("<!--SWET_OPEN-->", sec.read_text(encoding="utf-8") if sec.exists() else "")
    cnt = ROOT / "swet_open" / "results" / "counts.html"
    html = html.replace("<!--SWET_COUNTS-->", cnt.read_text(encoding="utf-8").strip() if cnt.exists() else "")
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print("index.html", len(html))


if __name__ == "__main__":
    main()
