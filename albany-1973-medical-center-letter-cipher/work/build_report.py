"""Build index.html from work/report_template.html: static tables (transcription, key, Z408 comparison) and the
JSON data used by the interactive decoder (glyphs, transcriptions, census name lists, Z408 font)."""
import os, sys, json, base64, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from transcription import JARL, KLAUS, MINE, FBI, DESC, LINES
from collections import defaultdict, OrderedDict

CENSUS = "/Users/doranchak/projects/github/zkc-server/data"
Z408DIR = next(d for d in (os.path.join(ROOT, "..", "zodiac-z408-last-18"), os.path.join(ROOT, "..", "..", "zodiac-z408-last-18"))
               if os.path.isdir(d))
E = html.escape

def gimg(i, h=34, cls="gi"):
    return f'<img class="{cls}" src="img/glyphs/g{i:02d}.png" alt="glyph {i}" title="glyph {i}: {E(DESC[i])}" style="height:{h}px">'

# ---------- transcription comparison table (3 lines) ----------
def trans_table():
    rows = []
    for li, (a, b) in enumerate(LINES):
        rows.append(f'<h3>Line {li+1} (glyphs {a+1}&ndash;{b})</h3><div class="tablewrap"><table class="tt">')
        rows.append("<tr><th>glyph</th>" + "".join(f"<td>{i+1}</td>" for i in range(a, b)) + "</tr>")
        rows.append("<tr><th>image</th>" + "".join(f"<td>{gimg(i+1, 30)}</td>" for i in range(a, b)) + "</tr>")
        for name, T in (("this report", MINE), ("Jarl (AZdecrypt)", JARL), ("Schmeh 2018", KLAUS)):
            cells = []
            for i in range(a, b):
                diff = name != "Jarl (AZdecrypt)" and T[i] != JARL[i] and name == "this report"
                cells.append(f'<td class="m{" hl" if diff else ""}">{E(T[i])}</td>')
            rows.append(f"<tr><th>{name}</th>" + "".join(cells) + "</tr>")
        rows.append("<tr><th>FBI 1973</th>" + "".join(f'<td class="m pt">{FBI[i] if FBI[i] != "?" else "<span class=red>&#9632;</span>"}</td>' for i in range(a, b)) + "</tr>")
        rows.append("</table></div>")
    return "\n".join(rows)

# ---------- key table (this report's transcription) ----------
def key_tables():
    s2g = OrderedDict(); s2l = defaultdict(set)
    for i, c in enumerate(MINE):
        s2g.setdefault(c, []).append(i + 1)
        if FBI[i] != "?": s2l[c].add(FBI[i])
    rows = ['<div class="tablewrap"><table class="kt"><tr><th>code</th><th>glyphs (all occurrences)</th><th>positions</th><th>letter (FBI)</th><th>Jarl code</th><th>Schmeh code</th></tr>']
    for c, gs in s2g.items():
        L = "/".join(sorted(s2l[c])) or "?"
        name_only = not s2l[c]
        jc = sorted(set(JARL[g - 1] for g in gs)); kc = sorted(set(KLAUS[g - 1] for g in gs))
        rows.append(f'<tr{" class=nameonly" if name_only else ""}><td class="m">{E(c)}</td><td>{"".join(gimg(g, 30) for g in gs)}</td>'
                    f'<td class="m small">{", ".join(map(str, gs))}</td><td class="m big">{L if not name_only else "<b class=bad>?</b> (name only)"}</td>'
                    f'<td class="m">{E(" ".join(jc))}</td><td class="m">{E(" ".join(kc))}</td></tr>')
    rows.append("</table></div>")
    l2s = defaultdict(list)
    for c, gs in s2g.items():
        for L in s2l[c]: l2s[L].append((c, gs))
    rows2 = ['<div class="tablewrap"><table class="kt"><tr><th>letter</th><th>cipher symbols (one image per symbol)</th><th>codes</th><th>homophones</th></tr>']
    for L in sorted(l2s):
        rows2.append(f'<tr><td class="m big">{L}</td><td>{"".join(gimg(gs[0], 30) for c, gs in l2s[L])}</td>'
                     f'<td class="m">{E(" ".join(c for c, _ in l2s[L]))}</td><td>{len(l2s[L])}</td></tr>')
    used = set(l2s)
    rows2.append(f'<tr><td colspan=4 class="small">Letters never seen in the decrypted part: {" ".join(sorted(set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") - used))}</td></tr>')
    rows2.append("</table></div>")
    return "\n".join(rows), "\n".join(rows2)

