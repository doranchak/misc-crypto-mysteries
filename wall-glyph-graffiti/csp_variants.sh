#!/bin/zsh
# exact word-pattern search for reversed / boustrophedon readings over all word lists
D=${WORDLISTS:-/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/672232bb-7d29-4e51-866a-467a65b2db3d/scratchpad/dl}
PY=/opt/homebrew/bin/python3.11
# reliable word groups with their line numbers
typeset -a W N
W=(DFK EGHIAC AHIU CDBA OP QPA BRSK EGHJAC AHG CDBA IAE FKXEKA IAU AP); N=(2 2 2 3 4 4 4 4 5 5 6 6 7 8)
revw(){ echo $1 | /usr/bin/rev; }
mk(){ # $1 = all|even|odd
  out=()
  for i in {1..${#W}}; do
    w=$W[$i]; n=$N[$i]
    if [[ $1 == all || ( $1 == even && $((n%2)) == 0 ) || ( $1 == odd && $((n%2)) == 1 ) ]]; then out+=$(revw $w); else out+=$w; fi
  done
  echo ${(j: :)out}
}
for v in all even odd; do
  C=$(mk $v)
  for f in $D/*_50k.txt; do
    l=${${f:t}%_50k.txt}
    r=$(CORE="$C" TLIM=15 timeout 40 $PY csp_solver.py $f 20000 1 IJ | head -2 | tr '\n' ' ')
    echo "$v | $l | $r"
  done
done
