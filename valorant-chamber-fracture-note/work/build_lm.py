"""Build the n-gram tables the attack scripts read from work/data/.

    python3 build_lm.py <english_corpus.txt>

English: any plain-text corpus (the run used dot-tock-challenges/work/en_corpus.txt,
~460k letters). French: plain-text extracts of ~13 French Wikipedia articles fetched
through the MediaWiki API (~1M letters). Accents are stripped, so a key such as
"C'est simple comme bonjour" becomes CESTSIMPLECOMMEBONJOUR.

Writes data/quad_{en,fr}.npy (26^4 log10 quadgram tables) and
data/words_{en,fr}.json (word frequency lists, most common first).
"""
import collections, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FR_TITLES = ["France", "Paris", "Histoire_de_France", "Révolution_française", "Napoléon_Ier",
             "Littérature_française", "Victor_Hugo", "Les_Misérables", "Seconde_Guerre_mondiale",
             "Première_Guerre_mondiale", "Cinéma_français", "Langue_française", "Musique",
             "Philosophie", "Mathématiques", "Physique", "Chimie", "Biologie", "Économie", "Art"]


def norm(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.upper().replace("Œ", "OE").replace("Æ", "AE")


def quad(txt):
    t = np.frombuffer(re.sub("[^A-Z]", "", norm(txt)).encode(), dtype=np.uint8).astype(np.int64) - 65
    k = ((t[:-3] * 26 + t[1:-2]) * 26 + t[2:-1]) * 26 + t[3:]
    c = np.bincount(k, minlength=26 ** 4).astype(float)
    return np.log10(np.maximum(c, 0.01) / c.sum()).astype(np.float32)


def words(txt):
    return collections.Counter(re.findall("[A-Z]+", norm(txt))).most_common(80000)


def fetch_fr():
    out = []
    for t in FR_TITLES:
        url = ("https://fr.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1"
               "&format=json&titles=" + urllib.parse.quote(t))
        req = urllib.request.Request(url, headers={"User-Agent": "cipher-research-script/1.0"})
        try:
            d = json.load(urllib.request.urlopen(req, timeout=30))
            out += [p.get("extract", "") for p in d["query"]["pages"].values()]
        except Exception as e:  # rate limits return HTML; skip that article
            print("skip", t, e, file=sys.stderr)
        time.sleep(1)
    return "\n".join(out)


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    en = open(sys.argv[1], encoding="utf-8", errors="ignore").read()
    fr = fetch_fr()
    for lang, txt in (("en", en), ("fr", fr)):
        np.save(os.path.join(DATA, f"quad_{lang}.npy"), quad(txt))
        json.dump(words(txt), open(os.path.join(DATA, f"words_{lang}.json"), "w"))
        print(lang, "letters", len(re.sub("[^A-Z]", "", norm(txt))))
