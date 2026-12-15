#!/bin/zsh
# Cut 12-second 1080p clips around each episode chapter of the Mike's Mic LOST S3 recap
# (YouTube rqaR-e2et3U, chapters from the video description) plus the S4 hint moment
# (YouTube IAMktjDaEEA, 2:30-2:45).  Clips go to ./clips (relative to this script's folder,
# NOT committed: copyright + size).  Then run:
#   /opt/homebrew/bin/python3.11 -I extract_cards.py clips
#   /opt/homebrew/bin/python3.11 -I build_map.py
cd "${0:A:h}"
mkdir -p clips
times=(5:01 16:34 24:45 32:29 40:07 49:59 56:50 1:03:22 1:12:26 1:18:08 1:22:36 1:32:10 1:42:21 1:50:20 1:58:21 2:05:21 2:12:38 2:16:53 2:22:59 2:32:15 2:43:46 2:50:40 3:01:19)
i=1
for t in $times; do
  s=0; for x in ${(s.:.)t}; do s=$((s*60+x)); done
  n=$(printf "%02d" $i)
  yt-dlp -q -f 137 --download-sections "*$((s-3))-$((s+9))" -o "clips/ep$n.%(ext)s" "https://www.youtube.com/watch?v=rqaR-e2et3U"
  i=$((i+1))
done
yt-dlp -q -f 137 --download-sections "*150-165" -o "clips/s4_hint.%(ext)s" "https://www.youtube.com/watch?v=IAMktjDaEEA"
# auto-captions (used to confirm the spoken keys)
yt-dlp -q --skip-download --write-auto-subs --sub-langs en --sub-format vtt -o "clips/%(id)s.%(ext)s" \
  "https://www.youtube.com/watch?v=IAMktjDaEEA" "https://www.youtube.com/watch?v=rqaR-e2et3U"
