#!/bin/sh
# German LM corpus: 40 de.wikipedia articles + 4 Gutenberg books (Faust itself is NOT used, to keep the blind solve honest).
# usage: sh fetch_corpus.sh <corpus_dir>
D="$1"; mkdir -p "$D"; cd "$D" || exit 1
for t in Deutschland Liebe Musik Berlin Goethe Faust Märchen Weihnachten Wald Sommer Krieg Hamburg Rammstein Schlager Volkslied Gedicht Nacht Traum Himmel Meer Hund Katze Schule Freundschaft Tod Leben Sonne Mond Fußball Kirche Bayern Österreich Schweiz Rhein Alpen Wien München Köln Brot Bier; do
  curl -s -G "https://de.wikipedia.org/w/api.php" --data-urlencode action=query --data-urlencode prop=extracts \
    --data-urlencode explaintext=1 --data-urlencode format=json --data-urlencode redirects=1 --data-urlencode "titles=$t" \
    -A "cipher-research-script/1.0" >> raw.jsonl; echo >> raw.jsonl; sleep 0.5
done
# Heine: Deutschland. Ein Wintermärchen; Fontane: Effi Briest; Goethe: Werther Bd. 1
for id in 6079 5323 2407; do curl -sL "https://www.gutenberg.org/cache/epub/$id/pg$id.txt" -o pg$id.txt; done
