"""Minimal Code 128 (sets A/B/C) encoder/decoder working on module strings ('1' = bar)."""
WIDTHS = """212222 222122 222221 121223 121322 131222 122213 122312 132212 221213
221312 231212 112232 122132 122231 113222 123122 123221 223211 221132
221231 213212 223112 312131 311222 321122 321221 312212 322112 322211
212123 212321 232121 111323 131123 131321 112313 132113 132311 211313
231113 231311 112133 112331 132131 113123 113321 133121 313121 211331
231131 213113 213311 213131 311123 311321 331121 312113 312311 332111
314111 221411 431111 111224 111422 121124 121421 141122 141221 112214
112412 122114 122411 142112 142211 241211 221114 413111 241112 134111
111242 121142 121241 114212 124112 124211 411212 421112 421211 212141
214121 412121 111143 111341 131141 114113 114311 411113 411311 113141
114131 311141 411131 211412 211214 211232 2331112""".split()
assert len(WIDTHS) == 107

def widths_to_modules(w):
    s, bar = "", True
    for d in w:
        s += ("1" if bar else "0") * int(d); bar = not bar
    return s

PAT = [widths_to_modules(w) for w in WIDTHS]
assert all(len(p) == 11 for p in PAT[:106]) and len(PAT[106]) == 13
LOOKUP = {p: i for i, p in enumerate(PAT[:106])}

def decode(mods):
    """Decode a module string. Returns dict with symbol values, text, checksum status."""
    mods = mods.strip("0")                      # drop quiet zone if any
    if not mods.endswith(PAT[106]):
        mods = mods[::-1].strip("0")            # maybe reversed
        if not mods.endswith(PAT[106]):
            raise ValueError("no stop pattern")
    body = mods[:-13]
    if len(body) % 11: raise ValueError("body length %d not multiple of 11" % len(body))
    vals = [LOOKUP[body[i:i+11]] for i in range(0, len(body), 11)]
    start, data, chk = vals[0], vals[1:-1], vals[-1]
    calc = (start + sum((i + 1) * v for i, v in enumerate(data))) % 103
    code = {103: "A", 104: "B", 105: "C"}[start]
    text = ""
    for v in data:
        if code == "B": text += chr(v + 32) if v < 96 else "<%d>" % v
        elif code == "A": text += (chr(v + 32) if v < 64 else chr(v - 64)) if v < 96 else "<%d>" % v
        else: text += "%02d" % v if v < 100 else "<%d>" % v
    return {"start": code, "values": vals, "text": text, "checksum": chk, "checksum_calc": calc, "ok": chk == calc}

def encode_b(text):
    vals = [104] + [ord(c) - 32 for c in text]
    chk = (104 + sum((i + 1) * v for i, v in enumerate(vals[1:]))) % 103
    vals.append(chk)
    return "".join(PAT[v] for v in vals) + PAT[106], vals

if __name__ == "__main__":
    import sys, json
    g = json.load(open(sys.argv[1]))
    for name in ("top", "left"):
        m = g[name]
        r = decode(m)
        print(name, "modules", len(m))
        print("  symbols", r["values"])
        print("  start", r["start"], "text", repr(r["text"]), "checksum", r["checksum"], "calc", r["checksum_calc"], "OK" if r["ok"] else "BAD")
        re, _ = encode_b(r["text"])
        print("  re-encode identical:", re == m)
