"""Parse the physical transcription of 590 into opener + body fields (counters dropped)."""
from pathlib import Path
HERE = Path(__file__).resolve().parent
COUNTERS = {"00050", "00075", "00100"}

def physical(path=HERE / "cipher_590.txt"):
    toks = []
    for line in Path(path).read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        toks += line.split(":", 1)[1].split()
    return toks

def body(variant=None):
    toks = physical()
    opener, rest = toks[0], toks[1:]
    out = []
    for t in rest:
        if t in COUNTERS:
            continue
        if t == "......":
            t = "?????"
        out.append(t)
    if variant:
        out = [variant.get(i, t) for i, t in enumerate(out)]
    return opener, out

if __name__ == "__main__":
    o, b = body()
    print("opener", o, "body fields", len(b))
    for i, t in enumerate(b, 1):
        if "?" in t:
            print(i, t)