# ---------- Z408 comparison ----------
def z408_table():
    C = "".join(open(os.path.join(Z408DIR, "data", "z408.txt")).read().split())
    P = "".join(open(os.path.join(Z408DIR, "data", "z408-pt.txt")).read().split())
    zk = defaultdict(list)
    for c, p in zip(C, P):
        if c not in zk[p]: zk[p].append(c)
    s2l = defaultdict(set); first = {}
    for i, c in enumerate(MINE):
        if FBI[i] != "?": s2l[c].add(FBI[i]); first.setdefault(c, i + 1)
    l2a = defaultdict(list)
    for c, ls in s2l.items():
        for L in ls: l2a[L].append(first[c])
    rows = ['<div class="tablewrap"><table class="kt"><tr><th>letter</th><th>Albany symbols</th><th>Z408 symbols for the same letter</th></tr>']
    for L in sorted(l2a):
        rows.append(f'<tr><td class="m big">{L}</td><td>{"".join(gimg(g, 30) for g in l2a[L])}</td>'
                    f'<td><span class="zf">{E("".join(zk.get(L, [])))}</span></td></tr>')
    rows.append("</table></div>")
    return "\n".join(rows)

# ---------- decoder data ----------
def census():
    def load(fn, keep=lambda n: True):
        out = []
        for line in open(os.path.join(CENSUS, fn)):
            w = line.split()
            if len(w) >= 2 and keep(w[0]): out.append(f"{w[0]} {max(float(w[1]), 0.0001):g}")
        return "|".join(out)
    return {"fem": load("dist.female.first.txt"), "male": load("dist.male.first.txt"),
            "sur": load("dist.all.last.txt", lambda n: n.endswith("Y") or n.startswith("C"))}


# ---------- retouching section: numbers, per-glyph table, provenance table, viewer data ----------
RJ = json.load(open(os.path.join(ROOT, "results", "retouch_metrics.json")))
from glyph_boxes import BOXES
from align_copies import SOURCES, FRAMES
sys.path.insert(0, HERE)
from retouch_analysis import WORD_ITEMS, TWIN

