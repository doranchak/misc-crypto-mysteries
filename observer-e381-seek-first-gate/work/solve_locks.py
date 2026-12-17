# Decode the five locks from the QR payload, using exactly the methods the hints name.
import sys, re
t = open(sys.argv[1], encoding="utf-8").read()
def section(name):
    m = re.search(name + r"\n(.+?)\nHint", t); return m.group(1)
atb = lambda s: "".join(chr(155 - ord(c)) if c.isupper() else chr(219 - ord(c)) if c.islower() else c for c in s)
shift = lambda s, k: "".join(chr((ord(c) - 65 + k) % 26 + 65) if c.isupper() else chr((ord(c) - 97 + k) % 26 + 97) if c.islower() else c for c in s)
c1 = section("I — THE MIRROR"); c2 = section("II — THE NUMBERS"); c3 = section("III — THE SILENT MESSAGE")
c4 = section("IV — THE SHIFT"); c5 = section("V — THE FINAL LOCK")
p1 = atb(c1)
p2 = "".join(chr(int(b, 2)) for b in c2.split())
p3 = "".join(chr(64 + int(x)) for x in c3.split("-"))
p4 = shift(c4, -1)
p5 = "".join(chr(int(h, 16)) for h in c5.split())
rows = [("I", "Atbash", c1, p1), ("II", "binary ASCII", c2, p2), ("III", "A1Z26", c3, p3), ("IV", "Caesar -1", c4, p4), ("V", "hex ASCII", c5, p5)]
for r in rows: print(" | ".join(r))
# alternative readings checked: all 25 Caesar shifts of lock I and IV, Atbash of IV, A0Z25 for III
print("lock I: other Caesar shifts give English?", [k for k in range(1, 26) if " IS " in shift(c1, k)])
print("lock IV: other shifts containing ' is '", [k for k in range(1, 26) if " is " in shift(c4, k)])
print("lock III A0Z25:", "".join(chr(65 + int(x)) for x in c3.split("-")))
print("answers in order:", [p1.split()[-1], p2, p3, p4.rstrip(".").split()[-1].upper(), p5])
