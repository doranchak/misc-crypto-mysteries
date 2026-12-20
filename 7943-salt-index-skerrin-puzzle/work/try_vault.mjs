// Try candidate 32-hex marks against the site's vault entries (same PBKDF2/AES-GCM as the page).
// Reads vault.js as text (never executes it). Usage: node try_vault.mjs vault.js [vault.js...] -- KEY1 KEY2 ...
import fs from 'fs'; import crypto from 'crypto';
const args = process.argv.slice(2); const sep = args.indexOf('--');
const files = args.slice(0, sep), keys = args.slice(sep + 1);
for (const f of files) {
  const items = [...fs.readFileSync(f, 'utf8').matchAll(/"([A-Za-z0-9+/=]+)"/g)].map(m => Buffer.from(m[1], 'base64'));
  for (const key of keys) for (const [n, d] of items.entries()) {
    const k = crypto.pbkdf2Sync(Buffer.from(key, 'utf8'), d.subarray(0, 16), 135000, 32, 'sha256');
    const ct = d.subarray(28, d.length - 16), tag = d.subarray(d.length - 16);
    try {
      const dc = crypto.createDecipheriv('aes-256-gcm', k, d.subarray(16, 28)); dc.setAuthTag(tag);
      const pt = Buffer.concat([dc.update(ct), dc.final()]);
      console.log('OPEN', f, n, key); fs.writeFileSync(`${f}.${n}.json`, pt);
    } catch { }
  }
  console.log('done', f, items.length, 'items x', keys.length, 'keys');
}
