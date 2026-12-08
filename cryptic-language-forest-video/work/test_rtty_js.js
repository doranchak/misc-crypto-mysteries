// node test: decode the real clip, round-trip the encoder
// usage: node work/test_rtty_js.js media/rtty_burst.mp3 results/rtty_chars.json   (needs ffmpeg for mp3 input)
const fs = require("fs"), R = require("../tools/rtty.js"), cp = require("child_process");
const buf = /\.wav$/i.test(process.argv[2]) ? fs.readFileSync(process.argv[2])
  : cp.execFileSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", process.argv[2], "-ac", "1", "-c:a", "pcm_s16le", "-f", "wav", "-"]);
const w = R.parseWav(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
const r = R.decode(w.x, w.sr, { mark: 1608, space: 1790, baud: 45.45 });
console.log("clip:", w.sr, "Hz,", w.x.length, "samples;", r.chars.length, "chars; stop ok", r.chars.filter(c => c.stopOk).length);
console.log(JSON.stringify(r.text));
const rev = R.decode(w.x, w.sr, { mark: 1790, space: 1608, baud: 45.45 });
console.log("wrong polarity:", JSON.stringify(rev.text.slice(0, 40)));
const us = R.decode(w.x, w.sr, { mark: 1608, space: 1790, baud: 45.45, variant: "us" });
console.log("US-TTY figs:", JSON.stringify(us.text));
const msg = "HELLO. I WISH I COULD SAY I'M OK. BUT WITH EACH DAY, I FEEL MORE GUILT.";
const codes = R.textToCodes(msg, "ita2", { unshiftAfterFigs: true });
const y = R.synth(codes.map(c => c.code), { sampleRate: 12000, mark: 1608, space: 1790 });
const back = R.decode(y, 12000, { mark: 1608, space: 1790 });
console.log("round trip ok:", back.text === msg, JSON.stringify(back.text));
// compare code sequence with the clip
const clipCodes = r.chars.map(c => c.code).join(","), encCodes = codes.map(c => c.code).join(",");
console.log("encoder codes == clip codes:", clipCodes === encCodes);
if (clipCodes !== encCodes) { console.log(clipCodes); console.log(encCodes); }
fs.writeFileSync(process.argv[3], JSON.stringify(r.chars.map(c => ({ t: +(c.t + 16.2).toFixed(3), tc: +c.t.toFixed(4), code: c.code, ch: c.ch, shift: c.shift, stopOk: c.stopOk }))));
