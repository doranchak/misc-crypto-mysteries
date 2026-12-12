#!/bin/zsh
# fetch pi digits for each token (start, length = n+1) plus context, from Google's pi.delivery API
# API convention: start=0 is the leading "3", so start=k is the k-th decimal digit (1-based).
out=../results/pi_digits.tsv
: > $out
for t in 390990394+9 85663602+7 140412840+7 1785960+7 4403280+5 67145597+7 2151623+5 1815085337+9 218575664+7 167+3 692059604+9 18519828+7 \
         54+1 361+3 1394355096+9 19038+3 270037886+7 41853842+7 460601637+7 580733658+9 248+3 647329984+9 1+3 53239+5 28348749+7 131727235+7 \
         2126+3 3227672+7 2889956+7 553516+5 145591058+7; do
  x=${t%+*}; n=${t#*+}
  len=$((n+1))
  r=$(curl -s -m 30 "https://api.pi.delivery/v1/pi?start=$x&numberOfDigits=$len")
  s=$((x-5)); [ $s -lt 0 ] && s=0   # context start (start=0 is the leading "3")
  ctx=$(curl -s -m 30 "https://api.pi.delivery/v1/pi?start=$s&numberOfDigits=$((len+10))")
  print -r -- "$t"$'\t'"$r"$'\t'"$ctx" >> $out
done
cat $out
