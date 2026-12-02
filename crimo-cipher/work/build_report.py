"""Build ../index.html from template.html + ../data/report_data.json + the wiki source."""
import json, sys
sys.path.insert(0, '.')
from wiki2html import convert

IDTESTS = """
<p class="small muted">From the July 6, 2022 notebook “Summaries of ID tests for Crimo cipher”. Run on page 1 (3,268 digits) as digits and as Jarl's letter transcription (0=A, 1=B … 8=I, 9=K). For CryptoCrack and Bion's random forest, lower scores = more likely.</p>
<div class="scroll"><table class="t small">
<tr><th>Tool</th><th>Digits</th><th>Letter transcription</th></tr>
<tr><td><a href="https://www.cryptool.org/en/cto/ncid">NCID</a></td><td>does not accept digits</td><td>Baconian 87%, Checkerboard 4.2%</td></tr>
<tr><td>CryptoCrack</td><td>Tridigital 9, Monome-Dinome 13, Random digits 14, Homophonic 16, Nihilist sub. 16, Morbit 18, Grandpré 20</td><td>Double Checkerboard 12, Patristocrat 20, Bazeries 25, Route transp. 29</td></tr>
<tr><td>Bion's neural net</td><td>Homophonic 19/30, Monome-Dinome 4, Pollux 3, Tridigital 3, Morbit 1</td><td>Checkerboard 13, Patristocrat 13, Bazeries 3, Route transp. 1</td></tr>
<tr><td>Bion's random forest</td><td>Tridigital 13/30, Homophonic 12, Monome-Dinome 5</td><td>Checkerboard 14, Bazeries 11, Patristocrat 3</td></tr>
<tr><td>Boxentriq</td><td>Decimal code</td><td>Monoalphabetic substitution 29, Two-Square 20, Columnar 19</td></tr>
<tr><td>Statistics</td><td colspan="2">IC 106, max IC 106, max kappa 117, DIC 142, even DIC 144, 3-char repeats 30, odd-spaced repeats 50</td></tr>
</table></div>
<p class="small">Identifiers can only choose among the classes they were trained on, and none includes “typed by hand”. Their top picks (homophonic, tridigital, monome-dinome, checkerboard) are all tested directly in section 4.</p>
"""

