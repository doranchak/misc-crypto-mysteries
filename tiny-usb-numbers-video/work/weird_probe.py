# Probe the r/Weird "Numbers mason" pattern: find Caesar shift + case + base64 phase giving printable text.
import itertools, base64
seq = "26 13 22 20 1 17 24 20 1 17 24 20 1 17 24 20 1 17 20 20 1 17 20 20 1 17 20 20 1 17 20 20 26 13 22 20 1 17 24 20 1 17 20 20 1 17 24 20 1 17 20 20".split()
for k in range(26):
    up = ''.join(chr((int(n) - 1 - k) % 26 + 65) for n in seq)
    for ph in range(4):
        s = up[ph:]; s = s[:len(s) // 4 * 4]; outs = []
        ok = True
        for i in range(0, len(s), 4):
            blk = s[i:i + 4]; found = None
            for combo in itertools.product(*[(c, c.lower()) for c in blk]):
                b = base64.b64decode(''.join(combo))
                if all(32 <= x < 127 for x in b): found = b.decode(); break
            if found is None: ok = False; break
            outs.append(found)
        if ok: print(k, ph, up[:16], repr(''.join(outs)))
