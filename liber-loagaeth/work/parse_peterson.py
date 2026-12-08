#!/usr/bin/env python3
"""Parse Joseph H. Peterson's Liber Loagaeth transcription (esotericarchives.com/dee/sl3189.htm)
into structured JSON: one record per leaf side with its title line and table rows.

Usage: python3 parse_peterson.py <sl3189.htm (latin-1)> <out.json>

Cell model: every table row becomes a list of cells. A cell is a dict
  {"ch": letter or digit as written (case kept),
   "acc": True if Peterson marks a stress accent on it,
   "mac": True if a macron (abbreviation stroke) is marked,
   "ori": orientation mark for the 'series' leaves: "" upright, "/" slanted 45 deg clockwise,
          "~" rotated 135 deg counter-clockwise, "`" (third orientation used on 27b-28b),
   "q":   True if Peterson put a '?' next to it,
   "ins": True if the cell is part of a coloured/bold insertion (capital words, numbers)}
and word boundaries (the '.', ',' ':' ';' Peterson prints between letters) are stored as
the index of the cell that starts a new word.
"""
import html
import json
import re
import sys
import unicodedata

ACC = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ý": "y",
       "à": "a", "ÿ": "y", "ä": "a", "ë": "e", "ö": "o", "ü": "u"}


def leaf_sections(s):
    """Return list of (leaf_id, start, end) using the leaf anchors."""
    pat = re.compile(r'(?:<H\d id=(l\d+[ab])>|<A NAME="(l\d+[ab])">|<A NAME="(s[1-4])">)', re.I)
    marks = [(m.group(1) or m.group(2) or m.group(3), m.start()) for m in pat.finditer(s)]
    out = []
    for i, (lid, st) in enumerate(marks):
        en = marks[i + 1][1] if i + 1 < len(marks) else len(s)
        out.append((lid, st, en))
    return out


def clean_line(line):
    """Strip row-number red fonts and tags; keep insertion flag via markers."""
    line = re.sub(r'<font color=red>\s*\d*\s*</font>', ' ', line, flags=re.I)
    # mark coloured / bold insertions with \x01 ... \x02
    line = re.sub(r'<(?:font color=blue|B)>', '\x01', line, flags=re.I)
    line = re.sub(r'</(?:font|B)>', '\x02', line, flags=re.I)
    line = re.sub(r'<!--.*?-->', '', line)
    line = re.sub(r'[\[(]sic[\])]', ' ', line)
    line = line.replace('///', ' ')
    line = re.sub(r'<[^>]+>', '', line)
    line = html.unescape(line)
    return line


def cells_from_plain(line):
    """Standard rows: letters separated by spaces; .,:; between letters mark word breaks."""
    cells, starts = [], []
    ins = False
    pending_break = False
    for ch in line:
        if ch == '\x01':
            ins = True
            continue
        if ch == '\x02':
            ins = False
            continue
        if ch == '́':  # combining acute -> accent on previous letter
            if cells:
                cells[-1]["acc"] = True
            continue
        if ch == '̄':
            if cells:
                cells[-1]["mac"] = True
            continue
        if ch in '.,:;':
            pending_break = True
            continue
        if ch == '?':
            if cells:
                cells[-1]["q"] = True
            continue
        if ch in "'\u2019":
            if cells:
                cells[-1]["apo"] = True
            continue
        if ch.isspace():
            continue
        base = ch
        acc = False
        mac = False
        if ch in ACC:
            base, acc = ACC[ch], True
        elif ch == 'ā':  # a with macron
            base, mac = 'a', True
        elif not ch.isalnum():
            # unknown symbol: keep it as its own cell but flag
            pass
        if pending_break and cells:
            starts.append(len(cells))
        pending_break = False
        cells.append({"ch": base, "acc": acc, "mac": mac, "ori": "", "q": False, "ins": ins})
    return cells, starts


