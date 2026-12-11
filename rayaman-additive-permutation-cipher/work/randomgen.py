"""Bit-exact Python port of rayaman's Lua `bin/numbers/random.lua` (RandomLua v0.3.1 + his
`randomGen` wrapper), as shipped in github.com/rayaman/Love2Apk/data/bin/numbers/random.lua.

All arithmetic is done in IEEE doubles, like Lua 5.1 / LuaJIT (and Lua 5.3 floats), so the
float rounding in the (non-standard) Mersenne-twister seeding is reproduced exactly.
"""
import math


def lmod(a, b):
    """Lua's a % b for numbers: a - floor(a/b)*b."""
    return a - math.floor(a / b) * b


def normalize(n):
    return lmod(n, 2147483648.0)


def bit_and(a, b):
    r = 0.0
    for m in range(32):
        if lmod(a, 2) == 1 and lmod(b, 2) == 1:
            r += 2.0 ** m
        if lmod(a, 2) != 0: a -= 1
        if lmod(b, 2) != 0: b -= 1
        a /= 2; b /= 2
    return normalize(r)


def bit_xor(a, b):
    r = 0.0
    for m in range(32):
        if lmod(a, 2) != lmod(b, 2):
            r += 2.0 ** m
        if lmod(a, 2) != 0: a -= 1
        if lmod(b, 2) != 0: b -= 1
        a /= 2; b /= 2
    return normalize(r)


class Twister:
    def __init__(self, s):
        self.mt = [0.0] * 624
        self.index = 0
        self.randomseed(s)

    def randomseed(self, s):
        mt = self.mt
        mt[0] = normalize(float(s))
        for i in range(1, 624):
            mt[i] = normalize(1812433253.0 * bit_xor(mt[i - 1], math.floor(mt[i - 1] / 1073741824.0)) + i)

    def random(self, a, b):
        mt = self.mt
        if self.index == 0:
            for i in range(624):
                y = lmod(mt[(i + 1) % 624], 2147483648.0)
                mt[i] = bit_xor(mt[(i + 397) % 624], math.floor(y / 2))
                if lmod(y, 2) != 0:
                    mt[i] = bit_xor(mt[i], 2567483615.0)
        y = mt[self.index]
        y = bit_xor(y, math.floor(y / 2048))
        y = bit_xor(y, bit_and(normalize(y * 128), 2636928640.0))
        y = bit_xor(y, bit_and(normalize(y * 32768), 4022730752.0))
        y = bit_xor(y, math.floor(y / 262144))
        self.index = (self.index + 1) % 624
        return a + lmod(y, b - a + 1)


class LCG:
    def __init__(self, s):
        self.a, self.c, self.m = 1103515245.0, 12345.0, 65536.0
        self.randomseed(s)

    def randomseed(self, s):
        self.x = normalize(float(s))

    def random(self, a, b):
        y = lmod(self.a * self.x + self.c, self.m)
        self.x = y
        return a + lmod(y, b - a + 1)


class MWC:
    def __init__(self, s):
        self.a, self.c, self.m = 1103515245.0, 12345.0, 65536.0
        self.ic = self.c
        self.randomseed(s)

    def randomseed(self, s):
        self.c = self.ic
        self.x = normalize(float(s))

    def random(self, a, b):
        t = self.a * self.x + self.c
        y = lmod(t, self.m)
        self.x = y
        self.c = math.floor(t / self.m)
        return a + lmod(y, b - a + 1)


class RandomGen:
    """randomGen:new(s): three generators used in turn (twister, lcg, mwc)."""
    def __init__(self, s):
        self.g = [Twister(s), LCG(s), MWC(s)]
        self.pos = 0

    def randomInt(self, a, b):
        t = self.g[self.pos].random(a, b)
        self.pos = (self.pos + 1) % 3
        return int(t)


def newND_sequence(a, b, s, count=None):
    """randomGen:newND(a,b,s):nextInt() repeated: draws without duplicates (retry on repeat)."""
    rg = RandomGen(s)
    seen = set(); out = []
    total = b - a + 1
    count = total if count is None else count
    while len(out) < count:
        t = rg.randomInt(a, b)
        if t in seen:
            continue
        seen.add(t); out.append(t)
    return out


if __name__ == '__main__':
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print(newND_sequence(1, n, n))
