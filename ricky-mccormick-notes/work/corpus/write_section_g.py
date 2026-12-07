"""Write the prose of report section G (from results/corpus_calibration.json) and patch the
verdict box and method notes of report_template.html.  Re-run after a new scan."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
C = json.load(open(os.path.join(RES, "corpus_calibration.json")))
cal = {c["strategy"]: c for c in C["calibration"]}
wb = C["words_by_source"]
B = lambda k: f"{wb.get(k, 0) / 1e9:.2f} billion"
M = lambda k: f"{wb.get(k, 0) / 1e6:.0f} million"
e = cal["skel_noH_E"]
n = lambda x: f"{x:g}"
first = [c["strategy"] for c in C["calibration"] if c["rank_u9"] == 1 and c["rank_cov9"] == 1]

text = f'''<p>This pushes the abbreviation idea as far as a computer can. Every sentence of a <b>{C["words_scanned"] / 1e9:.2f}-billion-word</b> English corpus was reduced under 11 rules and compared with McCormick's letters. The corpus: Project Gutenberg ({B("pg")} words), OpenSubtitles 2018 ({B("subs")}), AO3 fan fiction ({B("ao3")}), IMSDb film scripts ({M("imsdb")}), Gutenberg poetry ({M("gpoetry")}), 30 English Bibles ({M("bible")}), creepypastas ({M("creepy")}) and Poetry Foundation poems ({M("poetryfound")}). Song lyrics were left out.</p>
<p>McCormick's lines were cut into 48 segments at brackets and digits, with spaces and hyphens ignored. Rules that keep or add E are compared with the letters as written. Rules that drop every E are compared with the letters with every E removed, which reads E as a spacer. A phrase counts when it starts and ends on whole words and its reduced form matches a stretch of a segment with at most 2 edits (substitutions, insertions or deletions). The base score is letters matched − 3 × edits. The browser below adds terms for letters removed, phrase length, corpus count and chance, with weights you can set. The C scanner (<span class="mono">work/corpus/abbrscan.c</span>) reads the whole corpus in about 4½ minutes on 10 cores.</p>
<p><b>What turns up.</b> The best match anywhere is 15 letters. NOTES line 2, <span class="mono">MTSE-CTSE-WSE-FRTSE</span>, reduces from "those acts whose fruits" (Project Gutenberg) if vowels and H are dropped and every word ends with an E. Next come NOTES line 7, <span class="mono">TRSE-MKSEN-MRSE</span> = "others makes numerous" (13 letters); P1 line 5, <span class="mono">RCBRNSE NT SSNE</span> = "…born he sent his son into" (11 letters, vowels and H dropped); and P1 line 9, <span class="mono">FLRSE PRSE ONDE</span> = "floors piers and" (13 letters, 1 edit). Nothing longer exists in 7 billion words, and no match covers more than part of one line.</p>
<p><b>Calibration.</b> The same scan also ran against 8 null target sets with the same segment lengths. There are three letter-level nulls (two order-2 Markov chains of McCormick's letters, and one shuffle). There are two global unit shuffles (his own E-ended units in random order across both pages). And there are three within-line unit shuffles: each segment keeps its own units, in random order. The table counts distinct matched strings, so his repeated NCBE, WLD and PRSE count once. Bold marks a McCormick value above all eight nulls.</p>'''

after = f'''<p><b>Reading the table.</b> Rules that drop H get 2–4 times as many matches as rules that keep it, for McCormick and the nulls alike. His letters have almost no H, while English is full of TH, SH, CH and WH. Against the letter-level and global-unit nulls McCormick does look better. Under "drop vowels and H, end each word with E" he has {e["real"]["u9"]} strings scoring 9 or more, against {n(e["letter_null"]["u9"])} and {n(e["unit_null"]["u9"])}. That excess sits in the hyphenated NOTES lists (lines 1, 2 and 7), and <b>it disappears against the within-line shuffles</b>. The same lines with their units scrambled match just as well ({e["lineA"]["u9"]}, {e["lineB"]["u9"]} and {e["lineC"]["u9"]} strings). The scrambled line 7 even gives "the others makes numerous", 15 letters, as long as the best real match. Only {len(first)} rule of eleven ({", ".join(first) or "none"}) puts McCormick first of the nine sets on both counts, about what chance gives (≈ 1.2 of 11).</p>
<p>So McCormick's units are shaped like the skeletons of short English words ending in S. That fits plurals, or a habit of writing S + E at word ends. But a search of 7 billion words finds no sign that their order spells English phrases. A reading built from corpus phrase matches can't be told apart from the same letters in random order.</p>'''

open(os.path.join(RES, "corpus_section.html"), "w").write(text)
open(os.path.join(RES, "corpus_tag.html"), "w").write('<span class="tag neg">no phrase-level signal</span>')

# the reading paragraph goes after the table: append it via the template placeholder
t = os.path.join(HERE, "..", "report_template.html")
s = open(t).read()
if "__G_AFTER__" not in s:
    a = '<div class="scroll">__TABLE_CORPUS__</div>\n'
    assert a in s
    s = s.replace(a, a + "__G_AFTER__\n")
open(os.path.join(RES, "corpus_after.html"), "w").write(after)

# verdict bullet + method notes
old = "A solver that allows a letter substitution as well gets only part of the way from null to control. Readings like Kravcik's are underdetermined: any short consonant string fits dozens of words.</li>"
new = ("A solver that allows a letter substitution as well gets only part of the way from null to control. Readings like Kravcik's are underdetermined: any short consonant string fits dozens of words. "
       f"A search of {C['words_scanned'] / 1e9:.1f} billion words of English under 11 reduction rules (<a href=\"#corpus\">test G</a>, with a phrase browser) finds matches of up to 15 letters, such as NOTES line 2 → \"those acts whose fruits\". "
       "But the same lines with their units scrambled match just as well.</li>")
if old in s:
    s = s.replace(old, new)
old = '<li>English reference text: five Project Gutenberg novels'
new = ('<li><span class="mono">work/corpus/</span>: test G. <span class="mono">make_targets.py</span> (McCormick segments + 8 null sets), '
       '<span class="mono">abbrscan.c</span> (11 reduction rules, 5-letter seeds, banded edit distance ≤ 2, whole-word ends), '
       '<span class="mono">feed.py</span> + <span class="mono">run_scan.sh</span> (corpus streaming; the corpora themselves are not in the repo), '
       '<span class="mono">aggregate.py</span> → <span class="mono">results/corpus_*.json</span>, <span class="mono">write_section_g.py</span>.</li>\n'
       '<li>English reference text: five Project Gutenberg novels')
if "work/corpus/</span>: test G" not in s:
    assert old in s
    s = s.replace(old, new, 1)
open(t, "w").write(s)

p = os.path.join(HERE, "..", "build_report.py")
b = open(p).read()
if "__G_AFTER__" not in b:
    a = '       .replace("__G_TEXT__", G_TEXT)'
    assert a in b
    b = b.replace(a, a + '\n       .replace("__G_AFTER__", open("results/corpus_after.html").read())')
    open(p, "w").write(b)
print("ok", first)
