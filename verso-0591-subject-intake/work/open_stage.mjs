// Re-implementation of the verso0591.neocities.org gate (same maths as the page's own JS).
// usage: node open_stage.mjs "phrase 1" "phrase 2" ...   (the chain of phrases, oldest first)
// Derives PBKDF2-SHA256(250000) over norm(p1)|norm(p2)|..., fetches p/<id>.txt (a static file),
// AES-GCM-decrypts it and saves both the encrypted blob and the decrypted JSON in the report folder.
import { webcrypto as crypto } from "node:crypto";
import { writeFileSync, existsSync, readFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SRC = join(HERE, "..", "src", "site", "p");
const OUT = join(HERE, "..", "results", "stages");
mkdirSync(SRC, { recursive: true }); mkdirSync(OUT, { recursive: true });

const CFG = { salt: "3dd63t3mQ/V4vAiZDhR22A==", iter: 250000 };
const enc = new TextEncoder();
const norm = s => s.normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const hex = a => Array.from(a, b => b.toString(16).padStart(2, "0")).join("");

export async function derive(chain) {
  const pw = chain.map(norm).join("|");
  const base = await crypto.subtle.importKey("raw", enc.encode(pw), "PBKDF2", false, ["deriveBits"]);
  const salt = new Uint8Array([...enc.encode("VERSO-0591|"), ...b64(CFG.salt)]);
  const bits = new Uint8Array(await crypto.subtle.deriveBits(
    { name: "PBKDF2", hash: "SHA-256", salt, iterations: CFG.iter }, base, 384));
  return { pw, id: hex(bits.slice(0, 12)), key: bits.slice(16, 48) };
}

async function main() {
  const chain = process.argv.slice(2);
  const { pw, id, key } = await derive(chain);
  const cache = join(SRC, id + ".txt");
  let txt;
  if (existsSync(cache)) txt = readFileSync(cache, "utf8");
  else {
    const res = await fetch("https://verso0591.neocities.org/p/" + id + ".txt", { cache: "no-store" });
    console.log(JSON.stringify({ chain: pw, id, http: res.status }));
    if (!res.ok) return;
    txt = await res.text();
    writeFileSync(cache, txt);
  }
  const buf = b64(txt.trim());
  const k = await crypto.subtle.importKey("raw", key, "AES-GCM", false, ["decrypt"]);
  const plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: buf.slice(0, 12) }, k, buf.slice(12));
  const obj = JSON.parse(new TextDecoder().decode(plain));
  writeFileSync(join(OUT, id + ".json"), JSON.stringify({ chain, normalized: pw, id, ...obj }, null, 2));
  console.log(JSON.stringify({ chain: pw, id, type: obj.type, code: obj.code, title: obj.title,
    keys: Object.keys(obj), htmlLen: (obj.html || "").length }));
}
main().catch(e => { console.error("ERR", e.message); process.exit(1); });
