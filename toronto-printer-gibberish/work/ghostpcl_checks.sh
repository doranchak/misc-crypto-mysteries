#!/bin/sh
# Interpreter checks for the Toronto printer-gibberish report.
#   1. GhostPCL renders work/reconstructed.pxl (the decoded fragment wrapped in a minimal job).
#   2. GhostPCL prints the 40 visible bytes as PC-8 text in Courier (what a text-mode printer does).
#   3. Ghostscript's own PCL XL driver writes the same rectangle, for comparison.
# Needs: Ghostscript 10.x with gpcl6 (Homebrew ghostscript), and GhostPCL's PCL fonts:
#   mkdir -p "$FONTS"; curl -o "$FONTS/NimbusMono-Regular.ttf" \
#     https://raw.githubusercontent.com/ArtifexSoftware/ghostpdl/master/pcl/urwfonts/NimbusMono-Regular.ttf
# Usage: FONTS=/path/to/urwfonts OUT=/tmp/out sh work/ghostpcl_checks.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
: "${FONTS:?set FONTS to a folder holding NimbusMono-Regular.ttf}"
: "${OUT:=$HERE/out}"
: "${PY:=python3}"   # needs numpy, scipy, Pillow for make_images.py
mkdir -p "$OUT"

"$PY" -I "$HERE/pclxl.py" > "$OUT/pclxl.txt"

# 1. reconstructed job -> 600 dpi page (expect one row of 4161 black pixels at y=1693, x=192..4352)
PCLFONTSOURCE="$FONTS/" gpcl6 -dNOPAUSE -dBATCH -sDEVICE=pnggray -r600 \
  -sOutputFile="$OUT/recon.png" "$HERE/reconstructed.pxl"

# 2. the 40 visible bytes as PC-8 (ESC(10U) Courier 10 cpi, transparent print data (ESC&p#X)
"$PY" -I - "$HERE/decode.json" "$OUT/pc8text.pcl" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
vis = bytes(x["b"] for x in d["bytes"] if x["kind"] == "seen")
E = b"\x1b"
s = E + b"E" + E + b"(10U" + E + b"(s0p10h12v0s0b4099T" + E + b"&a0R" + E + b"&a0C" \
    + E + b"&p%dX" % len(vis) + vis + b"\x0c"
open(sys.argv[2], "wb").write(s)
EOF
PCLFONTSOURCE="$FONTS/" gpcl6 -dNOPAUSE -dBATCH -sDEVICE=pnggray -r300 \
  -sOutputFile="$OUT/pc8text.png" "$OUT/pc8text.pcl"

# 3. Ghostscript pxlmono on the same rectangle (clip + fill), for comparison
cat > "$OUT/rule.ps" <<'EOF'
%!PS
<< /PageSize [612 792] >> setpagedevice
newpath 23.04 588.72 moveto 522.36 588.72 lineto 522.36 588.84 lineto 23.04 588.84 lineto closepath eoclip
newpath 23.04 588.72 moveto 522.36 588.72 lineto 522.36 588.84 lineto 23.04 588.84 lineto closepath fill
showpage
EOF
gs -q -dNOPAUSE -dBATCH -dSAFER -sDEVICE=pxlmono -r600 -sOutputFile="$OUT/rule_pxlmono.pxl" "$OUT/rule.ps"
xxd "$OUT/rule_pxlmono.pxl" | tail -6

"$PY" -I "$HERE/make_images.py" "$OUT"
