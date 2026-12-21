"""Summarise the open-SWET survey: swet_open/results/summary.tsv, summary.json and the
HTML fragment section12.html that build_report.py inserts into index.html.

Inputs: swet_open/entries.json (catalogue metadata), transcripts/*.txt, results/bank.json,
results/fresh/*.json, results/notes.json (hand-written gists and statuses, optional),
results/bank_controls.json and results/fresh/*.ctl*.json (controls).
"""
import glob
import html
import json
import re
from pathlib import Path

import swet
import swet_batch as sb

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OPEN = ROOT / "swet_open"
RES = OPEN / "results"

READ, PART = -2.45, -2.85          # bank thresholds (null max over 48 controls: see bank_controls.json)
FREAD, FPART = -2.45, -2.80        # fresh thresholds (null max over 8 width searches: see fresh/*.ctl*)
LREAD = -2.85                      # Latin-table trigram score (German readings -2.4..-2.8; next best -2.93, garble)


# Original scans: CAW-WBH I.301.8.660 parts 1-5, Wayback Machine copies of the archive's PDFs
# (the URLs the cyphersolver catalogue cites). Each PDF is 140-150 MB.
SCAN = {
    "1": "https://web.archive.org/web/20200703132533id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_660_1.pdf",
    "2": "https://web.archive.org/web/20200704063402id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_660_2.pdf",
    "3": "https://web.archive.org/web/20200703190748id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_660_3.pdf",
    "4": "https://web.archive.org/web/20200704084659id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_660_4.pdf",
    "5": "https://web.archive.org/web/20200703135346id_/https://wbh.wp.mil.pl/c/pages/atts/2020/6/I_301_8_660_5.pdf",
}


def scan_pages(i, entry):
    """[(part, page)] for an entry: the pages each transcript says it was read from
    (meta: source=CAW I.301.8.660/<part> ... PDF p(p). a[-b]), else the catalogue's page list."""
    out = []
    for f in (OPEN / "transcripts" / f"{i}.txt", OPEN / "transcripts" / f"{i}b.txt"):
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.startswith("meta: source="):
                continue
            text = re.sub(r"\([^)]*\)", " ", line.split("=", 1)[1]).split(";")[0]
            text = re.sub(r"\b(lower|upper|top|bottom|middle)\b", " ", text)
            for seg in re.split(r"(?=660/[1-5])", text)[1:]:
                part = seg[4]
                m = re.search(r"PDF (pp?)\.\s*(\d+(?:\s*(?:-|–|and p\.|and|\+ p\.|\+|,)\s*\d+)*)", seg)
                if not m:
                    continue
                ns = [int(x) for x in re.findall(r"\d+", m.group(2))]
                for a, b in re.findall(r"(\d+)\s*[-–]\s*(\d+)", m.group(2)):
                    if 0 < int(b) - int(a) < 6:
                        ns += range(int(a), int(b) + 1)
                for n in ns:
                    if (part, n) not in out:
                        out.append((part, n))
            break
    if not out:
        for pg in entry.get("pages", []):
            part, n = pg.split("_")[1], int(pg.split("_")[2])
            if (part, n) not in out:
                out.append((part, n))
    return out


def scan_links(pages, catalogue=()):
    def fmt(pp):
        parts = {}
        for part, n in pp:
            parts.setdefault(part, []).append(n)
        return "<br>".join(f'{part}: ' + " ".join(f'<a href="{SCAN[part]}#page={n}">{n}</a>' for n in sorted(ns))
                           for part, ns in parts.items())
    used = {tuple(x) for x in pages}
    extra = []
    for pg in catalogue:
        part, n = pg.split("_")[1], int(pg.split("_")[2])
        if (part, n) not in used and (part, n) not in extra:
            extra.append((part, n))
    out = fmt(pages)
    if extra:
        out += ('<br><span class="muted" title="in the catalogue\'s page list, not named as a source in the transcript">'
                'cat. ' + fmt(extra) + '</span>')
    return out


def esc(s):
    return html.escape(str(s), quote=True)


def load(p, default):
    return json.loads(Path(p).read_text(encoding="utf-8")) if Path(p).exists() else default