def cells_from_series(line):
    """Series rows (26b-28b): 'N.' prefix then tokens with orientation marks / ~ ` before letters."""
    line = line.replace('\x01', '').replace('\x02', '')
    line = re.sub(r'^\s*\d+\.\s?', '', line)
    cells = []
    ori = ""
    for ch in line:
        if ch in '/~`':
            ori = ch
            continue
        if ch.isspace() or ch in '\x01\x02':
            continue
        if ch == '́':
            if cells:
                cells[-1]["acc"] = True
            continue
        base, acc = (ACC[ch], True) if ch in ACC else (ch, False)
        cells.append({"ch": base, "acc": acc, "mac": False, "ori": ori, "q": False, "ins": False})
        ori = ""
    return cells, []


def parse(s):
    leaves = []
    for lid, st, en in leaf_sections(s):
        sec = s[st:en]
        rec = {"id": lid, "rows": [], "starts": [], "format": None, "notes": []}
        # title: first H4 after anchor, or the line right after the anchor (later leaves)
        m = re.search(r'<H4>(.*?)</H4>', sec[:3000], re.S | re.I)
        ma = re.match(r'<A NAME="l\d+[ab]">\[LEAF \w+\]\s*([^<]+)', sec, re.I)
        if ma and ma.group(1).strip():
            rec["title"] = re.sub(r'\s+', ' ', html.unescape(ma.group(1))).strip()
        elif m:
            rec["title"] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip()
        else:
            m2 = re.search(r'</A>\s*<P>\s*(.*?)(?:</FONT>|<P>|<PRE)', sec[:3000], re.S | re.I)
            if m2:
                rec["title"] = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m2.group(1)))).strip()
        pres = re.findall(r'<PRE[^>]*>(.*?)</PRE>', sec, re.S | re.I)
        centers = re.findall(r'<CENTER>(.*?)</CENTER>', sec, re.S | re.I)
        if lid in ('l1a', 'l1b'):
            rec["format"] = "words"  # leaves 1a/1b are word texts, handled separately
        if pres:
            body = pres[-1] if lid != 'l1b' else pres[0]
            lines = body.split('\n')
            series = any(re.match(r'^\s*(?:<FONT SIZE=2>)?\s*\d+\.\s?[/~`]?[a-zA-Z]?[/~`]', ln) for ln in lines)
            rec["format"] = rec["format"] or ("series" if series else "grid")
            for ln in lines:
                if re.search(r'FONT COLOR=#FF0000|FONT=COLOR', ln, re.I) and not re.search(r'[a-z]\s[a-z]\s[a-z]', ln):
                    continue
                c = clean_line(ln)
                if re.fullmatch(r'[\s\d\x01\x02]*', c):
                    continue  # column ruler / blank
                if series:
                    cells, starts = cells_from_series(c)
                else:
                    cells, starts = cells_from_plain(c)
                if cells:
                    rec["rows"].append(cells)
                    rec["starts"].append(starts)
        elif centers and not lid.startswith('s'):
            rec["format"] = "diagonal"
            for c in centers:
                c = clean_line(c)
                cells, starts = cells_from_plain(c)
                if cells:
                    rec["rows"].append(cells)
                    rec["starts"].append(starts)
        # editor notes (short) for context
        for nm in re.finditer(r'(?:Note|NOTE)[^<]{0,300}', sec):
            rec["notes"].append(re.sub(r'\s+', ' ', html.unescape(nm.group(0)))[:300])
        leaves.append(rec)
    return leaves


def main():
    src, out = sys.argv[1], sys.argv[2]
    s = open(src, encoding='latin-1').read()
    s = s.replace('\r\n', '\n')
    leaves = parse(s)
    json.dump(leaves, open(out, 'w'), ensure_ascii=False)
    for rec in leaves:
        lens = [len(r) for r in rec["rows"]]
        bad = [(i + 1, n) for i, n in enumerate(lens) if n != 49]
        print(rec["id"], rec.get("format"), "rows", len(lens), "cells", sum(lens),
              "non49", bad[:8], ("..+%d" % (len(bad) - 8)) if len(bad) > 8 else "", "|", rec.get("title", "")[:40])


if __name__ == '__main__':
    main()