def pct(x, d=1): return f"{100 * x:.{d}f}%"
def R_numbers():
    F = RJ["frames"]; L = RJ["local"]; X = RJ["extensions"]; G = RJ["glyphs"]; reg = RJ["registration"]
    n = {}
    lt = F["letter"]; ev = F["envelope"]; ci = F["cipher"]
    n["let_dev"] = pct(lt["text|LAF_P|VOI_13"]["centreline_dev_frac_gt2"]); n["let_dev_floor"] = pct(lt["text|LAF_P|LAF_K"]["centreline_dev_frac_gt2"])
    n["env_dev"] = pct(ev["address|LAF_P|VOI_E12"]["centreline_dev_frac_gt2"]); n["post_dev"] = pct(ev["postmark|LAF_P|VOI_E12"]["centreline_dev_frac_gt2"])
    n["gri_dev"] = pct(lt["text|GRI|VOI_13"]["centreline_dev_frac_gt2"])
    n["wL"] = f'{lt["text|LAF_P|VOI_13"]["width_A"]:.1f}'; n["wV"] = f'{lt["text|LAF_P|VOI_13"]["width_B"]:.1f}'
    n["wLe"] = f'{ev["address|LAF_P|VOI_E12"]["width_A"]:.1f}'; n["wVe"] = f'{ev["address|LAF_P|VOI_E12"]["width_B"]:.1f}'
    n["cvL"] = f'{lt["text|LAF_P|VOI_13"]["width_cv_A"]:.2f}'; n["cvV"] = f'{lt["text|LAF_P|VOI_13"]["width_cv_B"]:.2f}'; n["cvLe"] = f'{ev["address|LAF_P|VOI_E12"]["width_cv_A"]:.2f}'
    n["wc_let"] = f'{lt["text|LAF_P|VOI_13"]["width_corr"]:.2f}'; n["wc_env"] = f'{ev["address|LAF_P|VOI_E12"]["width_corr"]:.2f}'; n["wc_floor"] = f'{lt["text|LAF_P|LAF_K"]["width_corr"]:.2f}'
    n["matchedV"] = pct(lt["text|LAF_P|VOI_13"]["frac_B_skel_matched"]); n["matchedL"] = pct(lt["text|LAF_P|VOI_13"]["frac_A_skel_matched"])
    for key, tag in (("letter|text|LAF_P|VOI_13", "lv"), ("letter|text|LAF_P|LAF_K", "lk"), ("letter|text|GRI|VOI_13", "gv"),
                     ("envelope|address|LAF_P|VOI_E12", "ev"), ("envelope|postmark|LAF_P|VOI_E12", "pv"), ("envelope|crosshair|LAF_P|VOI_E12", "cv"),
                     ("cipher|all|LAF_C|VOI_13", "cl"), ("cipher|all|LAF_C|LAF_K", "ck")):
        v = L[key]; n[f"loc_{tag}"] = pct(v["dev_gt2_frac"]); n[f"win_{tag}"] = pct(v["cells_any_change"], 0)
        n[f"aon_{tag}"] = pct(v["A_only_frac"]); n[f"bon_{tag}"] = pct(v["B_only_frac"])
    n["ext_v_in_l"] = str(X["letter|text|LAF_P|VOI_13"]["extensions"]); n["ext_v_in_l_px"] = str(X["letter|text|LAF_P|VOI_13"]["ext_area"])
    n["ext_l_in_v"] = str(X["letter|text|VOI_13|LAF_P"]["extensions"]); n["ext_l_in_v_px"] = str(X["letter|text|VOI_13|LAF_P"]["ext_area"])
    n["ext_env_v"] = str(X["envelope|address|LAF_P|VOI_E12"]["extensions"]); n["ext_env_l"] = str(X["envelope|address|VOI_E12|LAF_P"]["extensions"])
    n["ext_gri"] = str(X["letter|text|GRI|VOI_13"]["extensions"]); n["ext_gri_px"] = str(X["letter|text|GRI|VOI_13"]["ext_area"])
    n["ext_gri_add"] = str(X["letter|text|VOI_13|GRI"]["extensions"])
    n["ext_floor"] = str(X["letter|text|LAF_P|LAF_K"]["extensions"])
    n["res_let"] = f'{reg["letter_VOI_13"]["block_resid_median"]:.2f}'; n["res_let90"] = f'{reg["letter_VOI_13"]["block_resid_p90"]:.1f}'
    n["res_ci"] = f'{reg["cipher_VOI_13"]["block_resid_median"]:.1f}'; n["res_env"] = f'{reg["envelope_VOI_E12"]["block_resid_median"]:.2f}'
    n["vnat"] = f'{RJ["voigt_native_frame_px"]["letter"]:.2f}'
    sup = lambda r: [G[i - 1]["VOI_13"]["support"] for i in r]
    n["sup_name"] = pct(sum(sup(range(1, 13))) / 12, 0); n["sup_tail"] = pct(sum(sup(range(13, 52))) / 39, 0)
    n["sup_l3"] = pct(sum(sup(range(41, 52))) / 11, 0); n["sup_min_tail"] = pct(min(sup(range(13, 52))), 0)
    n["bo_name_max"] = pct(max(G[i - 1]["VOI_13"]["B_only"] for i in range(1, 13)), 0)
    fm = lambda x: f"{100*x:.1f}%" if x >= 0.001 else f"{100*x:.2f}%"
    h = RJ["halo"]["LAF_C_closeup_px"]; n["halo"] = ", ".join(fm(b["speck"]) for b in h)
    hv = RJ["halo"]["VOI_13_native"]; n["halo_v_near"] = fm(hv[1]["speck"]); n["halo_v_far"] = fm(hv[-1]["speck"])
    S = RJ["segments"]
    def segfrac(gs, state):
        tot = sum(x["len"] for g in gs for x in S[str(g)]); return pct(sum(x["len"] for g in gs for x in S[str(g)] if x["state"] == state) / tot, 0)
    tail = [int(g) for g in S if int(g) > 12]
    n["seg_name_sup"] = segfrac(range(1, 13), "supported"); n["seg_name_uns"] = segfrac(range(1, 13), "unsupported")
    n["seg_tail_sup"] = segfrac(tail, "supported"); n["seg_tail_uns"] = segfrac(tail, "unsupported")
    z = [v["robust_z"] for v in RJ["halftone"]]; n["hz"] = f"{min(z):.1f} to +{max(z):.1f}"
    C = RJ["clones"]
    n["clone_same"] = f'{max(c["LAF_C"] for c in C if c["same_code"] and c["LAF_C"] is not None):.2f}'
    n["clone_diff"] = f'{max(c["LAF_C"] for c in C if not c["same_code"] and c["LAF_C"] is not None):.2f}'
    return n

