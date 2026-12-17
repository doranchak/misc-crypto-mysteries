"""Load the puzzle's own data file (src/job-2015-puzzle.txt)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
_t = open(os.path.join(HERE, "..", "src", "job-2015-puzzle.txt")).read()
def _nums(name):
    m = re.search(name + r"\s*=\s*\[(.*?)\]", _t, re.S)
    return [int(x) for x in re.findall(r"\d+", m.group(1))]
N = 21
_g = _nums("GRID")
GRID = [_g[r * N:(r + 1) * N] for r in range(N)]
COLUMNS = _nums("COLUMNS")
ROWS = _nums("ROWS")
assert len(_g) == N * N and len(COLUMNS) == N and len(ROWS) == N
