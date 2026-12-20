"""Read the SWET indicator positions off the SOBOL texts of cyphersolver 6936 (copied from the
unresolved chicherin-lomonosov-1921-radiogram report). A SWET dispatch repeats order and length
at both ends (a = b or e, c = e or b). Prints the four quintet values only."""
import re, sys
import swet
U = sys.argv[1]
FILES = ["work/transcripts/m2_consensus.txt", "src/other/m4_nr1c_p29_30.txt",
         "src/other/m1_4175_p23.txt", "src/other/m3_451_p25.txt"]
for f in FILES:
    lines = [l for l in open(U + "/" + f, encoding="utf-8").read().splitlines() if not l.lstrip().startswith("#")]
    g = re.findall(r"\b[0-9?]{5}\b", " ".join(lines))
    for skip in (0, 1):
        body = g[skip:]
        i = swet.indicators(body)
        same = {i["a"], i["c"]} == {i["e"], i["b"]}
        print(f.split("/")[-1], "opener dropped" if skip else "no opener", len(body), i["a"], i["c"], i["e"], i["b"], "MATCH" if same else "no match")
