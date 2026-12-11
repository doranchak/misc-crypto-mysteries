const { encodeW, decodeW } = require('./chain.js');
const fs = require('fs');
const s = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const toks = s.toks.filter(t => t !== '?').map(Number);
const d = decodeW(toks); console.log(d.badBlocks, JSON.stringify(d.plain));
const e = encodeW('pass the test to be the best. the task is simple yet very complex. this is only the beginning for more is to come. \nthis is for');
console.log('substring:', e.join(' ').includes(toks.join(' ')));
