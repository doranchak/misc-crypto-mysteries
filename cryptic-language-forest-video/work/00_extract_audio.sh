#!/bin/sh
# Re-create the working audio files from a local copy of the video:
#   yt-dlp -f bestvideo+bestaudio https://www.youtube.com/watch?v=YnRSGVQ2WbQ
#   sh work/00_extract_audio.sh "<downloaded .webm>"
# Run from the report folder. Outputs go to data/ (not kept in git).
set -e
V="$1"
mkdir -p data
ffmpeg -hide_banner -loglevel error -y -i "$V" -vn -ac 2 -ar 48000 data/audio_stereo.wav
ffmpeg -hide_banner -loglevel error -y -i data/audio_stereo.wav -ac 1 data/audio_mono.wav
ffmpeg -hide_banner -loglevel error -y -i data/audio_stereo.wav -af "pan=mono|c0=c0" data/left.wav
ffmpeg -hide_banner -loglevel error -y -i data/audio_stereo.wav -af "pan=mono|c0=c1" data/right.wav
# voice clip (3.0-9.6 s), reversed, for Whisper
ffmpeg -hide_banner -loglevel error -y -ss 3.0 -to 9.6 -i data/left.wav -af areverse data/voice_left_rev.wav
echo "done:"; ls -la data
# next steps (python = /opt/homebrew/bin/python3.11):
#   python work/rtty_decode.py data/audio_mono.wav 16 31.5 --mark-low
#   python work/asr_words.py data/voice_left_rev.wav 9.6 results/reversed_speech_words.json
#   python work/track_specks.py "$V" 0 63 60 <all_specks.json>   (then keep moving specks only)
#   python work/figures.py ; python work/media_finish.py <dir of 1 fps frames>
#   node work/test_rtty_js.js media/rtty_burst.mp3 results/rtty_chars.json
