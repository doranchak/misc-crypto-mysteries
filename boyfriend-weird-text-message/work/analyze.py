"""Analysis of the 'weird message' text (r/decipher wlcyxd, r/codes wmtcq0).

Question: is the text an enciphered message, or keystrokes from a phone keyboard
that nobody was looking at (pocket / seat / palm presses)?

Run:  python3 -I work/analyze.py      (pure Python, no packages)
Writes work/results.json, read by work/build_report.py.
"""
import json, math, os, random, re, string
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)

# Copied from u/umdidyoufartbro's comment ijwh9k2 (a copy-paste from the phone:
# double spaces and the two line breaks are kept). Checked against the screenshot.
MESSAGE = ('4xdb b 3 4r"fjhv the 4 r icc b cc NV c 4v3 c c TC  ia4eNJ no(for cc c N³3tydt '
           'Eddie  2bci2 b is. zs k3 ogdfgdg v54522 29jgd ggy ury TCs .\n'
           'I a  xy TC gjbbonoo l k k8b and I3 ucf8f3hj3(9?>><\n'
           '[6g inherent b b ju¿ k8*I lo[v b 3j. 6im. T8.tjii.8b N un hi.     c e c 4a')

# ---------------------------------------------------------------- keyboard
# Portrait phone QWERTY, key pitch = 1. Row 0 top letters, row 1 home row, row 2 z..m.
ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
XOFF = [0.0, 0.5, 1.5]
POS = {}
for r, (row, off) in enumerate(zip(ROWS, XOFF)):
    for i, ch in enumerate(row):
        POS[ch] = (off + i, float(r))
# Digits sit on the top row in every phone layout: on the number page, and as the
# long-press character of q..p on Android keyboards (Gboard, Samsung Keyboard).
DIGIT_BASE = dict(zip("1234567890", "qwertyuiop"))
SUPER = {"³": "3"}          # superscript 3 = long-press on 3 (number page)
DIGITS = "0123456789"

def key_of(ch):
    """Physical key a letter/digit came from (lower-case letter), or None."""
    c = SUPER.get(ch, ch)
    if c in DIGITS:
        return DIGIT_BASE[c]
    if c.isalpha() and c.lower() in POS:
        return c.lower()
    return None

def dist(a, b):
    (x1, y1), (x2, y2) = POS[a], POS[b]
    return math.hypot(x1 - x2, y1 - y2)

# ---------------------------------------------------------------- dictionary
def load_web2():
    try:
        return set(w.strip().lower() for w in open("/usr/share/dict/words"))
    except OSError:
        return set()

def load_freq():
    p = os.path.join(REPO, "the-secret-preiss-codes", "work", "words60k.txt")
    out = {}
    for i, line in enumerate(open(p)):
        out.setdefault(line.split()[0].lower(), i + 1)
    return out

WEB2 = load_web2()
FREQ = load_freq()
COMMON = set(w for w in WEB2 if w.isalpha() and FREQ.get(w, 10**9) <= 20000)

# ---------------------------------------------------------------- segmentation
def segments(msg):
    """Maximal runs of letters/digits. Each: (start, text, next_char)."""
    out = []
    for m in re.finditer(r"[A-Za-z0-9³]+", msg):
        nxt = msg[m.end()] if m.end() < len(msg) else ""
        prv = msg[m.start() - 1] if m.start() > 0 else ""
        out.append(dict(start=m.start(), text=m.group(), next=nxt, prev=prv))
    return out

def classify(seg):
    t = seg["text"]
    ends_clean = seg["next"] in ("", " ", "\n", ".")
    starts_clean = seg["prev"] in ("", " ", "\n", "(")
    if len(t) == 1:
        if t in ("I", "a") and ends_clean and starts_clean and seg["prev"] != "(":
            return "word"
        return "single" if t.isalpha() and ends_clean and starts_clean else "junk"
    # a whole word followed by a space/period: what a keyboard's word engine
    # (suggestion strip, autocorrect, glide typing) inserts
    if t.isalpha() and t.lower() in COMMON and ends_clean:
        return "word"
    return "junk"

