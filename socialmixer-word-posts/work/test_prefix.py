# Test whether the shared word prefix is consistent with candidate plaintexts split into k-bit chunks.
words = "fais Haye fais hemm Funk ANN Gath dis Fury dewy geht Goat Gin EACH Fund Haye fais Haye Dod Han Ally Fer algo hren Ems ane Anon Dir ena hadt Doch Cafe gild Boat fran".split()
cands = ["-----BEGIN PUBLIC KEY-----\nMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA",
         "-----BEGIN RSA PUBLIC KEY-----\nMIIBCgKCAQEA",
         "-----BEGIN PGP PUBLIC KEY BLOCK-----\n",
         "-----BEGIN PUBLIC KEY-----\r\nMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA",
         "-----BEGIN CERTIFICATE-----\n"]
def chunks(b, k):
    bits = ''.join(f'{x:08b}' for x in b)
    return [int(bits[i:i+k], 2) for i in range(0, len(bits) - k + 1, k)]
for c in cands:
    for k in range(6, 17):
        ch = chunks(c.encode(), k)
        n = min(len(ch), len(words))
        ok = True; conflicts = 0; agree = 0
        w2v = {}; v2w = {}
        for w, v in zip(words[:n], ch[:n]):
            if w in w2v and w2v[w] != v: conflicts += 1
            if v in v2w and v2w[v] != w: conflicts += 1
            if (w in w2v and w2v[w] == v): agree += 1
            w2v.setdefault(w, v); v2w.setdefault(v, w)
        if conflicts == 0 and agree > 0:
            print(repr(c[:30]), 'k=', k, 'n=', n, 'repeats agreeing', agree)
