"""Pure-Python Blowfish (Schneier 1993). P-array and S-boxes = hex digits of pi's
fractional part, computed here with Machin's formula so no tables are pasted in."""
def _pi_hex_words(nwords):
    digits = nwords * 8 + 16
    prec = digits * 4 + 64
    one = 1 << prec
    def arctan_inv(x):
        total = term = one // x; x2 = x * x; n = 1; sign = -1
        while term:
            term //= x2; n += 2
            total += sign * (term // n); sign = -sign
        return total
    pi = 4 * (4 * arctan_inv(5) - arctan_inv(239))
    frac = pi - (3 << prec)
    words = []
    for i in range(nwords):
        frac <<= 32
        w = frac >> prec
        words.append(w)
        frac -= w << prec
    return words
_W = _pi_hex_words(18 + 1024)
assert _W[0] == 0x243F6A88 and _W[17] == 0x8979FB1B and _W[18] == 0xD1310BA6
M = 0xFFFFFFFF
class Blowfish:
    def __init__(self, key: bytes):
        self.P = list(_W[:18])
        self.S = [list(_W[18 + 256*i: 18 + 256*(i+1)]) for i in range(4)]
        k = 0; n = len(key)
        for i in range(18):
            d = 0
            for _ in range(4):
                d = (d << 8) | key[k % n]; k += 1
            self.P[i] ^= d
        l = r = 0
        for i in range(0, 18, 2):
            l, r = self._enc(l, r); self.P[i], self.P[i+1] = l, r
        for s in self.S:
            for i in range(0, 256, 2):
                l, r = self._enc(l, r); s[i], s[i+1] = l, r
    def _F(self, x):
        S = self.S
        return ((((S[0][x >> 24] + S[1][(x >> 16) & 255]) & M) ^ S[2][(x >> 8) & 255]) + S[3][x & 255]) & M
    def _enc(self, l, r):
        P = self.P
        for i in range(16):
            l ^= P[i]; r ^= self._F(l); l, r = r, l
        l, r = r, l
        r ^= P[16]; l ^= P[17]
        return l, r
    def _dec(self, l, r):
        P = self.P
        for i in range(17, 1, -1):
            l ^= P[i]; r ^= self._F(l); l, r = r, l
        l, r = r, l
        r ^= P[1]; l ^= P[0]
        return l, r
    def encrypt_block(self, b):
        l, r = self._enc(int.from_bytes(b[:4], 'big'), int.from_bytes(b[4:], 'big'))
        return l.to_bytes(4, 'big') + r.to_bytes(4, 'big')
    def decrypt_block(self, b):
        l, r = self._dec(int.from_bytes(b[:4], 'big'), int.from_bytes(b[4:], 'big'))
        return l.to_bytes(4, 'big') + r.to_bytes(4, 'big')
    def decrypt_ecb(self, data):
        return b''.join(self.decrypt_block(data[i:i+8]) for i in range(0, len(data), 8))
    def decrypt_cbc(self, data, iv=bytes(8)):
        out = []; prev = iv
        for i in range(0, len(data), 8):
            blk = data[i:i+8]
            out.append(bytes(a ^ b for a, b in zip(self.decrypt_block(blk), prev))); prev = blk
        return b''.join(out)
    def encrypt_ecb(self, data):
        return b''.join(self.encrypt_block(data[i:i+8]) for i in range(0, len(data), 8))
if __name__ == '__main__':
    # Schneier test vectors
    bf = Blowfish(bytes(8)); assert bf.encrypt_block(bytes(8)).hex() == '4ef997456198dd78'
    bf = Blowfish(b'\xff'*8); assert bf.encrypt_block(b'\xff'*8).hex() == '51866fd5b85ecb8a'
    print('blowfish test vectors OK')