# ---------------------------------------------------------------- statistics
def pair_stats(runs):
    """runs = list of key strings (consecutive presses, no break)."""
    n = 0; dsum = 0.0; doubles = 0; near = 0; alt = 0; nalt = 0
    for s in runs:
        for a, b in zip(s, s[1:]):
            n += 1
            d = dist(a, b)
            dsum += d
            doubles += (a == b)
            near += (d <= 1.2)                 # same key or touching neighbour
            if a != b:
                nalt += 1
                alt += ((POS[a][0] < 4.75) != (POS[b][0] < 4.75))
    return dict(pairs=n, mean_dist=dsum / n if n else 0.0, doubles=doubles,
                double_rate=doubles / n if n else 0.0, near=near,
                near_rate=near / n if n else 0.0, alternation=alt / nalt if nalt else 0.0)

def centrality(keys):
    """mean |x - 4.5| in key widths (0 = middle of the keyboard, 4.5 = edge)."""
    return sum(abs(POS[k][0] - 4.5) for k in keys) / len(keys)

def text_profile(msg):
    """Everything the report compares between the message and the controls."""
    segs = segments(msg)
    for s in segs:
        s["cls"] = classify(s)
    junk = [s["text"] for s in segs if s["cls"] == "junk"]
    runs = ["".join(key_of(c) for c in t) for t in junk]
    keys = "".join(runs) + "".join(s["text"].lower() for s in segs if s["cls"] == "single")
    st = pair_stats(runs)
    st["centrality"] = centrality(keys) if keys else 0.0
    nonspace = [c for c in msg if not c.isspace()]
    st["chars"] = len(nonspace)
    st["digit_share"] = sum(c in DIGITS or c in SUPER for c in nonspace) / len(nonspace)
    st["symbol_share"] = sum(not c.isalnum() and c not in SUPER for c in nonspace) / len(nonspace)
    st["upper_share"] = sum(c.isupper() for c in nonspace) / len(nonspace)
    st["space_share"] = sum(c == " " for c in msg) / len(msg)
    word_chars = sum(len(s["text"]) for s in segs if s["cls"] == "word")
    st["word_char_share"] = word_chars / max(1, sum(len(s["text"]) for s in segs))
    st["words"] = [s["text"] for s in segs if s["cls"] == "word"]
    rows = Counter(int(POS[k][1]) for k in keys)
    st["row_share"] = [rows[r] / len(keys) if keys else 0 for r in range(3)]
    return st, segs, runs, keys

def english_words():
    p = os.path.join(REPO, "random-email-i-received", "work", "en_corpus.txt")
    words = re.findall(r"[a-z]+", open(p).read().lower())
    return [w for w in words if len(w) <= 20 and not re.search(r"(.)\1{3,}", w)]

def summary(vals, x, lower=True):
    m = sum(vals) / len(vals)
    sd = (sum((v - m) ** 2 for v in vals) / len(vals)) ** .5
    p = (sum(1 for v in vals if (v <= x if lower else v >= x)) + 1) / (len(vals) + 1)
    return dict(mean=m, sd=sd, z=(x - m) / sd if sd else 0.0, p=p)

def shuffle_runs(runs, rng):
    pool = list("".join(runs)); rng.shuffle(pool)
    out = []; i = 0
    for r in runs:
        out.append("".join(pool[i:i + len(r)])); i += len(r)
    return out

# ---------------------------------------------------------------- pocket simulator
# A toy model of an unattended touch screen: one contact patch wanders over the
# keyboard (small Gaussian steps, sometimes a jump), some presses are long presses,
# and the keyboard's own machinery (suggestion strip, double-space period, shift,
# number page) does the rest. Same model as the JavaScript simulator in index.html.
# Parameters from work/tune_sim.py (random search over 10 statistics; best of 600, rounded).
SIM = dict(steps=230, p_jump=0.26, sx=1.82, sy=0.92, p_long=0.49, p_caps_lock=0.90,
           jx=5.02, jy=2.2, jsx=1.0, jsy=1.3, strip=0.52, page_w=0.67)