WSJS = r"""
(function(){const T=D.ws_tests,G=D.grids;if(!T||!G)return;const el=$('ws-results');
 const sizes={};G.forEach(g=>{const k=g.height+'×'+g.width;sizes[k]=(sizes[k]||0)+1;});
 const found=G.reduce((a,g)=>a+g.words_found,0),total=G.reduce((a,g)=>a+g.words.length,0),letters=G.reduce((a,g)=>a+g.width*g.height,0);
 const ir=T.in_range;let h=`<p class="small muted">${G.length} grids, ${letters.toLocaleString()} cells; ${found} of ${total} listed words found in their grids.</p>`;
 h+=`<h4>1. Index schemes need small numbers; Arcturus's two-digit values are spread out</h4><table class="t small"><tr><th>Two-digit values (pairs at offset 0 / 1)</th><th class="num">≤ 20 (word 1–20)</th><th class="num">≤ 23 (row/column)</th><th class="num">01–26 (letter number)</th><th class="num">≤ 35 (puzzle number)</th></tr><tr><td>Arcturus</td>`+['<=20','<=23','01-26','<=35'].map(k=>`<td class="num">${Math.round(ir[0][k]*100)}% / ${Math.round(ir[1][k]*100)}%</td>`).join('')+`</tr><tr><td>Any index cipher into this book</td><td class="num">100%</td><td class="num">100%</td><td class="num">100%</td><td class="num">100%</td></tr></table>`;
 const P=T.polybius;h+=`<h4>2. Every 10×10 window of every grid as a Polybius square</h4><p>${P.n_decodes.toLocaleString()} decodings: every window position in every grid × pair offset 0/1 × digit order 0–9 or 1–9,0 × (row,col) or (col,row). Each is scored on the first 1,500 letters with English 4-grams (mean log-score; English ≈ ${fmt(T.english_ref,0)}). Because the grids contain real words, even random digits read through them score above pure gibberish. The fair comparison is with no-message streams passed through the same 26,064 decodings.</p><table class="t small"><tr><th>Input</th><th class="num">Best of all decodings</th><th class="num">Mean</th></tr>`+
  `<tr class="hl"><td>Arcturus</td><td class="num">${fmt(P.best[0][0],1)} <span class="muted small">(puzzle ${P.best[0][1]}, window ${P.best[0][2]},${P.best[0][3]})</span></td><td class="num">${fmt(P.mean,1)}</td></tr>`+
  `<tr><td>Arcturus digits shuffled</td><td class="num">${fmt(P.shuffled_best,1)}</td><td class="num">${fmt(P.shuffled_mean,1)}</td></tr>`+
  `<tr><td>Three no-message streams with Arcturus's 3-digit habits</td><td class="num">${P.markov3_best.map(v=>fmt(v,1)).join(', ')}</td><td class="num">—</td></tr>`+
  `<tr><td>Planted control: English enciphered with puzzle 1's top-left window</td><td class="num"><b>${fmt(T.polybius_control_best,1)}</b></td><td class="num">—</td></tr></table>`;
 const A=T.additive;h+=`<h4>3. The grids' letters as an additive key, at every alignment</h4><p>Key digit = letter number mod 10 (A=1 or A=0), letters read row by row or column by column through the book. Key subtracted from, subtracted by, or added to the cipher digit. Every start letter was tried, and the result scored by how many digit pairs fall in 01–26 (an A1Z26 plaintext gives 100%).</p><table class="t small"><tr><th>Key reading</th><th>A =</th><th>Operation</th><th class="num">Alignments</th><th class="num">Best share 01–26</th><th class="num">Mean</th></tr>`+A.map(r=>`<tr><td>${r.key}</td><td>${r['A=']}</td><td>${r.op}</td><td class="num">${r.n_alignments.toLocaleString()}</td><td class="num">${Math.round(r.best_share*100)}%</td><td class="num">${Math.round(r.mean*100)}%</td></tr>`).join('')+
  `<tr class="hl"><td colspan="3">Planted control: English A1Z26 + the book's key from letter 3,000</td><td class="num">${T.additive_control.n_alignments.toLocaleString()}</td><td class="num"><b>${Math.round(T.additive_control.best_share*100)}%</b> at letter ${T.additive_control.at_letter}</td><td class="num">${Math.round(T.additive_control.mean*100)}%</td></tr></table>`;
 h+=`<p>All three routes fail, while the same code recovers each planted control. Together with the publication date, there is no way the word-search book served as Arcturus's key.</p>`;
 h+=`<details class="more"><summary>Browse the 35 transcribed grids</summary><div class="ctrl"><label>Puzzle <select id="ws-pz"></select></label></div><div class="row2"><pre class="blob" id="ws-grid" style="letter-spacing:3px"></pre><div class="small" id="ws-words"></div></div></details>`;
 el.innerHTML=h;const sel=$('ws-pz');G.forEach(g=>sel.insertAdjacentHTML('beforeend',`<option value="${g.puzzle}">${g.puzzle} (${g.height}×${g.width})</option>`));
 const show=()=>{const g=G[+sel.value-1];$('ws-grid').textContent=g.rows.join('\n');$('ws-words').innerHTML=`<b>Word list</b> (${g.words_found}/${g.words.length} found in grid)<br>`+g.words.join(', ')+(g.words_missing&&g.words_missing.length?`<br><span class="muted">not found: ${g.words_missing.join(', ')}</span>`:'');};sel.onchange=show;show();})();
"""

tpl = open('template.html').read()
data = json.load(open('../data/report_data.json'))
wiki = convert(open('../source/wiki/crimo_cipher.wiki').read())
html = (tpl.replace('/*DATA*/', json.dumps(data, separators=(',', ':')))
           .replace('<!--WIKI-->', wiki)
           .replace('<!--IDTESTS-->', IDTESTS)
           .replace('/*WSJS*/', WSJS))
open('../index.html', 'w').write(html)
print('wrote ../index.html', len(html))
