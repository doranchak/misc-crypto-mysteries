const { encode, decode } = require('./chain.js');
const fs = require('fs');
const s = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const plain = 'There once was a man who was terribly alone he met a young lady whom she called him her own when she was through she broke his heart in the end he fell apart';
const e = encode(plain, 'A');
console.log('encoded', e.length, 'ocr', s.nums.length, 'identical:', e.join(' ') === s.nums.join(' '));
if (e.join(' ') !== s.nums.join(' ')) { let i = 0; while (e[i] === s.nums[i]) i++; console.log('first diff at', i, e.slice(i - 3, i + 5), s.nums.slice(i - 3, i + 5)); }
const d = decode(s.nums); console.log(JSON.stringify(d.plain), d.badBlocks);
