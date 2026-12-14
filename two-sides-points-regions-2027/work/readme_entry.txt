README cell (paste inside the generated collection region, then run build_readme.py):

<td align="center" valign="top" width="25%">
<a href="https://doranchak.github.io/misc-crypto-mysteries/two-sides-points-regions-2027"><img src="thumbnails/two-sides-points-regions-2027.jpg" width="180" alt="Isosceles triangle with ten points on each equal side, every pair joined by straight segments, regions coloured by number of sides and white dots where three or four segments meet"></a><br>
<a href="https://doranchak.github.io/misc-crypto-mysteries/two-sides-points-regions-2027">The Official* Shape of 2027 (regions in a triangle, OEIS A332953)</a><br>
</td>

Thumbnail SPEC line for thumbnails/build_thumbnails.py (image = exact n=10 render made by work/render_png.py; full triangle, white pad):

    "two-sides-points-regions-2027": ("two-sides-points-regions-2027/img/n10_regions.png", (40, 30, 960, 1120), None),

(No SHOTS line needed. thumbnails/two-sides-points-regions-2027.jpg has already been generated with this spec via
build_thumbnails.build(), using python -B; build_thumbnails.py itself was not edited.)

Status: solved (identified and reproduced). 2027 = OEIS A332953(10), reproduced exactly; the problem is identified
(Shannon & Sloane 2020, "stained glass window" family) and generalised as far as the literature allows: exact identity,
generic upper bound, hyperbola/duality criterion, a proven prime-step recurrence, the solved harmonic twin (A332358).
A closed formula for general n remains an OPEN problem (as the video and OEIS say); that is a property of the
mathematics, not an unsolved part of the puzzle.

README introduction: this is the first pure math/geometry entry (no cipher, no hidden message). The current intro
("homemade symbol alphabets ... ciphers ... number codes, layered digital encodings and messages hidden in images ...")
does not cover it. If you want it reflected, a minimal addition would be something like "... and the odd math or
geometry puzzle (counting problems, open OEIS sequences)". Your call; the entry works without it.
