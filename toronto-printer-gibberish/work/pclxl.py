#!/usr/bin/env python3
"""Decode the Toronto "printer gibberish" line as a PCL XL (PCL 6) byte stream.

Steps
  1. Map each photographed glyph to its byte in the PC-8 / CP437 character set
     (the printer's default symbol set, which has glyphs for 0x01-0x1F and 0x7F).
  2. Insert the invisible bytes: NUL (0x00) prints nothing and does not advance.
  3. Tokenise the bytes as PCL XL protocol class 2.x binary (little-endian).
  4. Wrap the fragment in a minimal, complete PCL XL job (work/reconstructed.pxl)
     so a real interpreter (GhostPCL gpcl6) can check the syntax and draw it.
  5. Simulate a "text-mode" printer on that job: each 0x0C byte = form feed.

Writes work/decode.json (used by build_report.py) and work/reconstructed.pxl.
Run:  python3 -I work/pclxl.py
"""
import json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ---- 1. CP437 / PC-8 glyph table -----------------------------------------
CTRL = " ☺☻♥♦♣♠•◘○◙♂♀♪♫☼►◄↕‼¶§▬↨↑↓→←∟↔▲▼"   # 0x00-0x1F (0x00 drawn as space here)
def cp437_glyph(b):
    if b < 0x20:
        return CTRL[b]
    if b == 0x7F:
        return "⌂"
    return bytes([b]).decode("cp437")
GLYPH2BYTE = {cp437_glyph(b): b for b in range(1, 256)}

# The line as photographed, left to right once the photo is rotated upright.
# "└" = raised sans-serif box corner (0xC0); "L" = serifed capital letter (0x4C);
# "°" = raised small circle (0xF8); "╙" = double-up/single-right box piece (0xD3).
TRANSCRIPT = "☺◄¥♠☺◄₧♠└₧♠ä└☺°T⌂└°Sgaà╙└¥♠°Lk┴♥°M└♥°P¢√"

# Positions (0-based, in the glyph string) after which an invisible NUL is inferred.
NUL_AFTER = [8, 17, 24, 31]          # └|00 ₧   └|00 °S   └|00 ¥ (point x hi)   ♥|00 (uint16 hi)
PREDICTED_TAIL = [0x0C]             # length byte after "√" (0xFB): 12 bytes of points = form feed


def glyph_bytes():
    out = []
    for i, g in enumerate(TRANSCRIPT):
        out.append((GLYPH2BYTE[g], g, "seen"))
        if i in NUL_AFTER:
            out.append((0x00, "", "hidden"))
    for b in PREDICTED_TAIL:
        out.append((b, "", "predicted"))
    return out


# ---- 2. PCL XL tables (protocol class 2.x) --------------------------------
OPS = {
    0x41: "BeginSession", 0x42: "EndSession", 0x43: "BeginPage", 0x44: "EndPage",
    0x48: "OpenDataSource", 0x49: "CloseDataSource",
    0x60: "PopGS", 0x61: "PushGS", 0x62: "SetClipReplace", 0x63: "SetBrushSource",
    0x67: "SetClipIntersect", 0x68: "SetClipRectangle", 0x69: "SetClipToPage",
    0x6A: "SetColorSpace", 0x6B: "SetCursor", 0x6C: "SetCursorRel",
    0x79: "SetPenSource", 0x7B: "SetROP", 0x7F: "SetClipMode",
    0x84: "CloseSubPath", 0x85: "NewPath", 0x86: "PaintPath",
    0x9B: "LinePath", 0x9D: "LineRelPath", 0x9E: "Pie", 0xA0: "Rectangle",
}
ATTRS = {
    3: "ColorSpace", 5: "NullPen", 9: "GrayLevel", 37: "MediaSize", 40: "Orientation",
    49: "PageCopies", 76: "Point", 77: "NumberOfPoints", 80: "PointType",
    83: "ClipRegion", 84: "ClipMode", 130: "DataOrg", 134: "Measure",
    136: "SourceType", 137: "UnitsPerMeasure", 143: "ErrorReport",
}
ENUMS = {
    "ClipMode": {0: "eNonZeroWinding", 1: "eEvenOdd"},
    "ClipRegion": {0: "eInterior", 1: "eExterior"},
    "PointType": {0: "eUByte", 1: "eSByte", 2: "eUInt16", 3: "eSInt16"},
}
# data type tags: tag -> (name, struct format, element count)
DTYPES = {
    0xC0: ("ubyte", "<B", 1), 0xC1: ("uint16", "<H", 1), 0xC2: ("uint32", "<I", 1),
    0xC3: ("sint16", "<h", 1), 0xC4: ("sint32", "<i", 1), 0xC5: ("real32", "<f", 1),
    0xD0: ("ubyte_xy", "<BB", 2), 0xD1: ("uint16_xy", "<HH", 2),
    0xD3: ("sint16_xy", "<hh", 2), 0xD5: ("real32_xy", "<ff", 2),
}


