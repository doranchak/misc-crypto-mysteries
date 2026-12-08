"""Whisper word timestamps on the reversed left channel (voice segment)."""
import sys, json, whisper
m = whisper.load_model("large-v3-turbo")
fn, off, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
r = m.transcribe(fn, language="en", temperature=0, word_timestamps=True, condition_on_previous_text=False)
words = []
for s in r["segments"]:
    for w in s["words"]:
        # reversed clip: clip time u maps to original time off - u
        words.append({"w": w["word"].strip(), "p": round(w["probability"], 3),
                      "rev_start": round(w["start"], 2), "rev_end": round(w["end"], 2),
                      "orig_start": round(off - w["end"], 2), "orig_end": round(off - w["start"], 2)})
json.dump({"text": r["text"].strip(), "words": words}, open(out, "w"), indent=1)
print(r["text"].strip())
for w in words: print(w)
