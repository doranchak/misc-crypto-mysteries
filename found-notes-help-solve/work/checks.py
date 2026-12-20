"""Hidden-message checks on the (redacted) transcription of the r/Decoders 1ibx04g notes.
usage: python3 -I checks.py > ../results/checks.txt"""
import re, itertools
N1 = ["Hit me ON","Mssgr when","UR DONE","Lets hang while he","goes. I got sum you'll","wanna take part in.",
      "Eddy","Buddy that lets him","stay in the shed. Died.","Eddy has the whole","crib to himself.",
      "Said come take","some stuff while","I can.... its loaded","bro, 1/4 mil. @lea"]
ART = ["Hed PE","Nonpoint","Tom Macdonald, Madchild & Nova Rocka","Madchild","(Hed) PE","Seether","Justin Time"]
TIT = ["OVERdue","That Day","","watergate","closer","Save Today","MOI Chez To"]
def letters(s): return re.sub('[^A-Za-z]','',s)
def show(name, s): print(f"{name:42s} {s}")
words1 = re.findall(r"[A-Za-z']+", ' '.join(N1))
show("note1 line initials", ''.join(letters(l)[0] for l in N1 if letters(l)))
show("note1 line finals", ''.join(letters(l)[-1] for l in N1 if letters(l)))
show("note1 word initials", ''.join(w[0] for w in words1))
show("note1 word finals", ''.join(w[-1] for w in words1))
show("note1 capitals only", ''.join(c for c in ' '.join(N1) if c.isupper()))
show("note1 2nd letter of each line", ''.join(letters(l)[1] for l in N1 if len(letters(l))>1))
show("note2 artist initials", ''.join(letters(a)[0] for a in ART))
show("note2 title initials", ''.join(letters(t)[0] if t else '?' for t in TIT))
show("note2 capitals only", ''.join(c for c in ' '.join(ART+TIT) if c.isupper()))
L = letters(' '.join(N1)).upper()
for n in range(2, 8):
    for o in range(n):
        s = L[o::n]
        # report only whether a common English word of 4+ letters occurs
        hits = [w for w in ("THE","AND","HELP","LOVE","MEET","CALL","TEXT","SEX","DRUG","CASH","GUN","KILL","HOUSE","MONEY","CHEAT","SECRET") if w in s]
        if len(set(hits)-{"THE","AND"}): show(f"note1 every {n}th from {o}", ','.join(hits))
print("note1 letters:", len(L), " words:", len(words1))