def glyph_assess(r):
    v = r["VOI_13"]
    if v["support"] < 0.60: return "faded in Voigt", "v-r"
    if v["B_only"] > 0.10: return "Voigt shows extra ink (blobs / specks)", "v-p"
    if v["support"] >= 0.85: return "agree", "v-c"
    return "partly faded in Voigt", "v-p"

GLYPH_NOTE = {3: "Voigt shows a box with a faint centre stroke, exactly as it shows the confirmed N at 17",
              5: "interior (bar + stem) not visible in Voigt; unique symbol", 7: "circle confirmed; inner strokes only partly visible in Voigt; unique symbol",
              4: "unique symbol", 6: "upper half faint in Voigt", 10: "both copies show the extra inner stroke", 17: "diagonal only a faint stub in Voigt, yet FBI-confirmed N",
              21: "inner strokes missing in Voigt", 48: "line 3 badly faded in Voigt"}
def retouch_glyph_table():
    rows = ['<div class="tablewrap"><table class="rt" id="rtTable"><tr><th>#</th><th>Lafferty</th><th>Voigt</th><th>overlay</th><th>code</th><th>FBI</th>'
            '<th title="normalised cross-correlation of the ink maps, after a per-glyph shift of up to 5 px">NCC L&ndash;V</th>'
            '<th title="share of Lafferty\'s centreline with Voigt ink within 2 px; chance level in brackets">Voigt support</th>'
            '<th title="Lafferty ink more than 3 px from any Voigt ink">Lafferty-only</th><th title="Voigt ink more than 3 px from any Lafferty ink">Voigt-only</th>'
            '<th title="90th percentile of the distance between matched centrelines, frame px">dev p90</th>'
            '<th title="same print, two captures: Lafferty close-up vs 300-dpi scan">NCC same print</th><th>assessment</th></tr>']
    for r in RJ["glyphs"]:
        g = r["glyph"]; v = r["VOI_13"]; k = r["LAF_K"]
        a, cls = glyph_assess(r)
        note = GLYPH_NOTE.get(g, "")
        rows.append(f'<tr class="{"nameonly" if g <= 12 else ""}"><td><a href="#viewer" class="gz" data-g="{g}">{g}</a></td>'
                    f'<td><img class="gi" src="img/glyphs/g{g:02d}.png" style="height:34px" alt="glyph {g} Lafferty"></td>'
                    f'<td><img class="gi" src="img/retouch/glyphs/v{g:02d}.png" style="height:34px" alt="glyph {g} Voigt"></td>'
                    f'<td><img class="gi noinv" src="img/retouch/glyphs/o{g:02d}.png" style="height:34px" alt="glyph {g} overlay"></td>'
                    f'<td class="m">{E(r["code"])}</td><td class="m">{r["fbi"] if r["fbi"] != "?" else "&mdash;"}</td>'
                    f'<td>{v["ncc"]:.2f}</td><td style="white-space:nowrap">{100*v["support"]:.0f}% <span class="small">({100*v["chance"]:.0f}%)</span></td>'
                    f'<td>{100*v["A_only"]:.0f}%</td><td>{100*v["B_only"]:.0f}%</td><td>{v["dev_p90"]:.1f}</td><td>{k["ncc"]:.2f}</td>'
                    f'<td><span class="{cls}">{a}</span>{"<br><span class=small>" + E(note) + "</span>" if note else ""}</td></tr>')
    rows.append("</table></div>")
    return "\n".join(rows)

