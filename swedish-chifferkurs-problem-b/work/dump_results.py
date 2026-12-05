"""Write results.json: transcriptions, keys, plaintexts, Swedish letter-frequency baseline, checks."""
import json, pickle, sys, collections
from cipher import B, B_GROUPS, B_FIXED, B_KEY_ORDER, B_PLAIN, A_TEXT
d = pickle.load(open(sys.argv[1], "rb"))
tot = sum(d["freq"].values())
sv = {k: round(100 * v / tot, 2) for k, v in d["freq"].items() if v / tot > 0.0005}
# Problem B checks
enc = "".join(B_PLAIN[c::12] for c in B_KEY_ORDER)
assert enc == B_FIXED, "encryption check failed"
rank = [B_KEY_ORDER.index(c) + 1 for c in range(12)]
# Problem A: reading and key (printed letters; Å written for the ringed A that stands for L)
A_PLAIN = "POJKAR HA I ALLA TIDER VARIT ROADE AV HEMLIG SKRIFT MEN DE HA SÄLLAN FATTAT HUR ALLVARLIG OCH NYTTIG DEN KONSTEN I SJÄLVA VERKET ÄR."
A_KEY = {"N": "A", "W": "C", "Y": "D", "F": "E", "X": "F", "M": "G", "G": "H", "Z": "I", "I": "J", "H": "K",
         "Å": "L", "L": "M", "J": "N", "Ö": "O", "T": "P", "A": "R", "Ä": "S", "P": "T", "B": "U", "R": "V",
         "D": "Y", "S": "Ä"}
res = {
    "source": "https://www.reddit.com/r/codes/comments/1ycxyu5/whish_for_help_with_swedish_ww2_reqruitement/",
    "poster": "u/apsvans",
    "problem_b": {
        "printed_groups": B_GROUPS, "printed_letters": len(B),
        "corrected": B_FIXED, "corrected_letters": len(B_FIXED),
        "corrections": ["group 12 'RSEÄII' -> 'RSEÄH' (H with its crossbar not printed)",
                        "group 6 'IATVE' -> 'IÅTVE' (the A stands for Å of VÅRA; no ring visible in the photo)"],
        "method": "columnar transposition, 12 columns x 7 rows, columns read top to bottom in key order",
        "key_numbers_over_columns": rank,
        "column_read_order_0based": B_KEY_ORDER,
        "plaintext": B_PLAIN,
        "plaintext_spaced": "VI HOPPAS ATT DEN CHIFFERKURS SOM ANMÄLES MED DETTA HÄFTE SKALL TILLDRAGA SIG VÅRA LÄSARES INTRESSE.",
        "english": "We hope that the cipher course announced in this issue will attract our readers' interest.",
        "encrypt_check": enc == B_FIXED,
        "ciphertext_letter_counts": dict(collections.Counter(B_FIXED).most_common()),
    },
    "problem_a": {"printed": A_TEXT, "plaintext": A_PLAIN,
                  "english": "Boys have always been amused by secret writing, but they have seldom grasped how serious and useful that art really is.",
                  "cipher_to_plain": A_KEY,
                  "print_quirks": ["ringed/dotted A glyphs: Å (= L) is printed like A or Ä",
                                   "ÖWO = OCH: the final O stands for H, which is G everywhere else"]},
    "swedish_letter_percent": sv,
}
json.dump(res, open("../results.json", "w"), ensure_ascii=False, indent=1)
print("ok", rank)
