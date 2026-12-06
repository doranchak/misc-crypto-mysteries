// Minimal Node loader for the Cfreq.codes audio codec (xwf_codec, Rust -> WebAssembly).
//
// The codec is xWorld Studio's own code. This repo does NOT include a copy: it is
// fetched from cfreq.codes at run time (the server sends it with
// Access-Control-Allow-Origin: *), or read from a local file you supply.
// The glue below replaces the wasm-bindgen JavaScript shipped with the site's
// decode worker (assets/decode-worker-*.js) and app bundle (assets/app-*.js).
//
// Exports used (as called by cfreq.codes/app):
//   wasm_audio_decode(i16_ptr, n, sampleRate) -> envelope bytes
//   wasm_audio_encode(env_ptr, n)             -> Int16 PCM @ 44100 Hz
//   wasm_envelope_pack(name?, link?, payload?) -> envelope bytes
//   wasm_envelope_unpack(env_ptr, n)           -> WasmEnvelope {name, link, payload, has_sig}

import fs from "fs";

export const DEFAULT_WASM_URL = "https://cfreq.codes/assets/xwf_codec_bg-kKHkZftA.wasm";
// sha256 of the build used for this report (fetched 2026-12-06)
export const KNOWN_SHA256 = "428d1118550ec4aa176842a3de5254ec0398bff26a666c41bfacd10a5a26411e";

export async function loadCodec(src = DEFAULT_WASM_URL) {
  let bytes;
  if (/^https?:/.test(src)) {
    const r = await fetch(src);
    if (!r.ok) throw new Error(`fetch ${src}: HTTP ${r.status} (the hashed file name changes when cfreq.codes redeploys; ` +
      `open https://cfreq.codes/app/, find assets/xwf_codec_bg-*.wasm and pass its URL or a local copy)`);
    bytes = new Uint8Array(await r.arrayBuffer());
  } else bytes = fs.readFileSync(src);

  let y;
  const td = new TextDecoder("utf-8", { ignoreBOM: true, fatal: true }), te = new TextEncoder();
  const u8 = () => new Uint8Array(y.memory.buffer);
  const str = (p, n) => td.decode(u8().subarray(p >>> 0, (p >>> 0) + n));
  const imports = { "./xwf_codec_bg.js": {
    __wbg_Error_9dc85fe1bc224456: (p, n) => Error(str(p, n)),
    __wbg___wbindgen_throw_bbadd78c1bac3a77: (p, n) => { throw Error(str(p, n)); },
    __wbindgen_init_externref_table: () => {
      const t = y.__wbindgen_externrefs, b = t.grow(4);
      t.set(0, undefined); t.set(b, undefined); t.set(b + 1, null); t.set(b + 2, true); t.set(b + 3, false);
    },
  } };
  const { instance } = await WebAssembly.instantiate(bytes, imports);
  y = instance.exports; y.__wbindgen_start();

  const takeErr = (i) => { const e = y.__wbindgen_externrefs.get(i); y.__externref_table_dealloc(i); return e; };
  const putBytes = (b) => { const p = y.__wbindgen_malloc(b.length, 1) >>> 0; u8().set(b, p); return [p, b.length]; };
  const takeBytes = (p, n) => { const out = u8().subarray(p, p + n).slice(); y.__wbindgen_free(p, n, 1); return out; };

  return {
    wasmBytes: bytes,
    /** samples: Int16Array (mono), sampleRate: number -> Uint8Array envelope */
    decode(samples, sampleRate) {
      const p = y.__wbindgen_malloc(samples.length * 2, 2) >>> 0;
      new Int16Array(y.memory.buffer).set(samples, p / 2);
      const r = y.wasm_audio_decode(p, samples.length, sampleRate);
      if (r[3]) throw takeErr(r[2]);
      return takeBytes(r[0], r[1]);
    },
    /** envelope: Uint8Array -> Int16Array PCM at 44100 Hz */
    encode(envelope) {
      const [p, n] = putBytes(envelope);
      const r = y.wasm_audio_encode(p, n);
      if (r[3]) throw takeErr(r[2]);
      const pcm = new Int16Array(y.memory.buffer, r[0], r[1]).slice();
      y.__wbindgen_free(r[0], r[1] * 2, 2);
      return pcm;
    },
    /** name?: string, link?: string, payload?: Uint8Array -> Uint8Array envelope */
    pack(name, link, payload) {
      const [np, nl] = name == null ? [0, 0] : putBytes(te.encode(name));
      const [lp, ll] = link == null ? [0, 0] : putBytes(te.encode(link));
      const [pp, pl] = payload == null ? [0, 0] : putBytes(payload);
      const r = y.wasm_envelope_pack(np, nl, lp, ll, pp, pl);
      if (r[3]) throw takeErr(r[2]);
      return takeBytes(r[0], r[1]);
    },
    unpack(envelope) {
      const [p, n] = putBytes(envelope);
      const r = y.wasm_envelope_unpack(p, n);
      if (r[2]) throw takeErr(r[1]);
      const h = r[0];
      const s = (f) => { const e = f(h); if (!e[0]) return null; const t = str(e[0], e[1]); y.__wbindgen_free(e[0], e[1], 1); return t; };
      const b = (f) => { const e = f(h); if (!e[0]) return null; return takeBytes(e[0], e[1]); };
      const out = { name: s(y.wasmenvelope_name), link: s(y.wasmenvelope_link),
        payload: b(y.wasmenvelope_payload), has_sig: y.wasmenvelope_has_sig(h) !== 0 };
      y.__wbg_wasmenvelope_free(h, 0);
      return out;
    },
  };
}

/** Read a PCM16 WAV (any chunk order). Returns {sampleRate, channels, samples: Int16Array (channel 0)} */
export function readWav16(path) {
  const buf = fs.readFileSync(path);
  if (buf.toString("ascii", 0, 4) !== "RIFF" || buf.toString("ascii", 8, 12) !== "WAVE") throw new Error("not a RIFF/WAVE file");
  let off = 12, sr = 0, ch = 1, bits = 0, data = null;
  while (off + 8 <= buf.length) {
    const id = buf.toString("ascii", off, off + 4), sz = buf.readUInt32LE(off + 4);
    if (id === "fmt ") { ch = buf.readUInt16LE(off + 10); sr = buf.readUInt32LE(off + 12); bits = buf.readUInt16LE(off + 22); }
    if (id === "data") data = buf.subarray(off + 8, off + 8 + sz);
    off += 8 + sz + (sz & 1);
  }
  if (bits !== 16 || !data) throw new Error("only 16-bit PCM WAV is supported here");
  const all = new Int16Array(data.buffer.slice(data.byteOffset, data.byteOffset + data.length));
  const mono = new Int16Array(all.length / ch);
  for (let i = 0; i < mono.length; i++) mono[i] = all[i * ch];
  return { sampleRate: sr, channels: ch, samples: mono };
}

export function wav16(pcm, sampleRate = 44100) {
  const n = pcm.length * 2, h = Buffer.alloc(44);
  h.write("RIFF", 0); h.writeUInt32LE(36 + n, 4); h.write("WAVEfmt ", 8); h.writeUInt32LE(16, 16);
  h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(sampleRate, 24); h.writeUInt32LE(sampleRate * 2, 28);
  h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write("data", 36); h.writeUInt32LE(n, 40);
  return Buffer.concat([h, Buffer.from(pcm.buffer, pcm.byteOffset, n)]);
}
