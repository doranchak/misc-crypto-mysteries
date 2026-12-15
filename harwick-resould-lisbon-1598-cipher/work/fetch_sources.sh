#!/bin/sh
# Re-download every source used by the report. Run from the report folder:  sh work/fetch_sources.sh
# Large raw OCR files go to work/cache/ (not needed once results/ is built).
set -e
mkdir -p src img/pages work/cache
UA="research-script"
IA=cu31924091775290   # CSP Domestic, Elizabeth, 1598-1601 (ed. M. A. E. Green, 1869), Cornell copy on archive.org

# 1. The cyphersolver catalogue page (public face of the DECODE / jic list)
curl -sL -A "$UA" -o src/cyphersolver_1006.html https://cyphersolver.com/solve/1006.html

# 2. Archive.org metadata, page-number map, OCR text and ABBYY XML (italic flags)
curl -sL -o src/ia_${IA}_meta.json "https://archive.org/metadata/$IA"
curl -sL -o src/ia_${IA}_page_numbers.json "https://archive.org/download/$IA/${IA}_page_numbers.json"
curl -sL -o work/cache/${IA}_djvu.txt "https://archive.org/download/$IA/${IA}_djvu.txt"
curl -sL -o work/cache/${IA}_abbyy.gz "https://archive.org/download/$IA/${IA}_abbyy.gz"

# 3. Page images (printed page : archive.org leaf). Printed page n = leaf n+13 in this scan.
for pl in 3:16 9:22 10:23 25:38 33:46 41:54 43:56 55:68 56:69 65:78 66:79 70:83 71:84 91:104 97:110 98:111 \
          105:118 119:132 128:141 129:142 154:167 180:193 251:264 257:270 258:271 259:272 495:508; do
  p=${pl%%:*}; l=${pl##*:}
  [ -s img/pages/p$p.jpg ] || curl -sL -o img/pages/p$p.jpg "https://archive.org/download/$IA/page/n${l}_w2000.jpg"
done

# 4. TNA Discovery records: the letter itself (SP 94/6/44) and its siblings
curl -sL -H "Accept: application/json" -o src/tna_discovery_C6908304_SP94-6-44.json \
  "https://discovery.nationalarchives.gov.uk/API/records/v1/details/C6908304"
for q in Artson Harwick; do
  curl -sL -H "Accept: application/json" -o src/tna_discovery_search_$q.json \
    "https://discovery.nationalarchives.gov.uk/API/search/records?sps.searchQuery=$q&sps.resultsPageSize=60"
done

# 5. Samuli Kaislaniemi's transcription of the 1862 index to TNA SP 106/1-3 (Elizabethan cipher keys)
curl -sL -A "$UA" -o src/kaislaniemi_sp106-1-3_index.html \
  "https://sites.google.com/site/klaispublications/home/tna-transcriptions/sp106-1-3_index"