SUGGEST = ["the", "I", "and", "for", "is", "a", "to", "you", "it", "in", "on", "hi",
           "no", "so", "what", "that", "of", "my", "me", "ok", "just", "be"]
SYM_ROW1 = "@#$_&-+()"
SYM_ROW2 = "*\"':;!?"

def sim_key(x, y, page, prm=SIM):
    """Map a contact point to a key. y: -1 strip, 0..2 letter rows, 3 bottom row."""
    r = int(math.floor(y))
    if r < 0:
        return ("suggest", min(2, int(x / 3.34)))
    if r == 0:
        i = min(9, max(0, int(x)))
        return ("char", "qwertyuiop"[i] if page == "abc" else "1234567890"[i])
    if r == 1:
        i = min(8, max(0, int(x - 0.5)))
        return ("char", "asdfghjkl"[i] if page == "abc" else SYM_ROW1[i])
    if r == 2:
        if x < 1.5:
            return ("shift", None) if page == "abc" else ("page2", None)
        if x >= 8.5:
            return ("back", None)
        i = min(6, max(0, int(x - 1.5)))
        return ("char", "zxcvbnm"[i] if page == "abc" else SYM_ROW2[i])
    if x < prm["page_w"]:
        return ("page", None)
    if x < 2.25:
        return ("char", ",")
    if x < 6.75:
        return ("space", None)
    if x < 7.75:
        return ("char", ".")
    return ("enter", None)

def simulate(rng, prm=SIM):
    out = []; page = "abc"; shift = 0; x, y = 5.0, 1.5; last_space = False
    for _ in range(prm["steps"]):
        if rng.random() < prm["p_jump"]:
            x, y = rng.gauss(prm["jx"], prm["jsx"]), rng.gauss(prm["jy"], prm["jsy"])
        else:
            x += rng.gauss(0, prm["sx"]); y += rng.gauss(0, prm["sy"])
        x = min(9.99, max(0.0, x)); y = min(3.99, max(-prm["strip"], y))
        kind, val = sim_key(x, y, page, prm)
        long_press = rng.random() < prm["p_long"]
        was_space, last_space = last_space, (kind == "space")
        if kind == "char":
            c = val
            if page == "abc" and c.isalpha():
                if long_press and c in "qwertyuiop":
                    c = "1234567890"["qwertyuiop".index(c)]
                elif shift:
                    c = c.upper()
                    if shift == 1:
                        shift = 0
            out.append(c)
        elif kind == "space":
            # double-space period needs two space-bar taps in a row (a suggestion's
            # automatic space does not count, hence "TC  ia4eNJ")
            if was_space and len(out) >= 2 and out[-1] == " " and out[-2].isalnum():
                out[-1] = "."; out.append(" ")         # double-space period
            else:
                out.append(" ")
            if out[-2:-1] == ["."]:
                shift = 1                               # auto-capitalise
        elif kind == "shift":
            shift = 2 if (shift == 1 and rng.random() < prm["p_caps_lock"]) else (0 if shift else 1)
        elif kind == "page":
            page = "sym" if page == "abc" else "abc"
        elif kind == "page2":
            pass
        elif kind == "back":
            if out:
                out.pop()
        elif kind == "enter":
            out.append("\n")
        elif kind == "suggest":
            # replace the word being typed (if any) with a suggestion, add a space
            while out and out[-1].isalpha():
                out.pop()
            w = SUGGEST[(val * 7 + rng.randrange(len(SUGGEST))) % len(SUGGEST)]
            out.extend(w + " ")
    return "".join(out).strip()

