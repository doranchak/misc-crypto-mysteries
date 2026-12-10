"""Control ciphers for the blind solver: my own English texts (about the challenge's length),
enciphered with random row/column keys under three segmentation habits:
  greedy  - always the longest matching cell
  random  - a uniformly random matching cell at each step
  single  - single letters 70% of the time, otherwise a random longer matching cell
Writes results/controls/<name>.txt (numbers) and controls.json (keys + habit).
"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import TABLE, LABELS

TEXTS = [
    "MEET THE COURIER AT THE OLD RAILWAY STATION ON MONDAY AT NINE IN THE EVENING BRING THE SEALED "
    "ENVELOPE AND THE SECOND KEY DO NOT SPEAK TO ANYONE ON THE PLATFORM AND WAIT UNTIL THE LAST TRAIN "
    "HAS LEFT BEFORE YOU WALK TO THE BRIDGE",
    "THE PACKAGE WAS DELIVERED TO THE WRONG ADDRESS LAST WEEK AND THE NEIGHBOUR OPENED IT BEFORE WE "
    "COULD STOP HIM WE THINK HE READ THE LETTER INSIDE SO PLEASE CHANGE THE MEETING PLACE AND TELL "
    "THE OTHERS TO STAY AWAY FROM THE HARBOUR",
    "WALK ALONG THE RIVER UNTIL YOU SEE A STONE CHURCH WITH A GREEN DOOR TURN LEFT AT THE GATE AND "
    "COUNT FORTY STEPS TO THE OLD OAK TREE THE TIN BOX IS BURIED UNDER THE ROOTS ON THE NORTH SIDE "
    "ABOUT TWO FEET DOWN",
    "OUR FRIEND IN THE CAPITAL REPORTS THAT THE MINISTER WILL TRAVEL BY CAR ON THURSDAY MORNING "
    "THE ROUTE PASSES THROUGH THE FOREST ROAD NEAR THE LAKE WHERE THE POLICE HAVE FEW MEN WE NEED "
    "YOUR ANSWER BEFORE THE END OF THE MONTH",
]
pos = {TABLE[r][c]: (r, c) for r in range(10) for c in range(10)}
cells_by_len = sorted(pos, key=len, reverse=True)


def segment(p, habit, rng):
    out, i = [], 0
    while i < len(p):
        m = [c for c in cells_by_len if p.startswith(c, i)]
        if habit == "greedy":
            ch = m[0]
        elif habit == "random":
            ch = rng.choice(m)
        else:
            longer = [c for c in m if len(c) > 1]
            ch = p[i] if (not longer or rng.random() < 0.7) else rng.choice(longer)
        out.append(ch); i += len(ch)
    return out


rng = random.Random(2026)
outdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "controls")
os.makedirs(outdir, exist_ok=True)
meta = []
for ti, t in enumerate(TEXTS):
    p = t.replace(" ", "")
    for habit in ("greedy", "random", "single"):
        rk = list("1234567890"); ck = list("1234567890"); rng.shuffle(rk); rng.shuffle(ck)
        seg = segment(p, habit, rng)
        nums = [rk[pos[s][0]] + ck[pos[s][1]] for s in seg]
        name = f"t{ti+1}_{habit}"
        open(os.path.join(outdir, name + ".txt"), "w").write(" ".join(nums) + "\n")
        meta.append({"name": name, "habit": habit, "rowkey": "".join(rk), "colkey": "".join(ck),
                     "tokens": len(nums), "letters": len(p),
                     "letters_per_cell": round(len(p) / len(nums), 2)})
        print(name, len(nums), "tokens", round(len(p) / len(nums), 2), "letters/cell")
json.dump(meta, open(os.path.join(outdir, "controls.json"), "w"), indent=1)
