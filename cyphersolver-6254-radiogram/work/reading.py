"""Word division of the 590 output and word-level bookkeeping.

DIVISION is the final literal (after the RESOLVED and EMENDED digit changes of decode590.py)
with spaces inserted; the script checks it letter for letter against results/literal_final.txt.
Each word is tagged:
  lit  - every pair comes from legible typed digits;
  res  - a pair uses a masked or overstruck digit chosen by context;
  emd  - a pair uses a corrected legible digit (counts as a doubtful word);
  unr  - not understood.
Writes results/reading.json, results/reading_ru.txt, results/word_counts.txt."""
import json
from pathlib import Path
import decode590

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"

DIVISION = (
    'ваш номер два девять пять . двадцать второго шифром через "ригу" просил вас по просьбе '
    'дашнаков сообщить когда делегация "цека" приедет в "ригу . дашнаки к тому времени пришлют '
    'своих делегатов . абзац . "литвинову" . о "витенфельде" сообщал "копп" двадцать третьего номер '
    'пять шесть один и двадцать шестого номер пять семь три . как уже сообщал выенымара просит '
    'ускорить разрешение етого вопроса . абзац . инцидент с визами для меховщиков исчерпан '
    'подробности у "лутовинова" .'
)
UNREAD = {"выенымара"}
# normalised spelling for the edition text (orthography only)
SPELL = {"етого": "этого", "цека": "Цека", "ригу": "Ригу", "литвинову": "Литвинову",
         "витенфельде": "Витенфельде", "копп": "Копп", "лутовинова": "Лутовинова"}


def main():
    data = json.loads((RES / "decode590.json").read_text(encoding="utf-8"))
    pairs = data["pairs"]
    # letter position -> pair index
    lit, owner = "", []
    for p in pairs:
        lit += p["su"]
        owner += [p["k"]] * len(p["su"])
    flat = DIVISION.replace(" ", "")
    assert flat == lit, "division does not match the literal"
    res_addr, emd_addr = set(data["resolved"]), set(data["emended"])
    pos, words = 0, []
    for w in DIVISION.split(" "):
        ks = sorted(set(owner[pos:pos + len(w)]))
        lead = len(w) - len(w.lstrip('"'))
        trail = len(w) - len(w.rstrip('"')) if len(w) > 1 else 0
        core_ks = sorted(set(owner[pos + lead:pos + len(w) - trail])) or ks
        pos += len(w)
        core = w.strip('"')
        addrs = {a for k in core_ks for a in (pairs[k - 1]["a1"], pairs[k - 1]["a2"])}
        # punctuation-only tokens and quotes: tag by the pairs of the quote too
        tag = "lit"
        if addrs & res_addr:
            tag = "res"
        if addrs & emd_addr:
            tag = "emd"
        if core in UNREAD:
            tag = "unr"
        words.append({"w": w, "pairs": ks, "core_pairs": core_ks, "tag": tag, "punct": core in (".", "")})
    real = [x for x in words if not x["punct"]]
    counts = {t: sum(1 for x in real if x["tag"] == t) for t in ("lit", "res", "emd", "unr")}
    (RES / "reading.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    lines = [f"words {len(real)}: literal from legible digits {counts['lit']}, "
             f"with a masked/overstruck digit chosen by context {counts['res']}, "
             f"with a corrected legible digit {counts['emd']}, unread {counts['unr']}"]
    (RES / "word_counts.txt").write_text("\n".join(lines) + "\n")
    print(lines[0])
    # edition text
    out, cap = [], True
    for x in words:
        w = x["w"]
        if w == ".":
            out[-1] += "."; cap = True; continue
        q = w.startswith('"'); qe = w.endswith('"') and len(w) > 1
        core = w.strip('"')
        core = SPELL.get(core, core)
        if cap:
            core = core[:1].upper() + core[1:]; cap = False
        if x["tag"] == "unr":
            core = f"[{core}?]"
        elif x["tag"] == "emd":
            core = f"[?{core}]"
        out.append(("«" if q else "") + core + ("»" if qe else ""))
    (RES / "reading_ru.txt").write_text(" ".join(out) + "\n", encoding="utf-8")
    print(" ".join(out))


if __name__ == "__main__":
    main()