# ---------------------------------------------------------------- cipher battery
def battery(junk_letters_tokens, rng):
    words3 = set(w for w in COMMON if len(w) >= 3)
    def hits(tr, toks):
        return sum(1 for t in toks if tr(t) in words3)
    def caesar(k):
        return lambda t: "".join(chr((ord(c) - 97 + k) % 26 + 97) for c in t)
    atbash = lambda t: "".join(chr(219 - ord(c)) for c in t)
    inv = {POS[c]: c for c in string.ascii_lowercase}
    def kshift(dx, dy):
        def f(t):
            out = ""
            for c in t:
                x, y = POS[c]
                q = inv.get((x + dx, y + dy))
                if q is None:
                    return "#"
                out += q
            return out
        return f
    tr = [("as written", lambda t: t), ("reversed", lambda t: t[::-1]), ("Atbash", atbash)]
    tr += [("Caesar +%d" % k, caesar(k)) for k in range(1, 26)]
    tr += [(nm, kshift(dx, dy)) for nm, dx, dy in [
        ("one key left", -1, 0), ("one key right", 1, 0), ("one key up-left", -0.5, -1),
        ("one key up-right", 0.5, -1), ("one key down-left", -0.5, 1), ("one key down-right", 0.5, 1)]]
    ctrls = [shuffle_runs(junk_letters_tokens, rng) for _ in range(500)]
    rows = []
    for nm, f in tr:
        h = hits(f, junk_letters_tokens)
        c = [hits(f, x) for x in ctrls]
        rows.append(dict(transform=nm, hits=h, control_mean=round(sum(c) / len(c), 2),
                         control_p=round((sum(1 for v in c if v >= h) + 1) / (len(c) + 1), 3)))
    return rows

