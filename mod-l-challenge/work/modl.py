"""MOD-L frame helpers shared by the work scripts.

Frame (as recovered from the challenge image):
    payload bytes (UTF-8)  +  CRC-16/CCITT-FALSE(payload), big-endian
    -> base-4 digits, 4 per byte, most significant first
    -> one digit per polygon vertex, clockwise from East,
       with a marker spike inserted after every quarter of the digits.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def refl(x, w):
    return int(format(x, "0%db" % w)[::-1], 2)


def crc(data, w, poly, init, refin, refout, xorout):
    top = 1 << (w - 1); mask = (1 << w) - 1; c = init
    for b in data:
        if refin:
            b = refl(b, 8)
        c ^= b << (w - 8)
        for _ in range(8):
            c = ((c << 1) ^ poly) & mask if c & top else (c << 1) & mask
    if refout:
        c = refl(c, w)
    return c ^ xorout


CRC16 = [(0x8005, 0, 1, 1, 0), (0x1021, 0xFFFF, 0, 0, 0), (0x1021, 0, 0, 0, 0), (0x1021, 0, 1, 1, 0),
         (0x8005, 0xFFFF, 1, 1, 0), (0x1021, 0xFFFF, 1, 1, 0xFFFF), (0x8005, 0, 0, 0, 0),
         (0x1021, 0x1D0F, 0, 0, 0), (0x1021, 0xFFFF, 0, 0, 0xFFFF), (0x8005, 0, 1, 1, 0xFFFF),
         (0x8005, 0xFFFF, 1, 1, 0xFFFF), (0x1021, 0xFFFF, 1, 1, 0), (0x3D65, 0, 1, 1, 0xFFFF),
         (0x3D65, 0, 0, 0, 0xFFFF), (0x0589, 0, 0, 0, 1), (0x0589, 0, 0, 0, 0), (0x8BB7, 0, 0, 0, 0),
         (0xA097, 0, 0, 0, 0), (0xC867, 0xFFFF, 0, 0, 0), (0x1021, 0x89EC, 1, 1, 0),
         (0x1021, 0xC6C6, 1, 1, 0), (0x1021, 0xB2AA, 1, 1, 0), (0x6F63, 0, 0, 0, 0),
         (0x5935, 0xFFFF, 0, 0, 0), (0x8005, 0x800D, 0, 0, 0)]


def crc16_ccitt_false(data: bytes) -> int:
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def frame(text: str) -> bytes:
    p = text.encode("utf-8")
    return p + crc16_ccitt_false(p).to_bytes(2, "big")


def to_digits(bs: bytes):
    out = []
    for b in bs:
        out += [(b >> 6) & 3, (b >> 4) & 3, (b >> 2) & 3, b & 3]
    return out


def from_digits(ds):
    return bytes(ds[i] * 64 + ds[i + 1] * 16 + ds[i + 2] * 4 + ds[i + 3] for i in range(0, len(ds) - 3, 4))


def check(bs: bytes):
    """Return (payload, ok) for a frame."""
    pl, c = bs[:-2], int.from_bytes(bs[-2:], "big")
    return pl, crc16_ccitt_false(pl) == c


def transcription():
    with open(os.path.join(ROOT, "results", "transcription.json")) as f:
        return json.load(f)
