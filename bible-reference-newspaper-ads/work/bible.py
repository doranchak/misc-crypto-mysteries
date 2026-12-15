import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
CODES = "Gen Exo Lev Num Deu Jos Jdg Rut 1Sa 2Sa 1Ki 2Ki 1Ch 2Ch Ezr Neh Est Job Psa Pro Ecc Sng Isa Jer Lam Eze Dan Hos Joe Amo Oba Jon Mic Nah Hab Zep Hag Zec Mal Mat Mar Luk Joh Act Rom 1Co 2Co Gal Eph Php Col 1Th 2Th 1Ti 2Ti Tit Phm Heb Jas 1Pe 2Pe 1Jo 2Jo 3Jo Jud Rev".split()
NAMES = ["Genesis","Exodus","Leviticus","Numbers","Deuteronomy","Joshua","Judges","Ruth","1 Samuel","2 Samuel","1 Kings","2 Kings","1 Chronicles","2 Chronicles","Ezra","Nehemiah","Esther","Job","Psalms","Proverbs","Ecclesiastes","Song of Solomon","Isaiah","Jeremiah","Lamentations","Ezekiel","Daniel","Hosea","Joel","Amos","Obadiah","Jonah","Micah","Nahum","Habakkuk","Zephaniah","Haggai","Zechariah","Malachi","Matthew","Mark","Luke","John","Acts","Romans","1 Corinthians","2 Corinthians","Galatians","Ephesians","Philippians","Colossians","1 Thessalonians","2 Thessalonians","1 Timothy","2 Timothy","Titus","Philemon","Hebrews","James","1 Peter","2 Peter","1 John","2 John","3 John","Jude","Revelation"]
_cache = {}
def load(tr="KJV"):
    """data/bible_<tr>.js (built by make_bible_js.py): BIBLES[tr] = {label, b:[book][chapter][verse]}"""
    if tr in _cache: return _cache[tr]
    js = open(os.path.join(HERE, "..", "data", f"bible_{tr.lower()}.js"), encoding="utf-8").read()
    d = json.loads(js[js.index("={\"label\"") + 1:].rstrip().rstrip(";"))
    B = {CODES[i]: b for i, b in enumerate(d["b"])}
    _cache[tr] = B
    return B
def clean(t):
    return re.sub(r"\s+", " ", t.replace("¶", "")).strip()
def verse(B, bk, c, v):
    try: return clean(B[bk][c-1][v-1])
    except IndexError: return None
def nverses(B, bk, c):
    try: return len(B[bk][c-1])
    except IndexError: return 0
def expand(ref):
    """yield (book, ch, verse) for a ref dict; whole chapters expand to all verses"""
    B = load()
    bk = ref["book"]
    if bk is None: return []
    out = []
    chs = range(ref["ch"], (ref.get("ch2") or ref["ch"]) + 1)
    for c in chs:
        if ref["vs"] is None:
            out += [(bk, c, v) for v in range(1, nverses(B, bk, c) + 1)]
        else:
            for x in ref["vs"]:
                if isinstance(x, (list, tuple)):
                    out += [(bk, c, v) for v in range(x[0], x[1] + 1)]
                else:
                    out.append((bk, c, x))
    return out
