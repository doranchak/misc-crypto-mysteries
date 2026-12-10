"""Token-level agreement between solver keys in an azsolve .out and a reference key (u=v and i=y merged)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tx import parse, cipher_numbers
from show import load_key
from consensus import read_out

NORM = str.maketrans({'v': 'u', 'y': 'i', 'j': 'i'})


def agreement(key, ref, nums):
    ok = tot = 0
    for n in nums:
        if n in ref:
            tot += 1
            ok += key.get(n, '?').translate(NORM) == ref[n].translate(NORM)
    return ok / tot


if __name__ == '__main__':
    ref = load_key(sys.argv[2])
    nums = cipher_numbers(parse())
    res = read_out(sys.argv[1])
    for i, r in enumerate(res[: int(sys.argv[3]) if len(sys.argv) > 3 else 5]):
        print(f'rank {i} score {r["score"]:.1f} agreement {agreement(r["key"], ref, nums):.3f}')