# ---------------------------------------------------------------- main
def main():
    rng = random.Random(20220810)
    res = {"message": MESSAGE, "length": len(MESSAGE)}

    obs, segs, runs, keys = text_profile(MESSAGE)
    res["segments"] = segs
    res["junk_runs"] = runs
    res["observed"] = obs
    res["segment_counts"] = dict(Counter(s["cls"] for s in segs))

    chars = Counter(ch for ch in MESSAGE if not ch.isspace())
    res["char_counts"] = chars.most_common()
    digits = Counter(ch for ch in MESSAGE if ch in DIGITS)
    res["digits"] = sorted(digits.items())
    res["digit_bases"] = {d: DIGIT_BASE[d] for d in digits}
    switches = 0
    for a, b in zip(MESSAGE, MESSAGE[1:]):
        if a.isalnum() and b.isalnum() and ((a in DIGITS or a in SUPER) != (b in DIGITS or b in SUPER)):
            switches += 1
    res["digit_letter_switches"] = switches
    res["symbols"] = sorted(ch for ch in chars if not ch.isalnum() and ch not in SUPER)

    # --- shuffle null (order of the same junk keys)
    N = 20000
    null = {k: [] for k in ("mean_dist", "doubles", "near", "alternation")}
    for _ in range(N):
        st = pair_stats(shuffle_runs(runs, rng))
        for k in null:
            null[k].append(st[k])
    res["shuffle_null"] = dict(
        n=N,
        mean_dist=summary(null["mean_dist"], obs["mean_dist"], True),
        doubles=summary(null["doubles"], obs["doubles"], False),
        near=summary(null["near"], obs["near"], False),
        alternation=summary(null["alternation"], obs["alternation"], True))

    # --- English letters as typed inside words
    ew = english_words()[:200000]
    eng = pair_stats(ew)
    letters = Counter("".join(ew)); tot = sum(letters.values())
    eng["centrality"] = sum(abs(POS[c][0] - 4.5) * n for c, n in letters.items()) / tot
    erow = Counter()
    for c, n in letters.items():
        erow[int(POS[c][1])] += n
    eng["row_share"] = [erow[r] / tot for r in range(3)]
    res["english"] = eng
    epairs = [(a, b) for w in ew for a, b in zip(w, w[1:])]
    en_md = []; en_dbl = []
    for _ in range(5000):
        smp = rng.sample(epairs, obs["pairs"])
        en_md.append(sum(dist(a, b) for a, b in smp) / len(smp))
        en_dbl.append(sum(a == b for a, b in smp))
    res["english_null_mean_dist"] = summary(en_md, obs["mean_dist"], True)
    res["english_null_doubles"] = summary(en_dbl, obs["doubles"], False)
    lw = list(letters); lp = [letters[c] for c in lw]
    res["centrality_null_english"] = summary(
        [centrality(rng.choices(lw, lp, k=len(keys))) for _ in range(20000)], obs["centrality"], True)

    # --- uniform random keys
    al = string.ascii_lowercase
    uni = pair_stats(["".join(rng.choice(al) for _ in range(len(r))) for r in runs * 300])
    uni["centrality"] = sum(abs(POS[c][0] - 4.5) for c in al) / 26
    uni["row_share"] = [10 / 26, 9 / 26, 7 / 26]
    res["uniform"] = uni
    res["centrality_null_uniform"] = summary(
        [centrality(rng.choices(al, k=len(keys))) for _ in range(20000)], obs["centrality"], True)

    # --- pocket simulator
    sims = [text_profile(simulate(random.Random(1000 + i)))[0] for i in range(2000)]
    keys_ = ["mean_dist", "double_rate", "near_rate", "alternation", "centrality",
             "digit_share", "symbol_share", "upper_share", "word_char_share", "space_share"]
    res["simulator"] = dict(params=SIM, n=len(sims),
                            mean={k: sum(s[k] for s in sims) / len(sims) for k in keys_},
                            sd={k: (sum((s[k] - sum(t[k] for t in sims) / len(sims)) ** 2 for s in sims) / len(sims)) ** .5 for k in keys_},
                            example=simulate(random.Random(7)))
    res["simulator"]["z_observed"] = {k: (obs[k] - res["simulator"]["mean"][k]) / res["simulator"]["sd"][k]
                                      for k in keys_}

    # --- key heat, IC
    res["key_heat_junk"] = dict(Counter(keys))
    res["key_heat_all"] = dict(Counter(k for ch in MESSAGE for k in [key_of(ch)] if k))
    def ic(s):
        c = Counter(s); n = len(s)
        return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
    res["ic_keys"] = ic(keys)
    res["ic_english"] = sum((n / tot) ** 2 for n in letters.values())

    # --- cipher battery on the letter-only junk runs of 3+ letters
    jt = [t.lower() for s in segs if s["cls"] == "junk" for t in re.findall(r"[A-Za-z]{3,}", s["text"])]
    res["battery_tokens"] = jt
    res["battery"] = battery(jt, rng)
    res["acrostic_segments"] = "".join(s["text"][0] for s in segs)
    res["word_sequence"] = " ".join(obs["words"])

    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False)

    # ---- console summary (scores only, see memory note on junk output)
    f = lambda d: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()}
    print("segments", res["segment_counts"], "| words:", res["word_sequence"])
    print("digits", res["digits"], "| digit<->letter switches", switches, "| symbols", "".join(res["symbols"]))
    print("observed", f({k: v for k, v in obs.items() if k != "words"}))
    for k, v in res["shuffle_null"].items():
        if k != "n":
            print("  shuffle", k, f(v))
    print("english", f(eng))
    print("  english-null mean_dist", f(res["english_null_mean_dist"]), "doubles", f(res["english_null_doubles"]))
    print("uniform", f(uni))
    print("centrality vs english", f(res["centrality_null_english"]), "vs uniform", f(res["centrality_null_uniform"]))
    print("IC keys %.4f  IC english %.4f" % (res["ic_keys"], res["ic_english"]))
    print("sim mean", f(res["simulator"]["mean"]))
    print("sim sd  ", f(res["simulator"]["sd"]))
    print("sim z of message", f(res["simulator"]["z_observed"]))
    print("battery tokens", len(jt), "| best:", sorted(res["battery"], key=lambda r: r["control_p"])[:4])

if __name__ == "__main__":
    main()