PROV = [
    ("LAF_P", "Lafferty", "Photo of p. 427 of Lafferty's book (2012), full page", "Dave Oranchak, April 2017 (imgur P5fr1lN, posted on the zodiackillerciphers forum)", "reference frame for the letter and envelope"),
    ("LAF_C", "Lafferty", "Close-up photo of the three cipher lines on p. 427", "Dave Oranchak, April 2017 (imgur bHQXphz); reposted full size by Nick Pelling", "reference frame for the cipher"),
    ("LAF_K", "Lafferty", "300-dpi black-and-white scan of p. 427 (PDF dated 23 Jan 2017)", "shared with Dave Oranchak in 2017 by the production company of History's <i>The Hunt for the Zodiac Killer</i>", "same print, independent capture: the floor for Lafferty vs Lafferty"),
    ("LAF_S", "Lafferty", "Schmeh 2018, <span class=mono>Albany-Zodiac.png</span> (and the cipher crop <span class=mono>Zodiac-Albany-message.png</span>)", "a resample of Oranchak's photo (4,119 matching features, residual 0.03 px)", "not independent"),
    ("VOI_13", "Voigt", "Photocopy scan, <span class=mono>albany13.jpg</span> / envelope <span class=mono>albany12.jpg</span>", "Tom Voigt's copy, posted by Mike Morford (morf13) on zodiackillersite, 2010", "the independent witness"),
    ("VOI_ZKF", "Voigt", "zodiackillerfacts.com gallery, <span class=mono>23_ab</span> / <span class=mono>23_a</span>", "same scan (ink NCC 0.99 with albany13)", "same scan"),
    ("VOI_S14", "Voigt", "Schmeh 2014, <span class=mono>Zodiac-Copy-Albany.jpeg</span>", "same scan (ink NCC 0.997)", "same scan: floor for Voigt vs Voigt"),
    ("other", "Voigt", "zodiackiller.com <span class=mono>albanyzletterbig.jpg</span>; forum attachments 2014&ndash;2021 (e.g. <span class=mono>albany2.png</span>, <span class=mono>albanyletter.png</span>)", "derivatives of the same photocopy (e.g. <span class=mono>albany2.png</span>: 4,655 matching features with Voigt, 547 with Lafferty)", "not independent"),
    ("GRI", "Grinell", "Cleaned-up version (<span class=mono>alb.jpg</span> on the forum; <span class=mono>albany-letter.png</span> on zodiacciphers.com)", "Richard Grinell, May 2017: the Voigt scan, despeckled and with strokes filled in by hand", "a known retouch: positive control"),
]
def provenance_table():
    rows = ['<div class="tablewrap"><table><tr><th>id</th><th>lineage</th><th>image</th><th>origin</th><th>role here</th></tr>']
    for k, lin, what, origin, role in PROV:
        rows.append(f'<tr><td class="m">{k}</td><td>{lin}</td><td>{what}</td><td>{origin}</td><td>{role}</td></tr>')
    rows.append("</table></div>")
    return "\n".join(rows)

LABEL = {"LAF_P": "Lafferty photo (2017)", "LAF_C": "Lafferty close-up (2017)", "LAF_K": "Lafferty 300-dpi scan",
         "VOI_13": "Voigt photocopy (2010)", "VOI_S14": "Voigt, Schmeh 2014 download", "VOI_E12": "Voigt envelope (2010)",
         "GRI": "Grinell cleanup (2017)", "GRI_E": "Grinell envelope (2017)"}
LINEAGE = {"LAF_P": "L", "LAF_C": "L", "LAF_K": "L", "VOI_13": "V", "VOI_S14": "V", "VOI_E12": "V", "GRI": "G", "GRI_E": "G"}
def viewer_data():
    sel = RJ["viewer"]["sel"]
    d = {"frames": {}, "glyphs": []}
    for f, ids in sel.items():
        imgs = {}
        for k in ids:
            b = base64.b64encode(open(os.path.join(ROOT, "results", "viewer", f"{f}_{k}.jpg"), "rb").read()).decode()
            imgs[k] = "data:image/jpeg;base64," + b
        poi = []
        if f in ("letter", "envelope"):
            for ff, name, (x0, y0, x1, y1) in WORD_ITEMS:
                if ff == f: poi.append([name.split("  ", 1)[-1].strip() if "  " in name else name[3:].strip(), x0, y0, x1, y1])
        if f == "envelope":
            poi += [["postmark (control)", 460, 35, 670, 205], ["address (control)", 300, 225, 790, 400]]
        if f == "cipher":
            poi += [["name (glyphs 1-12)", 20, 0, 1140, 200], ["line 2", 20, 170, 1800, 360], ["line 3", 20, 330, 1000, 519]]
        d["frames"][f] = {"ids": ids, "img": imgs, "labels": {k: LABEL[k] for k in ids}, "lin": {k: LINEAGE[k] for k in ids}, "poi": poi}
    for i, (x0, y0, x1, y1) in enumerate(BOXES, 1):
        d["glyphs"].append([i, round(x0 * 0.4), round(y0 * 0.4), round(x1 * 0.4), round(y1 * 0.4), MINE[i - 1], FBI[i - 1]])
    return d

