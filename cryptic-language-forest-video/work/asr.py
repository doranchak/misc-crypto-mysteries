import sys, whisper
m = whisper.load_model("large-v3-turbo")
for fn in sys.argv[1:]:
    r = m.transcribe(fn, language="en", word_timestamps=True, temperature=0)
    print("==", fn)
    for s in r["segments"]:
        print(f"  [{s['start']:6.2f}-{s['end']:6.2f}] {s['text']}")
