# Check that known 12-bit word values produce base64/PEM-consistent bytes wherever they occur in header-type messages.
import json, sys, string
m = json.load(open(sys.argv[1]))
hdr = b'-----BEGIN CERTIFICATE-----\n'
W0 = "fais Haye fais hemm Funk ANN Gath dis Fury dewy geht Goat Gin EACH Fund Haye fais Haye".split()
bits = ''.join(f'{x:08b}' for x in hdr)
known = {w: int(bits[12*i:12*i+12], 2) for i, w in enumerate(W0)}
B64 = set((string.ascii_letters + string.digits + '+/=\n-').encode())
tot = bad = 0
for k, p in m.items():
    st = p['selftext'] or ''
    if ':' not in st: continue
    body = st.split(':', 3)[3].split()
    if body[:4] != W0[:4]: continue
    for i, w in enumerate(body):
        if w in known and i >= 19:
            v = known[w]
            b0 = 12 * i
            # the 12 bits occupy bytes b0//8 .. (b0+11)//8; check full bytes only
            vb = f'{v:012b}'
            off = b0 % 8
            if off == 0:  # bits fill byte i*1.5 fully and half of next
                byte = int(vb[:8], 2); tot += 1; bad += byte not in B64
            else:  # off==4 : last 8 bits are a full byte
                byte = int(vb[4:], 2); tot += 1; bad += byte not in B64
print('checked full bytes', tot, 'non-base64', bad)