def tokenize(data, start=0, leading_embedded=0):
    """Return a list of tokens {kind, off, len, text}. leading_embedded = bytes of
    embedded data already in progress at the start of the fragment."""
    toks, i = [], start
    if leading_embedded:
        pts = [struct.unpack_from("<hh", data, i + 4 * k) for k in range(leading_embedded // 4)]
        toks.append(dict(kind="data", off=i, len=leading_embedded,
                         text="embedded data (tail of previous LinePath): points " +
                              ", ".join(f"({x}, {y})" for x, y in pts), points=pts))
        i += leading_embedded
    pending_value = None
    while i < len(data):
        b = data[i]
        if b in DTYPES:
            name, fmt, n = DTYPES[b]
            size = struct.calcsize(fmt)
            if i + 1 + size > len(data):
                toks.append(dict(kind="cut", off=i, len=len(data) - i, text=f"{name} (cut off)"))
                break
            val = struct.unpack_from(fmt, data, i + 1)
            pending_value = val if n > 1 else val[0]
            toks.append(dict(kind="value", off=i, len=1 + size, text=f"{name} {pending_value}",
                             dtype=name, value=pending_value))
            i += 1 + size
        elif b == 0xF8:
            aid = data[i + 1]
            aname = ATTRS.get(aid, f"attr#{aid}")
            v = toks[-1].get("value") if toks and toks[-1]["kind"] == "value" else None
            shown = ENUMS.get(aname, {}).get(v, v) if not isinstance(v, tuple) else v
            toks.append(dict(kind="attr", off=i, len=2, text=f"attr_ubyte {aid} = {aname}",
                             attr=aname, meaning=f"{aname} = {shown}"))
            i += 2
        elif b == 0xFB:
            if i + 1 >= len(data):
                toks.append(dict(kind="cut", off=i, len=1, text="dataLengthByte (length byte not on this page)"))
                break
            n = data[i + 1]
            body = data[i + 2:i + 2 + n]
            pts = [struct.unpack_from("<hh", body, 4 * k) for k in range(len(body) // 4)]
            if body:
                toks.append(dict(kind="data", off=i, len=2 + len(body),
                                 text=f"dataLengthByte {n}: points " + ", ".join(f"({x}, {y})" for x, y in pts),
                                 points=pts))
            else:
                toks.append(dict(kind="data", off=i, len=2,
                                 text=f"dataLengthByte {n}",
                                 meaning=f"{n} bytes of point data follow, on the next sheet (0x{n:02X}"
                                         + (" = form feed)" if n == 0x0C else ")")))
            i += 2 + n
        elif b in OPS:
            toks.append(dict(kind="op", off=i, len=1, text=OPS[b]))
            i += 1
        else:
            toks.append(dict(kind="unknown", off=i, len=1, text=f"?? 0x{b:02X}"))
            i += 1
    return toks


# ---- 4. a complete job around the fragment --------------------------------
def ub(v, attr):   return bytes([0xC0, v, 0xF8, attr])
def u16(v, attr):  return bytes([0xC1]) + struct.pack("<H", v) + bytes([0xF8, attr])
def u16xy(x, y, attr): return bytes([0xD1]) + struct.pack("<HH", x, y) + bytes([0xF8, attr])

def build_job(fragment_core):
    hdr = b") HP-PCL XL;2;0;Comment reconstructed from a photo (Toronto, 2022)\n"
    s = bytearray(hdr)
    s += ub(0, 134) + u16xy(600, 600, 137) + ub(3, 143) + b"\x41"     # BeginSession (inch, 600x600)
    s += ub(0, 136) + ub(1, 130) + b"\x48"                             # OpenDataSource, little-endian
    s += ub(0, 40) + ub(0, 37) + b"\x43"                               # BeginPage portrait letter
    s += ub(1, 3) + b"\x6A"                                            # SetColorSpace eGray
    s += ub(0, 9) + b"\x63"                                            # SetBrushSource black
    s += ub(0, 5) + b"\x79"                                            # SetPenSource NullPen
    s += fragment_core
    s += u16(1, 49) + b"\x44"                                          # EndPage
    s += b"\x49\x42"                                                   # CloseDataSource, EndSession
    return bytes(s)


def text_printer(data):
    """Pages a printer would produce if it treated every byte as PC-8 text."""
    pages, line, lines = [], [], []
    for b in data:
        if b == 0x0C:
            lines.append("".join(line)); pages.append(lines); line, lines = [], []
        elif b == 0x0A:
            lines.append("".join(line)); line = []
        elif b in (0x00, 0x0D):
            continue
        else:
            line.append(cp437_glyph(b))
    lines.append("".join(line)); pages.append(lines)
    return pages


def main():
    gb = glyph_bytes()
    data = bytes(b for b, _, _ in gb)
    toks = tokenize(data, leading_embedded=12)

    # the rectangle: SetCursor point + LinePath points (seen copy = tail of previous one)
    seen_pts = toks[0]["points"]
    cursor = next(t["value"] for t in toks if t.get("dtype") == "sint16_xy")
    pts = [tuple(cursor)] + [tuple(p) for p in seen_pts]

    # core = what the page actually carried, completed: prefix (start of previous path) +
    # fragment + presumed tail (same rectangle again, then fill and restore).
    rect = b"".join(struct.pack("<hh", *p) for p in seen_pts)
    set_cursor = bytes([0xD3]) + struct.pack("<hh", *cursor) + bytes([0xF8, 76, 0x6B])
    line_path = bytes([0xC1, 3, 0, 0xF8, 77, 0xC0, 3, 0xF8, 80, 0x9B, 0xFB, 12]) + rect
    prefix = b"\x85" + set_cursor + line_path[:-12]          # NewPath, SetCursor, LinePath hdr
    seen_core = data[:-1]                                    # everything through 0xFB (length byte is predicted)
    tail = bytes([0x0C]) + rect + b"\x84\x86\x60"            # length, points, CloseSubPath, PaintPath, PopGS
    core = prefix + seen_core + tail
    job = build_job(core)
    with open(os.path.join(HERE, "reconstructed.pxl"), "wb") as f:
        f.write(job)

    # sanity: the photographed line must appear verbatim as one "page" of the text printout
    pages = text_printer(job)
    shown = "".join(g for b, g, k in gb if k == "seen")
    page_hit = [i for i, p in enumerate(pages) if p and p[0] == shown]

    out = dict(
        transcript=TRANSCRIPT,
        bytes=[dict(b=b, hex=f"{b:02X}", glyph=g, kind=k) for b, g, k in gb],
        tokens=toks, rectangle=pts,
        job_hex=job.hex(), job_len=len(job),
        text_pages=pages, photo_page_index=page_hit,
    )
    with open(os.path.join(HERE, "decode.json"), "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)

    print("bytes:", " ".join(f"{b:02X}" for b, _, _ in gb))
    for t in toks:
        print(f"  +{t['off']:2d} {data[t['off']:t['off']+t['len']].hex(' '):<40} {t['text']}"
              + (f"   [{t['meaning']}]" if 'meaning' in t else ""))
    print("rectangle corners:", pts)
    print("job bytes:", len(job), " text-printer pages:", len(pages), " photo line = page", page_hit)
    for i, p in enumerate(pages):
        print(f"  page {i}: {' / '.join(p)!r}")


if __name__ == "__main__":
    main()
