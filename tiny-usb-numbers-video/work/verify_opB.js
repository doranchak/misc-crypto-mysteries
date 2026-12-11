const { encode } = require('./chain.js');
const fs = require('fs');
const load = id => { const f = fs.readdirSync('source').find(x => x.startsWith('comment_' + id)); return fs.readFileSync('source/' + f, 'utf8').replace(/^\D*(Page|Pages)[^:]*:/, '').match(/\d+/g).map(Number).filter(n => n >= 1 && n <= 26); };
const op = [...load('g6p3foh'), ...load('g6pcjvm'), ...load('g6pcnrg')];
const tail = " saw was bleak and dark in time the mind grew with sadness there within the brew of madness the plans of schemes pulled at the reams of the man's most wicked dreams he stood in wa";
const opS = ' ' + op.join(' ') + ' ';
let best = null;
for (let pad = 0; pad < 24; pad++) {
  const e = encode('x'.repeat(pad) + tail + 'zzzz', 'B');
  const eS = ' ' + e.join(' ') + ' ';
  // longest prefix of op (after skipping first k numbers) found in e
  for (const k of [0, 2, 4, 8, 16, 40]) {
    let lo = 0, hi = op.length - k;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (eS.includes(' ' + op.slice(k, k + m).join(' ') + ' ')) lo = m; else hi = m - 1; }
    if (!best || lo > best.len) best = { pad, k, len: lo };
  }
}
console.log('op numbers', op.length, 'best exact run', best);
