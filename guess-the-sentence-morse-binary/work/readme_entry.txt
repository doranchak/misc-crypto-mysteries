1. README cell:

<td align="center" valign="top" width="25%">
<a href="https://doranchak.github.io/misc-crypto-mysteries/guess-the-sentence-morse-binary"><img src="thumbnails/guess-the-sentence-morse-binary.jpg" width="180" alt="Bit-matrix visualizer: columns of green 1 and pale 0 cells (Morse digits .---- and -----) with the decoded letters C o n v e r t, space, m o r s e printed above"></a><br>
<a href="https://doranchak.github.io/misc-crypto-mysteries/guess-the-sentence-morse-binary">“Guess the sentence” (binary ASCII written in Morse digits)</a><br>
</td>

2. Thumbnail spec (text-only report, screenshot):

SPEC:  "guess-the-sentence-morse-binary": ("shot:", (122, 799, 458, 1023), None),
SHOTS: "guess-the-sentence-morse-binary": ("guess-the-sentence-morse-binary/index.html", 1400),

(thumbnails/guess-the-sentence-morse-binary.jpg already generated and checked.)

3. Status: solved. Plaintext "Convert morse code to text into Binary".
   Body = 38 groups of 8 Morse digits (----- = 0, .---- = 1), each group an 8-bit ASCII byte MSB-first.
   Title Morse = ESROM / MORSE (mirror). r/codebreak 9sjyu2 by u/Sack_Boy-LBP11 (2018-10-30) had 0 comments; first solution here.
