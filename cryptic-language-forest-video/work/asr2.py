import sys, whisper, numpy as np
m = whisper.load_model("large-v3-turbo")
for fn in sys.argv[1:]:
    a = whisper.load_audio(fn)
    mel = whisper.log_mel_spectrogram(whisper.pad_or_trim(a), n_mels=m.dims.n_mels).to(m.device)
    _, probs = m.detect_language(mel)
    top = sorted(probs.items(), key=lambda kv: -kv[1])[:4]
    print("==", fn, "lang:", [(k, round(v, 3)) for k, v in top])
    for lang in ["en", None]:
        for temp in [0, 0.4]:
            r = m.transcribe(fn, language=lang, temperature=temp, condition_on_previous_text=False)
            print(f"  lang={lang} T={temp}:", r["text"].strip())
