const { encode, decode } = require('./chain.js');
const fs = require('fs');
const op = fs.readFileSync(process.argv[2], 'utf8').replace(/^[^:]*:/, '').match(/\d+/g).map(Number);
const d = decode(op);
console.log(d.scheme, d.phase, d.badBlocks, JSON.stringify(d.plain));
const e = encode('There once was a man wh', 'A');
console.log('encoder reproduces OP page-1 prefix:', op.slice(0, e.length - 8).join(' ') === e.slice(0, e.length - 8).join(' '), e.length);
console.log(e.slice(0, 24).join(' '));
