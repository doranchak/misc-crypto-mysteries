"""Build index.html from work/template.html plus the results JSON.

usage (from the report folder):
  python3.11 -I work/transcription.py      # reading -> results/transcription.json, plaintext.txt
  python3.11 -I work/segment_words.py      # word boxes -> results/word_boxes.json
  python3.11 -I work/build_report.py       # -> index.html, results/key.json
"""
import json, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def day(epoch):
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime("%-d %b %Y")


def main():
    trans = json.load(open(os.path.join(ROOT, "results", "transcription.json")))
    boxes = json.load(open(os.path.join(ROOT, "results", "word_boxes.json")))
    post = json.load(open(os.path.join(ROOT, "src", "codes_post.json")))["data"][0]
    neo = json.load(open(os.path.join(ROOT, "src", "neography_post.json")))["data"][0]
    neoc = json.load(open(os.path.join(ROOT, "src", "neography_comments.json")))["data"]
    samples = [c for c in neoc if c["id"] == "kg6k13h"][0]

    key = {
        "source": "u/ImHere009, r/neography 18unkkk comment kfln5p3 (2023-12-30), https://i.redd.it/xtolckkxrh9c1.jpeg",
        "consonants": {
            "B": "stem, box to the lower right", "C": "L shape (= K)", "D": "L with a tick rising at the end of the foot",
            "F": "stem with foot to the left", "G": "stem crossed low (+)", "H": "stem on a crossbar whose left end drops",
            "J": "stem with closed box lower left (d)", "K": "same glyph as C", "L": "stem with arch to the right (h)",
            "M": "squared 4", "N": "stem to mid-height then bracket [ below", "P": "stem crossed low, left end dropping",
            "QU": "stem through a two-legged cap (Q always with U)", "R": "stem with open cup lower left",
            "S": "stem with short tail slanting up-left", "T": "N-shape whose right leg is the stem",
            "V": "stem on small two-legged cap", "W": "stem on deep cap with a dot inside", "X": "inverted T",
            "Y": "stem crossed high (dagger)", "Z": "stem bending down-left into a foot",
        },
        "digraphs": {"SH": "down arrow", "TH": "T with flag on left leg", "WH": "W with arm on stem",
                     "CH": "E shape", "ST": "stem with w zigzag", "THE": "T with flag on stem (whole word THE)"},
        "vowels": {"A": "^ (start <, end >)", "E": "- (turned |)", "I": ".. (turned :)", "O": "= (turned ||)",
                   "U": ". (turned .)"},
        "rules": [
            "words joined by a bar along the top of consonants",
            "final S of a word ending in S -> curl in the top bar",
            "vowels at the beginning of a word rotated counter-clockwise, at the end clockwise",
            "double letter -> line sloping down connected to the repeated letter",
            "C and K are the same character; CK -> line sloping up",
            "-ING may be a line sloping down through the bar",
            "-ED may be a short vertical line at the end of the bar",
            "apostrophe -> dip in the bar",
            "punctuation: . ^   ? v   , short stroke   quotes corner brackets   ! x   ; ~v",
            "(sample) single-vowel words: turned vowel with an underline",
        ],
    }
    with open(os.path.join(ROOT, "results", "key.json"), "w") as f:
        json.dump(key, f, indent=1)

    html = open(os.path.join(ROOT, "work", "template.html")).read()
    html = (html.replace("{{TRANS_JSON}}", json.dumps(trans))
                .replace("{{BOXES_JSON}}", json.dumps(boxes))
                .replace("{{POST_DATE}}", day(post["created_utc"]))
                .replace("{{NEO_DATE}}", day(neo["created_utc"]))
                .replace("{{SAMPLES_DATE}}", day(samples["created_utc"])))
    assert "{{" not in html, "unfilled placeholder"
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(html)
    print("index.html", len(html), "bytes;", day(post["created_utc"]), day(neo["created_utc"]), day(samples["created_utc"]))


if __name__ == "__main__":
    main()