def structural(path):
    p = sb.parse(path)
    if p is None:
        return {}
    b = p["body"]
    out = dict(opener=p["opener"], groups=len(b), unknown=sum(f.count("?") for f in b))
    if len(b) >= 14:
        ind = swet.indicators(b)
        out.update(ind={k: ind[k] for k in "acebx" if k in ind},
                   agree_order=ind["a"] in (ind["b"], ind["e"]), agree_len=ind["c"] in (ind["e"], ind["b"]))
    return out


def verdict(bank, fresh, notes):
    if notes.get("status"):
        return notes["status"]
    bb = (bank or {}).get("best") or []
    b0 = bb[0] if bb else None
    lat = (bank or {}).get("latin")
    if b0 and b0["lm"] >= READ:
        return "read (bank order)"
    if lat and lat["score"] >= LREAD:
        return "read (Latin table, German)" if lat["lang"] == "de" else "read (Latin table, French)"
    fr = (fresh or {}).get("results") or []
    f0 = fr[0] if fr else None
    if f0 and f0["lm"][0] >= FREAD:
        return "read (new order)"
    if b0 and b0["lm"] >= PART:
        return "read in part (bank order)"
    if f0 and f0["lm"][0] >= FPART:
        return "read in part (new order)"
    return "not read"


def main():
    E = load(OPEN / "entries.json", {})
    ents, excluded = E.get("entries", {}), E.get("excluded", {})
    bank = load(RES / "bank.json", {})
    for k, r in load(RES / "bank_variants.json", {}).items():
        if r.get("best"):
            for b in r["best"]:
                b["order_label"] = b["order_label"] + " · repeat removed"
        if r.get("latin"):
            r["latin"]["order_label"] = r["latin"]["order_label"] + " · repeat removed"
        bank[k + "v"] = r
    notes = load(RES / "notes.json", {})
    fresh = {}
    for f in glob.glob(str(RES / "fresh" / "*.json")):
        k = Path(f).stem
        if ".ctl" in k:
            continue
        fresh[k] = load(f, {})
    # joint / single searches in results/joint: one file per search, several messages each
    for f in sorted(glob.glob(str(RES / "joint" / "*.json"))):
        k = Path(f).stem
        if ".ctl" in k:
            continue
        d = load(f, {})
        if not d.get("results"):
            continue
        top = d["results"][0]
        for j, path in enumerate(d["paths"]):
            mid = Path(path).stem
            rec = dict(paths=[path], lengths=[d["lengths"][j]], fills=[d["fills"][j]], search=k,
                       results=[dict(pair_score=top["pair_score"], lm=[top["lm"][j]], width=top["width"],
                                     order=top["order"], texts=[top["texts"][j]])])
            old = fresh.get(mid)
            if old is None or old["results"][0]["lm"][0] < rec["results"][0]["lm"][0]:
                fresh[mid] = rec
    rows = []
    ids = sorted(set(list(ents.keys()) + ["6254", "6341"]), key=lambda x: int(x))
    for i in ids:
        e = ents.get(i, {})
        tr = OPEN / "transcripts" / f"{i}.txt"
        n = notes.get(i, {})
        st = structural(tr) if tr.exists() else {}
        def lmb(r):
            return r["best"][0]["lm"] if r and r.get("best") else -99
        def lmf(r):
            return r["results"][0]["lm"][0] if r and r.get("results") else -99
        bk = max([bank.get(i), bank.get(i + "b"), bank.get(i + "v")], key=lmb)
        if lmb(bank.get(i + "v")) < lmb(bank.get(i)) + 0.05 and bk is bank.get(i + "v"):
            bk = bank.get(i)
        fr = max([fresh.get(i), fresh.get(i + "b")], key=lmf)
        if n.get("gist") is None and lmb(bank.get(i + "b")) > lmb(bank.get(i)):
            n = dict(n, **notes.get(i + "b", {}))
        if i == "6254":
            v = "read (bank order, 090b) - §1-11"
        elif not tr.exists():
            v = n.get("status") or "not transcribed"
        else:
            v = verdict(bk, fr, n)
        best = None
        if bk and bk.get("best"):
            best = dict(src="bank", lm=bk["best"][0]["lm"], order=bk["best"][0]["order_label"],
                        width=len(bk["best"][0]["order"]), edit=bk["best"][0]["edit"],
                        length=bk["best"][0]["length"], text=bk["best"][0]["text"])
        if fr and fr.get("results"):
            f0 = fr["results"][0]
            if best is None or f0["lm"][0] > best["lm"] + 0.05:
                best = dict(src="fresh", lm=f0["lm"][0],
                            order=f"new w{f0['width']}" + (f" ({fr['search']})" if fr.get("search") else ""),
                            width=f0["width"],
                            edit="", length=fr["lengths"][0], text=f0["texts"][0])
        lat = (bk or {}).get("latin")
        if lat and lat["score"] >= LREAD:
            best = dict(src="latin", lm=lat["score"], order=lat["order_label"] + " · Latin table",
                        width=len(lat.get("order") or []), edit=lat.get("edit", ""), length=lat.get("length"),
                        text=lat["text"])
        if i == "6254":
            e = dict(e, pages=["660_3_095"])
        rows.append(dict(id=i, title=e.get("title", ""), date=e.get("date", ""), pages=e.get("pages", []),
                         scan=scan_pages(i, e),
                         structural=st, verdict=v, best=best, latin=lat, note=n.get("gist", ""),
                         reading=n.get("reading", ""), en=n.get("en", "")))
    (RES / "summary.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(RES / "summary.tsv", "w", encoding="utf-8") as f:
        f.write("catalogue\tdate\ttitle\tscan_pages\tgroups\tindicators\tverdict\tsource\torder\tlm\tliteral_start\n")
        for r in rows:
            st, b = r["structural"], r["best"] or {}
            ind = st.get("ind", {})
            f.write(f"{r['id']}\t{r['date']}\t{r['title']}\t{' '.join(f'660/{a} p{n}' for a, n in r['scan'])}\t{st.get('groups', '')}\t"
                    f"{ind.get('a', '')}/{ind.get('c', '')}|{ind.get('e', '')}/{ind.get('b', '')}\t{r['verdict']}\t"
                    f"{b.get('src', '')}\t{b.get('order', '')}\t{b.get('lm', '')}\t{b.get('text', '')[:80]}\n")
    from collections import Counter
    cnt = Counter(r["verdict"].split(" (")[0] for r in rows)
    print(cnt)
    (RES / "section12.html").write_text(render(rows, excluded, cnt), encoding="utf-8")
    others = [r for r in rows if r["id"] != "6254"]
    c2 = Counter(r["verdict"].split(" (")[0] for r in others)
    srcs = Counter()
    for r in others:
        if r["verdict"].startswith("read") and r["best"]:
            srcs["latin" if r["best"]["src"] == "latin" else
                 "new" if (r["best"]["src"] == "fresh" or "new " in r["best"]["order"]) else "bank"] += 1
    nnew = sum(1 for l in (OPEN / "new_orders.tsv").read_text().splitlines()[1:] if l.strip())
    (RES / "counts.html").write_text(
        f"Of the {len(others)} other open entries, <b>{c2.get('read', 0)} now read</b> and <b>{c2.get('read in part', 0)} read in part</b>: "
        f"{srcs['bank']} with orders already in the edition, {srcs['new']} with {nnew} column orders recovered here, "
        f"and {srcs['latin']} German-language messages through the edition's Latin table. "
        f"{c2.get('not read', 0)} are not read, mostly because of transcription damage, and "
        f"{c2.get('not SWET', 0)} turned out not to be SWET.", encoding="utf-8")


def render(rows, excluded, cnt):
    bc = load(RES / "bank_controls.json", {})
    ctl = []
    for f in sorted(glob.glob(str(RES / "fresh" / "*.ctl*.json")) + glob.glob(str(RES / "joint" / "*.ctl*.json"))):
        d = load(f, {})
        if d.get("results"):
            ctl.append(max(d["results"][0]["lm"]))
    o = []
    o.append('<div class="card swwrap"><table class="sw"><thead><tr><th>Catalogue</th><th>Date</th><th>Catalogue title</th>'
             '<th>Scan<br><span class="small">part: PDF page</span></th><th>Groups</th><th>Indicators<br><span class="small">order/length · late</span></th><th>Outcome</th>'
             '<th>Order</th><th>Score</th><th>Decoded start / gist</th></tr></thead><tbody>')
    for r in rows:
        st, b = r["structural"], r["best"] or {}
        ind = st.get("ind", {})
        indtxt = (f"{ind.get('a', '')}/{ind.get('c', '')} · {ind.get('e', '')}/{ind.get('b', '')}" if ind else "")
        agree = "" if not ind else (" ✓" if st.get("agree_order") and st.get("agree_len") else "")
        cls = ("ok" if r["verdict"].startswith("read (") else "part" if r["verdict"].startswith("read in part")
               else "no")
        txt = r["note"] or b.get("text", "")[:90]
        link = f'<a href="swet_open/transcripts/{r["id"]}.txt">{esc(r["id"])}</a>' if st else esc(r["id"])
        if r["id"] == "6254":
            link = '<a href="#transcription">6254</a>'
        o.append(f'<tr class="{cls}"><td>{link}</td><td class="nw">{esc(r["date"])}</td>'
                 f'<td>{esc(r["title"])}</td><td class="nw small">{scan_links(r["scan"], r["pages"])}</td><td>{st.get("groups", "")}</td>'
                 f'<td class="mono nw">{esc(indtxt)}{agree}</td><td>{esc(r["verdict"])}</td>'
                 f'<td class="mono">{esc(b.get("order", ""))}</td><td class="mono">{b.get("lm", "")}</td>'
                 f'<td class="{"" if r["note"] else "mono "}small">{esc(txt)}</td></tr>')
    o.append("</tbody></table></div>")
    head = []
    head.append(f'<p class="small">Bank controls: {bc.get("n", "?")} shuffled-group copies run through the whole bank phase gave at best '
                f'{bc.get("max", "?")} (median {bc.get("median", "?")}). Fresh-search controls ({len(ctl)} full width searches on shuffled copies) '
                f'gave at best {max(ctl) if ctl else "?"}. Thresholds used: read ≥ {READ} (bank) / {FREAD} (fresh); '
                f'read in part ≥ {PART} (bank) / {FPART} (fresh), on the 5-gram score per letter.</p>')
    tot = sum(cnt.values())
    srcs = {}
    for r in rows:
        if r["verdict"].startswith("read") and r["best"]:
            k = ("German (Latin table)" if r["best"]["src"] == "latin" else
                 "new order" if (r["best"]["src"] == "fresh" or "new " in r["best"]["order"]) else "edition order")
            srcs[k] = srcs.get(k, 0) + 1
    head.insert(0, f'<p><b>Outcome.</b> Of the {tot} entries in the table (the {tot - 1} open ones and 590 itself), '
                f'<b>{cnt.get("read", 0)} read</b> and <b>{cnt.get("read in part", 0)} read in part</b>; '
                f'{cnt.get("not read", 0)} not read; {cnt.get("not SWET", 0)} turned out not to be SWET'
                + (f'; {cnt.get("not transcribed")} not transcribed' if cnt.get("not transcribed") else "") + '. '
                f'By key: ' + ", ".join(f"{v} with {k}" for k, v in sorted(srcs.items(), key=lambda x: -x[1])) + '.</p>')
    nover = sum(1 for k, v in load(RES / "notes.json", {}).items() if v.get("status") and not v["status"].startswith("not SWET"))
    head.append(f'<p class="small">Verdicts follow these bands except in {nover} cases where I read the decoded text and judged it '
                f'differently (texts with many names or numbers score low; texts with many unread digits can score high). '
                f'These cases are marked <code>status</code> in <a href="swet_open/results/notes.json">notes.json</a>. '
                f'Every row links to its transcript; the full decoded texts are in <a href="swet_open/results/summary.json">summary.json</a>.</p>')
    ex = "; ".join(f"{k}: {v}" for k, v in excluded.items())
    head.append(f'<p class="small">Not attempted ({len(excluded)}): {esc(ex)}.</p>')
    return "\n".join(head + o)


if __name__ == "__main__":
    main()