data = {
    "glyphs": [{"n": i, "desc": DESC[i]} for i in range(1, 52)],
    "trans": {"MINE": MINE, "JARL": JARL, "KLAUS": KLAUS},
    "fbi": FBI, "lines": LINES, "census": census(),
}
tpl = open(os.path.join(HERE, "report_template.html"), encoding="utf-8").read()
kt, lt = key_tables()
font = base64.b64encode(open(os.path.join(Z408DIR, "font", "z340-z408-combined-font-monospaced-webfont.woff2"), "rb").read()).decode()
out = (tpl.replace("<!--TRANSCRIPTION_TABLE-->", trans_table())
          .replace("<!--KEY_TABLE-->", kt).replace("<!--LETTER_TABLE-->", lt)
          .replace("<!--Z408_TABLE-->", z408_table())
          .replace("/*DATA_JSON*/", json.dumps(data, separators=(",", ":")))
          .replace("/*ZFONT_B64*/", font)
          .replace("<!--RETOUCH_GLYPH_TABLE-->", retouch_glyph_table())
          .replace("<!--PROVENANCE_TABLE-->", provenance_table())
          .replace("/*VIEW_JSON*/", json.dumps(viewer_data(), separators=(",", ":"))))
for k, v in R_numbers().items():
    out = out.replace(f"<!--R:{k}-->", v)
import re as _re
left = _re.findall(r"<!--R:[a-z_0-9A-Z]+-->", out)
if left: print("WARNING unreplaced", sorted(set(left)))


def add_toc(html):
    """Give every h2/h3 an id and insert a clickable table of contents before section 1."""
    used = set(_re.findall(r'\bid="([^"]+)"', html))
    entries = []

    def slug(text):
        s = _re.sub(r"<[^>]+>|&[a-z]+;|&#\d+;", " ", text).lower()
        s = _re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48].strip("-") or "sec"
        base, n = s, 2
        while s in used:
            s, n = f"{base}-{n}", n + 1
        used.add(s)
        return s

    def fix(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        idm = _re.search(r'\bid="([^"]+)"', attrs)
        hid = idm.group(1) if idm else slug(inner)
        if not idm:
            attrs = f' id="{hid}"' + attrs
        entries.append((tag, hid, inner))
        return f"<{tag}{attrs}>{inner}</{tag}>"

    head, sep, body = html.partition("<h2>1. The letter</h2>")
    assert sep, "section-1 anchor not found"
    body = _re.sub(r"<(h[23])([^>]*)>(.*?)</\1>", fix, sep + body, flags=_re.S)
    items, open_sub = [], False
    for tag, hid, inner in entries:
        link = f'<a href="#{hid}">{inner}</a>'
        if tag == "h2":
            if open_sub:
                items.append("</ul></li>"); open_sub = False
            elif items:
                items.append("</li>")
            items.append(f"<li>{link}")
        else:
            if not open_sub:
                items.append("<ul>"); open_sub = True
            items.append(f"<li>{link}</li>")
    items.append("</ul></li>" if open_sub else "</li>")
    toc = ('<nav class="toc" id="contents" aria-label="Contents"><div class="label">Contents</div>\n<ol class="toc-list">'
           + "".join(items) + "</ol></nav>\n\n")
    css = ("  nav.toc{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:.7em 1.1em .8em;margin:1.4em 0 1.8em}\n"
           "  nav.toc .label{font-weight:600;color:var(--muted);text-transform:uppercase;font-size:.78em;letter-spacing:.06em;margin-bottom:.3em}\n"
           "  nav.toc ol.toc-list{list-style:none;padding-left:0;margin:0;columns:2 22em;column-gap:2.2em}\n"
           "  nav.toc ol.toc-list>li{break-inside:avoid;margin:.25em 0}\n"
           "  nav.toc ul{list-style:none;padding-left:1.1em;margin:.1em 0 .35em;font-size:.92em}\n"
           "  nav.toc ul li{margin:.08em 0}\n"
           "  nav.toc a{text-decoration:none;color:var(--blue)} nav.toc a:hover{text-decoration:underline}\n"
           "  h2[id],h3[id]{scroll-margin-top:.8em}\n"
           "  a.toc-top{font-size:.7em;font-weight:400;margin-left:.6em;text-decoration:none;color:var(--muted)}\n")
    head = head.replace("</style>", css + "</style>", 1)
    # a small "contents" back-link after every h2
    body = _re.sub(r"(<h2 [^>]*>)(.*?)(</h2>)", r'\1\2<a class="toc-top" href="#contents" title="Back to contents">&uarr; contents</a>\3',
                   body, flags=_re.S)
    return head + toc + body


out = add_toc(out)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(out)
print("index.html", len(out), "bytes")
