// Rev-8 gap: whole-phrase guesses re-encrypted with the rest of the letter; MATCH only if the surviving post-gap ciphertext reappears. Includes a planted positive control.
// usage: node work/rev8_gap_phrases.js ./zcrypto.js data/public_transcriptions
const ZC = require(require('path').resolve(process.argv[2])); const fs = require('fs'); const D = process.argv[3];
const pairs0 = fs.readFileSync(D + '/rev8.txt', 'utf8').trim().split(/\s+/);
const ins = pairs0.slice(0, 131).concat(['63'], pairs0.slice(131));
const bf = ZC.Blowfish('Zombies', true);
const C = ZC.unhex(ZC.reverse(ZC.latin1(ZC.unhex(ins.join(''))).replace(/\s+/g, '')));
const got = ZC.latin1(ZC.cfb8Decrypt(bf, C, ZC.asciiIV(8)));
const head = ZC.str(ZC.unb64(got.slice(0, 1100)));          // text up to "...and I smil"
const pre = head.slice(0, head.lastIndexOf('smil')) + 'smile-';
const post = 'lways be with me. Samantha\r\n';
const tail = ZC.hex(C.slice(1111));                          // genuine post-gap ciphertext (49 bytes -> after resync)
const gaps = ['I know he will a','I know that he will a','I know he will be a','I know he is a','I know he would a','I know that he is a',
 ' I know he will a','I know he’ll a','I know he\'ll a','I know he will forever a','I know he is with me a','I know he will a','I know Father will a',
 'I know he will a','I know he is watching a','I knew he would a','I know he shall a','I know he will be there a','I know he is here and will a',
 'i know he will a','I know he will alw…a','I know He will a','I know he will al','I know he will always a','I know, he will a','I know  he will a',
 'I know he wil a','I know he will  a','I know he will, a','I know that he\'ll a','I know he\'s going to a'];
const tried = new Set();
for (const g of gaps) { if (tried.has(g)) continue; tried.add(g);
  const T = ZC.b64(ZC.utf8(pre + g + post)) + '\n';
  const E = ZC.cfb8Encrypt(bf, ZC.fromLatin1(T), ZC.asciiIV(8));
  const ok = ZC.hex(E).endsWith(tail);
  const bytes = ZC.utf8(g).length;
  console.log((ok ? 'MATCH ' : 'no    ') + bytes + 'B  ' + JSON.stringify(g));
}
// positive control: plant a made-up 16-byte gap, delete 13 ciphertext bytes, and check the test finds it
{ const plant = 'I know he will a';  // any text
  const T = ZC.b64(ZC.utf8(pre + 'Y know he will a' + post)) + '\n';
  const E = ZC.cfb8Encrypt(bf, ZC.fromLatin1(T), ZC.asciiIV(8));
  const Cdel = ZC.concat(E.slice(0, 1103), E.slice(1116));
  const tl = ZC.hex(Cdel.slice(1111, 1140));
  for (const g of ['I know he will a', 'Y know he will a']) { const T2 = ZC.b64(ZC.utf8(pre + g + post)) + '\n';
    const E2 = ZC.cfb8Encrypt(bf, ZC.fromLatin1(T2), ZC.asciiIV(8)); console.log('control', g, ZC.hex(E2).includes(tl)); }
  // and the decrypted-with-deletion text shows the same 8-byte garble signature
  const d = ZC.latin1(ZC.cfb8Decrypt(bf, Cdel, ZC.asciiIV(8))); console.log('control garble:', JSON.stringify(d.slice(1100, 1120)));
}
// robust re-test (substring of 29 genuine bytes)
const tl2 = ZC.hex(C.slice(1111, 1140));
let any = false; for (const g of tried) { const T = ZC.b64(ZC.utf8(pre + g + post)) + '\n'; const E = ZC.cfb8Encrypt(bf, ZC.fromLatin1(T), ZC.asciiIV(8)); if (ZC.hex(E).includes(tl2)) { any = true; console.log('robust MATCH', g); } }
console.log('robust any match:', any);
