#!/bin/sh
# How the original-grille evidence frame was obtained (video itself is not stored in the repo).
# Video: "Unintentional ASMR: I Show Spyology Book in More Detail", Patrick's Attic, 2022-07-18
# https://www.youtube.com/watch?v=LbQCC2XgTis  (the grille is laid on the card at ~18:27-18:40)
set -e
D=${1:-/tmp/spyology-video}
mkdir -p "$D/f" "$D/h"
yt-dlp -q --no-playlist -f "bv*[height<=720][ext=mp4]/b[height<=720]" -o "$D/spy.%(ext)s" "https://www.youtube.com/watch?v=LbQCC2XgTis"
# one frame every 3 s for contact sheets (to find the insert), then 2 fps around 18:25-18:45
ffmpeg -loglevel error -i "$D/spy.mp4" -vf "fps=1/3,scale=320:-1" "$D/f/%05d.jpg"
ffmpeg -loglevel error -ss 1105 -t 20 -i "$D/spy.mp4" -vf "fps=2" "$D/h/%03d.png"
# frame 025 (t = 1105 + 12 s = 18:37) cropped to the card -> src/video/patricks-attic-LbQCC2XgTis-18m37s-grille-on-card.jpg
