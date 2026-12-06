// Make a Cfreq audio code WAV with cfreq.codes' own codec, optionally comparing it to another WAV.
// Usage: node encode.mjs --name "Transmission One" --payload "THREE RESCUES SECT" [--link URL]
//                        [--out out.wav] [--compare transmission-01.wav] [--wasm codec.wasm|URL]
import fs from "fs";
import { loadCodec, readWav16, wav16, DEFAULT_WASM_URL } from "./cfreq_codec.mjs";

const a = {}; const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i += 2) a[argv[i].replace(/^--/, "")] = argv[i + 1];
const codec = await loadCodec(a.wasm || DEFAULT_WASM_URL);
const env = codec.pack(a.name ?? null, a.link ?? null, a.payload != null ? new TextEncoder().encode(a.payload) : null);
console.log("envelope", env.length, "bytes:", Buffer.from(env).toString("hex"));
const pcm = codec.encode(env);
console.log("audio", pcm.length, "samples =", (pcm.length / 44100).toFixed(3), "s @ 44100 Hz");
const out = a.out || "cfreq-code.wav";
fs.writeFileSync(out, wav16(pcm));
console.log("wrote", out);
if (a.compare) {
  const ref = readWav16(a.compare).samples;
  let same = 0; const n = Math.min(ref.length, pcm.length);
  for (let i = 0; i < n; i++) if (ref[i] === pcm[i]) same++;
  const fileSame = Buffer.compare(fs.readFileSync(a.compare), fs.readFileSync(out)) === 0;
  console.log(`compare with ${a.compare}: ${same}/${n} samples identical (lengths ${ref.length} vs ${pcm.length}); whole file byte-identical: ${fileSame}`);
}
