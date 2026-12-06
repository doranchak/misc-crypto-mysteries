// Decode a Cfreq audio code from a 16-bit PCM WAV with cfreq.codes' own codec.
// Usage: node decode.mjs <file.wav> [plays=2] [codec.wasm | codec URL]
import { createHash } from "crypto";
import { loadCodec, readWav16, DEFAULT_WASM_URL, KNOWN_SHA256 } from "./cfreq_codec.mjs";

const [wavPath, playsArg, src] = process.argv.slice(2);
if (!wavPath) { console.error("usage: node decode.mjs <file.wav> [plays=2] [codec.wasm|URL]"); process.exit(2); }
const codec = await loadCodec(src || DEFAULT_WASM_URL);
const sha = createHash("sha256").update(codec.wasmBytes).digest("hex");
console.error(`codec sha256 ${sha}${sha === KNOWN_SHA256 ? " (same build as the report)" : " (different build from the report)"}`);
const { sampleRate, samples } = readWav16(wavPath);
const plays = +(playsArg || 2);   // the app asks for about two plays (~40 s) of audio
const s = new Int16Array(samples.length * plays);
for (let k = 0; k < plays; k++) s.set(samples, k * samples.length);
const t0 = Date.now();
const env = codec.decode(s, sampleRate);
const e = codec.unpack(env);
console.log(JSON.stringify({
  file: wavPath, sampleRate, seconds: +(samples.length / sampleRate).toFixed(3), plays,
  decode_ms: Date.now() - t0,
  envelope_hex: Buffer.from(env).toString("hex"),
  name: e.name, link: e.link, has_sig: e.has_sig,
  payload_hex: e.payload && Buffer.from(e.payload).toString("hex"),
  payload_text: e.payload && Buffer.from(e.payload).toString("utf8"),
}, null, 2));
