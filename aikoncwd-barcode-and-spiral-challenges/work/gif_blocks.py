"""List the block structure of a GIF file (extensions, image descriptors, trailing bytes)."""
import sys
b = open(sys.argv[1], "rb").read()
print("header", b[:6], "size", len(b))
w, h, flags, bg, asp = b[6] | b[7] << 8, b[8] | b[9] << 8, b[10], b[11], b[12]
gct = 3 * 2 ** ((flags & 7) + 1) if flags & 0x80 else 0
print("screen", w, h, "GCT entries", gct // 3, "palette", list(b[13:13 + gct]))
i = 13 + gct; frames = 0
def skip_sub(i):
    n = 0
    while b[i]: n += b[i]; i += b[i] + 1
    return i + 1, n
while i < len(b):
    t = b[i]
    if t == 0x2C:
        frames += 1; lf = b[i + 9]; i += 10
        if lf & 0x80: i += 3 * 2 ** ((lf & 7) + 1)
        i += 1; i, n = skip_sub(i); print("image descriptor #%d, %d data bytes" % (frames, n))
    elif t == 0x21:
        lab = b[i + 1]; i, n = skip_sub(i + 2); print("extension 0x%02X, %d bytes" % (lab, n))
    elif t == 0x3B:
        print("trailer at", i, "; bytes after trailer:", len(b) - i - 1); break
    else:
        print("unexpected byte", t, "at", i); break
