# GSM 03.38 default alphabet + extension table
BASIC = ("@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞ\x1bÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?"
         "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà")
assert len(BASIC) == 128
EXT = {0x0A: "\f", 0x14: "^", 0x28: "{", 0x29: "}", 0x2F: "\\", 0x3C: "[", 0x3D: "~", 0x3E: "]", 0x40: "|", 0x65: "€"}
EXT_REV = {v: k for k, v in EXT.items()}
REV = {c: i for i, c in enumerate(BASIC)}

def encode(text):
    out = []
    for ch in text:
        if ch in REV and ch != "\x1b":
            out.append(REV[ch])
        elif ch in EXT_REV:
            out += [0x1B, EXT_REV[ch]]
        else:
            raise ValueError(ch)
    return out

def decode(septets):
    s, i = [], 0
    while i < len(septets):
        v = septets[i]
        if v == 0x1B and i + 1 < len(septets):
            n = septets[i + 1]
            s.append(EXT.get(n, BASIC[n]))  # spec: unknown ext -> basic char
            i += 2
            continue
        s.append(BASIC[v])
        i += 1
    return "".join(s)

def to_bits(septets):        # LSB-first bit stream (how GSM packs septets)
    return "".join(format(v, "07b")[::-1] for v in septets)

def from_bits(bits):
    return [int(bits[i:i + 7][::-1], 2) for i in range(0, len(bits) // 7 * 7, 7)]
