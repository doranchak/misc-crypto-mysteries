"""coordrail.py: rail-fence decrypt a scrambled coordinate string (all rails/offsets, plain and reversed,
with spacing variants) and print decodings that look like DMS / decimal / UTM coordinates."""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import rail_decrypt
from railspace import spacing_variants

PAT = [re.compile(p) for p in [
    r"^ ?\d{1,3}°\s?\d{1,2}['′]\s?\d{1,2}(\.\d+)?[\"″]? ?[NS],? ?\d{1,3}°\s?\d{1,2}['′]\s?\d{1,2}(\.\d+)?[\"″]? ?[EW] ?$",
    r"^ ?\d{1,3}°\s?\d{1,2}(\.\d+)?['′]? ?[NS],? ?\d{1,3}°\s?\d{1,2}(\.\d+)?['′]? ?[EW] ?$",
    r"^ ?\d{1,2}[A-Z] \d{6} \d{7} ?$",
    r"^ ?[NS] ?\d{1,3}°",
]]

def run(s, loose=False):
    seen = set()
    for v in set(spacing_variants(s) + [s]):
        for vv in (v, v[::-1]):
            for r in range(2, min(len(vv), 20)):
                for off in range(2 * (r - 1)):
                    d = rail_decrypt(vv, r, off)
                    if d in seen: continue
                    seen.add(d)
                    for i, p in enumerate(PAT):
                        if p.search(d.strip() if i < 3 else d):
                            if i < 3 or loose:
                                print(i, r, off, repr(vv), '->', repr(d))
if __name__ == '__main__':
    run(sys.argv[1], len(sys.argv) > 2)
