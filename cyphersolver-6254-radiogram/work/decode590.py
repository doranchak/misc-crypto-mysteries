"""Decode SWET dispatch 590 (Berlin -> Moscow, 30 June 1921) and write the result files.

Order 090b = order 090 of dispatch 369 (targets/swet1921/wires.json) with the read-out
of columns 3 and 7 exchanged. Fill 3 (indicator length 572, 575 payload digits).
Substitution: the frozen SWET table (targets/swet1921/key.tsv).

Two layers of changes are kept apart:
  RESOLVED - digits that are masked or overstruck on the typed sheet, chosen by context;
  EMENDED  - legible typed digits that the text shows to be wrong (reception or copy errors).
Run: python3 decode590.py   (writes ../results/*)
"""
import json
from pathlib import Path
import parse590, swet, grid

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"

# address (body group.digit, opener not counted) -> (value, class, needed for, image note)
RESOLVED = {
    "11.3": ("2", "номер (25 но)", "typed as a dot: 99.20"),
    "25.1": ("4", "« before Цека (84)", "whole field typed as six dots"),
    "25.2": ("7", "приедет в (47)", "whole field typed as six dots"),
    "25.3": ("9", "к тому (69)", "whole field typed as six dots"),
    "25.4": ("7", "пришлют (07)", "whole field typed as six dots"),
    "25.5": ("7", "делегатов (47)", "whole field typed as six dots"),
    "26.2": ("0", "Витенфельде (40 е)", "0 struck through by 1"),
    "41.2": ("4", "делегатов (64 ле)", "2 and 8 superimposed; neither gives a word"),
    "42.4": ("3", "номер (03 р)", "bold 8 typed over another figure"),
    "51.3": ("8", "времени (08 ни)", "8 and 9 superimposed"),
    "67.4": ("8", "«Литвинову» (84)", "bold 8, possibly over 0"),
    "80.3": ("7", "меховщиков (47 в)", "7/8 superimposed"),
    "80.4": ("5", "подробности (25 но)", "5/6 superimposed"),
    "81.1": ("5", "Ваш (58 ва)", "first figure overstruck (5/8/9)"),
    "81.3": ("9", "второго (97 то)", "figure crossed out"),
    "81.4": ("0", "«Ригу» (03 р)", "figure overstruck"),
    "116.1": ("3", "ускорить (36 ко)", "3 or 8"),
}
EMENDED = {
    "11.4": ("0", "три (01 и)", "typed 2; the dot in 99.20 looks displaced, the text needs 99200"),
    "13.3": ("3", "номер (03 р)", "typed 35214"),
    "65.3": ("9", "[?два] (91 д)", "typed 21553; uncertain, the number could be other"),
    "17.4": ("9", "вопроса (19 са)", "typed 38033"),
    "20.2": ("7", "времени (47 в)", "typed 18244"),
    "23.3": ("3", "подробности (33 по)", "typed 47275"),
    "31.1": ("6", "абзац (26 за)", "typed 10180"),
    "36.5": ("3", "«Копп» (36 ко)", "typed 79454"),
    "38.2": ("5", "ускорить (59 ть)", "typed 59228"),
    "52.1": ("4", "«Витенфельде» (84)", "typed 18131, first figure faint"),
    "69.1": ("6", "сообщал (68 щ)", "typed 95791"),
    "95.4": ("9", "вопроса (93 п)", "typed 31119; read 31190"),
    "95.5": ("0", "инцидент (01 и)", "typed 31119; read 31190"),
}


def apply(body, changes):
    b = body[:]
    for addr, (v, *_rest) in changes.items():
        g, d = map(int, addr.split("."))
        s = list(b[g - 1]); s[d - 1] = v; b[g - 1] = "".join(s)
    return b


def main():
    RES.mkdir(exist_ok=True)
    opener, typed = parse590.body()
    resolved = apply(typed, RESOLVED)
    final = apply(resolved, EMENDED)
    ind = swet.indicators(typed)
    st = swet.stream(typed)
    fill = len(st) - int(ind["c"])
    assert ind["a"] == ind["b"] == "090" and ind["c"] == ind["e"] == "572" and fill == 3
    out = {}
    for name, body in (("typed", typed), ("resolved", resolved), ("final", final)):
        pairs = swet.decode(body, grid.O090B, fill)
        out[name] = pairs
        (RES / f"literal_{name}.txt").write_text("".join(p[1] for p in pairs) + "\n", encoding="utf-8")
    # 090 (as in 369) for comparison
    p369 = swet.decode(typed, grid.O090, fill)
    (RES / "literal_typed_order090.txt").write_text("".join(p[1] for p in p369) + "\n", encoding="utf-8")
    # pair ledger
    rows = ["pair\taddr_1\taddr_2\ttyped\tsign_typed\tused\tsign_used\tchange"]
    for k, (a, b, c) in enumerate(zip(out["typed"], out["resolved"], out["final"]), 1):
        ch = []
        for addr in (a[2], a[3]):
            if addr in RESOLVED:
                ch.append(f"R {addr}={RESOLVED[addr][0]}")
            if addr in EMENDED:
                ch.append(f"E {addr}={EMENDED[addr][0]}")
        rows.append(f"{k}\t{a[2]}\t{a[3]}\t{a[0]}\t{a[1]}\t{c[0]}\t{c[1]}\t{'; '.join(ch)}")
    (RES / "pairs.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    # JSON for the report
    phys = parse590.physical()
    data = {
        "opener": opener, "physical": phys, "typed": typed, "final": final,
        "indicators": ind, "fill": fill, "order090": grid.O090, "order090b": grid.O090B,
        "pairs": [{"k": k, "a1": a[2], "a2": a[3], "typed": a[0], "st": a[1],
                   "used": c[0], "su": c[1]} for k, (a, c) in enumerate(zip(out["typed"], out["final"]), 1)],
        "resolved": {k: list(v) for k, v in RESOLVED.items()},
        "emended": {k: list(v) for k, v in EMENDED.items()},
        "key": swet.KEY, "decimal": open(swet.SRC / "decimal.txt").read().split("\n")[:10],
    }
    (RES / "decode590.json").write_text(json.dumps(data, ensure_ascii=False, indent=0), encoding="utf-8")
    n_known = sum(1 for p in out["final"] if p[1] != "?")
    n_same = sum(1 for a, c in zip(out["typed"], out["final"]) if a[0] == c[0])
    print(f"indicators a={ind['a']} c={ind['c']} e={ind['e']} b={ind['b']}; payload {len(st)} digits, fill {fill}")
    print(f"pairs {len(out['final'])}; pairs unchanged from typed {n_same}; known signs after changes {n_known}")
    print(f"resolved digits {len(RESOLVED)}, emended digits {len(EMENDED)}")


if __name__ == "__main__":
    main()
