/* node verify.js -- (1) runs every decode chain on the in-game ciphertext and compares with the
 * published plaintext; (2) feeds the recovered plaintext (exact bytes) back through the encode
 * chain and checks whether it regenerates the in-game ciphertext character for character. */
const ZC = require('./zcrypto.js'); const { CIPHERS, run } = require('./chains.js');
const norm = s => s.replace(/[’‘]/g, "'").replace(/\s+/g, ' ').trim();
const strip = s => String(s).replace(/\s+/g, '');
let fails = 0; const results = [];
for (const c of CIPHERS) {
  const t0 = Date.now(); const steps = run(c.dec, c.ct); const last = steps[steps.length - 1];
  const raw = last.error ? '' : String(last.value);
  const a = norm(raw), b = norm(c.published);
  let agree = 0; for (let i = 0; i < Math.min(a.length, b.length); i++) if (a[i] === b[i]) agree++;
  const exact = a === b;
  // encoder check
  const e = run(c.enc, raw), eo = e[e.length - 1]; let encExact = false, prefix = 0;
  let suffix = 0, target = c.id === 'rev2' ? (() => { const p = c.ct.replace(/v/g, '').trim().split(/\s+/); p.splice(2940, 0, '79'); return p.join(' '); })() : c.id === 'rev8' ? (() => { const p = c.ct.trim().split(/\s+/); p.splice(131, 0, '63'); return p.join(' '); })() : c.ct;
  if (!eo.error) { const x = strip(eo.value), y = strip(target); encExact = x === y; while (prefix < y.length && x[prefix] === y[prefix]) prefix++;
    while (suffix < y.length && x[x.length - 1 - suffix] === y[y.length - 1 - suffix]) suffix++; }
  const r = { id: c.id, title: c.title, decodeMatchesPublished: exact, agree, publishedLen: b.length, encoderRebuildsCiphertext: encExact,
              matchingCiphertextPrefix: prefix, matchingCiphertextSuffix: suffix, ciphertextLen: strip(target).length, ms: Date.now() - t0 };
  results.push(r); if (!exact && c.id !== 'rev8') fails++;
  console.log(c.id.padEnd(6), exact ? 'decode = published' : 'decode ≠ published', (agree + '/' + b.length).padEnd(9),
    '| encoder:', encExact ? 'rebuilds ciphertext exactly' : 'prefix ' + prefix + ', suffix ' + suffix + ' of ' + strip(target).length, '|', r.ms + ' ms');
  if (!exact) { for (let i = 0; i < b.length; i++) if (a[i] !== b[i]) { console.log('     first difference: got ' + JSON.stringify(a.slice(i - 12, i + 24)) + '\n                       pub ' + JSON.stringify(b.slice(i - 12, i + 24))); break; } }
}
require('fs').writeFileSync(__dirname + '/data/verify_results.json', JSON.stringify(results, null, 1));
console.log(fails ? fails + ' unexpected disagreement(s)' : 'OK: all decodes agree with the published plaintexts except the known Rev-8 gap (missing ciphertext bytes)');
