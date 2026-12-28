#!/bin/zsh
cd /Users/doranchak/projects/github/misc-crypto-mysteries/seven-year-old-problem-cipher
for rep in 1 2 3; do for m in tsh tsv; do for om in K Z; do for rv in 0 1 2 3; do echo "$m $om $rv"; done; done; done; done | xargs -P 7 -L 1 sh -c 'T0=2 T1=0.3 ./work/sqsolve /private/tmp/claude-501/s/386591563603/scratchpad/5g.bin OYUGGSQYWROSDJWMAETOQDTRRSTOHUTJLXWTOSFSROSJCRHFFOGSFBPHFXQWFWLXQBRTNOSSGACFHDWDDFLWTMIGPICLBODFVVTSROEJFXDQWRROACQWCLAONORSAYQBRTNOLBBSMHITOJHIAUHQTRFXTIIODXITDHALAXTMXTSEPDE $0 $1 $2 last 3 8000000 $RANDOM' >> results/ts_runs.txt
