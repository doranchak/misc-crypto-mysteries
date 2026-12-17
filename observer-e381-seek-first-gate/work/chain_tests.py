# Try the gate-1 answers (MIRROR, MORSE, THREE) as a method on the only other undecoded-looking item in the chain:
# the Morse "signature" from the earlier post r/ciphers 1ykprko (base64 -> binary ASCII -> Morse).
import json, base64, sys
posts = json.load(open(sys.argv[1]))["data"]
s = [p for p in posts if p["id"] == "1ykprko"][0]["selftext"]
b64 = s[s.index("(M") + 1: s.index(")", s.index("(M"))].strip()
morse = "".join(chr(int(x, 2)) for x in base64.b64decode(b64).decode().split())
print("signature Morse:", morse)
M = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z','-----':'0','.----':'1','..---':'2','...--':'3','....-':'4','.....':'5','-....':'6','--...':'7','---..':'8','----.':'9'}
def rd(m): return " ".join("".join(M.get(c, "?") for c in w.split()) for w in m.split("/"))
def hx(t):
    out = ""
    for w in t.split():
        try: out += chr(int(w, 16))
        except ValueError: out += "?"
    return out
variants = {
    "as is": morse,
    "mirror: whole string reversed": morse[::-1],
    "mirror: dots<->dashes": morse.translate(str.maketrans(".-", "-.")),
    "mirror: each code reversed": " ".join(c[::-1] if c != "/" else c for c in morse.split(" ")),
}
for k, m in variants.items():
    t = rd(m); print(f"{k:32s} -> {t:28s} -> hex ASCII {hx(t)!r}")
sig = hx(rd(morse))
sh = lambda s, k: "".join(chr((ord(c)-65+k) % 26 + 65) if c.isalpha() else c for c in s)
print("S385-54 Caesar +3:", sh(sig, 3), " -3:", sh(sig, -3), " Atbash:", "".join(chr(155-ord(c)) if c.isalpha() else c for c in sig))
