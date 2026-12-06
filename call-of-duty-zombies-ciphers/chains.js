/* chains.js - layer-by-layer recipes for the 11 ciphers in the "For Mr. Oranchak" imgur album.
 * Each cipher has `dec` (ciphertext -> plaintext, as the solvers peeled it) and, where the
 * construction is reversible, `enc` (plaintext -> ciphertext in Treyarch's order).
 * A step is { op, note, f }, where f maps a value (string or Uint8Array) to the next value.
 * Requires zcrypto.js (ZC) and data.js (ZDATA). */
(function (root) {
'use strict';
const ZC = root.ZC || (typeof require !== 'undefined' && require('./zcrypto.js'));
const D = root.ZDATA || (typeof require !== 'undefined' && require('./data.js'));
const IV8 = ZC.asciiIV(8), IV16 = ZC.asciiIV(16);
const S = (op, note, f, inGameOnly) => ({ op, note, f, inGameOnly: !!inGameOnly });   // inGameOnly: a repair that only applies to the printed text
const asText = v => typeof v === 'string' ? v : ZC.latin1(v);
const utf8 = v => typeof v === 'string' ? v : ZC.str(v);
const stripNul = s => s.replace(/\0+$/g, '');
const nums = (s, base) => s.trim().split(/\s+/).map(x => String.fromCharCode(parseInt(x, base))).join('');
const toNums = (s, base, w) => Array.from(s, c => c.charCodeAt(0).toString(base).padStart(w, '0')).join(' ');
const hexPairs = s => Array.from(s, c => c.charCodeAt(0).toString(16).padStart(2, '0')).join(' ');
const wrap = (s, n) => s.match(new RegExp('.{1,' + n + '}', 'g')).join('\n');
const KEYED6 = 'zombiesacdfghjklnpqrtuvwxy';   // plain a..z -> cipher (keyword ZOMBIES)
const SUB6 = Array.from('abcdefghijklmnopqrstuvwxyz', (_, i) => 'abcdefghijklmnopqrstuvwxyz'[KEYED6.indexOf('abcdefghijklmnopqrstuvwxyz'[i])]).join(''); // cipher index -> plain

/* Rev-11: what Playfair destroyed and the solvers put back by hand (from the published restored text) */
const REV11_PADDING_X = [31, 133, 179, 215, 235, 345, 383, 427, 459];   // in the Playfair output
const REV11_J = [10, 21, 63, 66, 169, 177, 189, 227, 250, 296, 337, 340, 353, 373, 386, 387, 422, 433];
const REV11_DOTS = [46, 83, 165, 179, 201, 222, 233, 241, 264, 270, 352];
/* Rev-8: the "63" pair missing at a line wrap of the texture */
const REV8_INSERT_AT = 131;
/* Rev-2: the "79" pair missing near the end of the second page (Randomiser's repair, 22 Feb 2026) */
const REV2_INSERT_AT = 2940;

/* Base64-decode a stream that contains one garbled stretch (a CFB-8 deletion): decode up to it,
 * mark it, and resume at whichever offset after it decodes to the most printable text. */
function b64WithHole(t) {
  const ok = c => /[A-Za-z0-9+/=\s]/.test(c); let g = -1; for (let i = 0; i < t.length; i++) if (!ok(t[i])) { g = i; break; }
  if (g < 0) return ZC.str(ZC.unb64(t));
  let last = g; for (let i = g; i < Math.min(t.length, g + 16); i++) if (!ok(t[i])) last = i;
  const a = g - g % 4, k = g - a, head = ZC.unb64(t.slice(0, a)), part = ZC.unb64(t.slice(a, g) + 'A'.repeat(4 - k)).slice(0, Math.floor(k * 6 / 8));
  let best = null;
  for (let r = last + 1; r < last + 5; r++) { const tail = ZC.str(ZC.unb64(t.slice(r))); const sc = Array.from(tail).filter(ch => /[ -~\n\r]/.test(ch)).length / Math.max(1, tail.length);
    if (!best || sc > best.sc) best = { sc, tail }; }
  return ZC.str(ZC.concat(head, part)) + ' ⟦text lost with the missing ciphertext⟧ ' + best.tail;
}
const CIPHERS = [
{ id: 'tg4', title: 'The Giant #4', map: 'The Giant (2016)', album: 1, image: 'images/01_ZGhlTyp.jpeg',
  where: 'Paper headed "TheGiant"', status: 'solved', solvedBy: 'xggy / u/Icy_Sheepherder_9444 (with GPT-6 Astra)', when: 'announced 7 Sep 2026',
  layers: ['XXTEA'], key: 'TheGiant',
  published: 'Even though I put a bullet in his brain, I believe the summoning key was successful in extracting him…I mean…me… I hope you get him Maxis.',
  ct: D.tg4,
  dec: [ S('Base64 decode', '192 characters → 144 bytes (36 words)', v => ZC.unb64(v)),
         S('XXTEA decrypt', 'key "TheGiant" right-padded with NULs to 16 bytes; little-endian words; whole message is one block', v => ZC.xxtea('TheGiant').dec(v)),
         S('UTF-8', 'the ellipses are U+2026 (3 bytes each)', v => utf8(v)) ],
  enc: [ S('UTF-8, pad to 4', 'NUL-pad to a multiple of 4 bytes (XXTEA works on 32-bit words, at least 2)', v => { let b = ZC.utf8(v); const n = Math.max(8, Math.ceil(b.length / 4) * 4); const o = new Uint8Array(n); o.set(b); return o; }),
         S('XXTEA encrypt', 'key "TheGiant"', v => ZC.xxtea('TheGiant').enc(v)),
         S('Base64 encode', '', v => ZC.b64(v)) ] },

{ id: 'rev1', title: 'Revelations #1', map: 'Revelations (2016)', album: 8, image: 'images/08_YnufTix.png',
  where: 'Torn scrap, one line', status: 'solved', solvedBy: 'Randomiser', when: '11 Apr 2026',
  layers: ['Beaufort', 'RC2-ECB', 'reverse', 'Rijndael-256-ECB'], key: 'ZOMBIES / Zombies',
  published: 'The many worlds are now one.',
  ct: D.rev1,
  dec: [ S('Beaufort', 'key ZOMBIES over A–Z a–z (52 letters); digits, + and / pass through and do not use key letters', v => ZC.beaufort(v.trim(), 'ZOMBIES')),
         S('Base64 decode', '64 characters → 48 bytes', v => ZC.unb64(v)),
         S('RC2 decrypt (ECB)', 'key "Zombies", mcrypt RC2 (1024 effective bits)', v => ZC.ecbDecrypt(ZC.RC2('Zombies'), v)),
         S('strip NUL padding, reverse', 'the RC2 plaintext was a reversed Base64 string + newline', v => ZC.reverse(stripNul(asText(v)).replace(/\n$/, ''))),
         S('Base64 decode', '', v => ZC.unb64(v)),
         S('Rijndael-256 decrypt (ECB)', '32-byte block; key "Zombies" NUL-padded to 16 bytes', v => ZC.ecbDecrypt(ZC.Rijndael('Zombies', 32), v)),
         S('text', 'strip NUL padding', v => stripNul(utf8(v))) ],
  enc: [ S('Rijndael-256 encrypt (ECB)', 'NUL-padded to 32 bytes (Treyarch\'s text ended with a newline)', v => ZC.ecbEncrypt(ZC.Rijndael('Zombies', 32), ZC.utf8(v))),
         S('Base64, reverse, + newline', '', v => ZC.reverse(ZC.b64(v)) + '\n'),
         S('RC2 encrypt (ECB)', 'NUL-padded to 8', v => ZC.ecbEncrypt(ZC.RC2('Zombies'), ZC.fromLatin1(v))),
         S('Base64 encode', '', v => ZC.b64(v)),
         S('Beaufort', 'key ZOMBIES, 52-letter alphabet (self-inverse)', v => ZC.beaufort(v, 'ZOMBIES')) ] },

{ id: 'rev2', title: 'Revelations #2', map: 'Revelations (2016)', album: 3, image: 'images/03_aJh4pzP.png',
  where: 'Two-page book of hex', status: 'solved', solvedBy: 'Randomiser (credit: JessesOcean)', when: '22 Feb 2026',
  layers: ['hex', 'Base64', 'DES-CFB8', 'Bacon'], key: 'Zombies',
  published: 'SAMANTHA FINALLY LEFT THE HOUSE TODAY SHE WAS THE LAST ONE I UNDERSTAND HOW HARD IT WAS FOR HER BUT SHE KNOWS THIS WORLD IS BIG AND BEAUTIFUL AND NEEDS TO BE EXPLORED I AM SURE SHE WILL SEE THE OTHERS ALONG HER TRAVELS HONESTLY I WILL MISS HER THE MOST I MUST ADMIT IT LOOKS LIKE I AM NOT NEEDED ANYMORE RETIREMENT HERE I COME IT S TIME TO PACK UP ALL THE CHALK BOXES AND MACHINES AND GO BEHIND THE SCENES GO TO THAT GODDAMN WHITE SAND BEACH I HAVE THOUGHT ABOUT FOR AGES AND CHILL I MEAN NOTHING CAN GO WRONG NOW SIGNING OFF M',
  ct: D.rev2,
  dec: [ S('remove the stray "v"', 'one non-hex letter in the texture', v => v.replace(/v/g, ''), true),
         S('insert the missing "79"', 'between "38 4c 42" and "2f 67 41", next to the last line of the second page (Randomiser\'s repair); without it the Base64 ends one character short', v => { const p = v.trim().split(/\s+/); p.splice(REV2_INSERT_AT, 0, '79'); return p.join(' '); }, true),
         S('hex → ASCII', '2,954 characters of Base64 (+CRLF)', v => ZC.latin1(ZC.unhex(v))),
         S('Base64 decode', '', v => ZC.unb64(v)),
         S('DES decrypt (CFB-8)', 'key "Zombies" (the tracker says ZOMBIES; only Zombies works), IV "00000000"; the Bacon text ends with six newlines', v => ZC.cfb8Decrypt(ZC.DES('Zombies'), v, IV8)),
         S('Bacon (26-letter)', 'A=AAAAA … Z=BBAAB; one Bacon word per English word; the last word is the sign-off initial M', v => ZC.baconDecode(asText(v).replace(/[^AB ]/g, ''))) ],
  enc: [ S('Bacon (26-letter) + 6 newlines', 'the newlines are in Treyarch\'s intermediate text', v => ZC.baconEncode(v) + '\n\n\n\n\n\n'),
         S('DES encrypt (CFB-8)', 'key "Zombies"', v => ZC.cfb8Encrypt(ZC.DES('Zombies'), ZC.fromLatin1(v), IV8)),
         S('Base64 + CRLF', '', v => ZC.b64(v) + '\r\n'),
         S('ASCII → hex pairs', '', v => hexPairs(v)) ] },

{ id: 'rev5', title: 'Revelations #5', map: 'Revelations (2016)', album: 2, image: 'images/02_Y0taC69.png',
  where: 'Large torn sheet of Base64', status: 'solved', solvedBy: 'Randomiser (credit: JessesOcean)', when: '22 Feb 2026',
  layers: ['RC2-CFB8', 'reverse', 'hex', 'Blowfish-CFB8', 'Base64', 'LOKI97-CFB8'], key: 'Zombies',
  published: 'August, 1946. OSS report final T-7. All of the Group 935 and Division 9 facilities we were able to procure have been dismantled and crated. We have 215 scientists heading back to the United States for orientation. July, 1947. OSS asset transfer request. We are requesting that Dr. Shuster be transferred to Broomstick and the Titan Project because of extensive intimacy with Group 935\'s long range rockets. If approved, we will have him onsite at White Sands for the first Titan Project test as an observer. As you know it is imperative that we advance Titan quickly and reach the anomaly before the Russians.',
  ct: D.rev5,
  dec: [ S('Base64 decode', '', v => ZC.unb64(v)),
         S('RC2 decrypt (CFB-8)', 'key "Zombies", IV "00000000" → a hex string', v => ZC.cfb8Decrypt(ZC.RC2('Zombies'), v, IV8)),
         S('reverse', '', v => ZC.reverse(asText(v).trim())),
         S('hex decode', '', v => ZC.unhex(v)),
         S('Blowfish decrypt (CFB-8)', 'standard (big-endian) Blowfish, key "Zombies" → Base64 text', v => ZC.cfb8Decrypt(ZC.Blowfish('Zombies'), v, IV8)),
         S('Base64 decode', 'step missing from the tracker write-up', v => ZC.unb64(asText(v))),
         S('LOKI97 decrypt (CFB-8)', 'key "Zombies" in a zeroed 32-byte key buffer, IV "0000000000000000"', v => ZC.cfb8Decrypt(ZC.LOKI97('Zombies'), v, IV16)),
         S('UTF-8', '', v => utf8(v)) ],
  enc: [ S('LOKI97 encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.LOKI97('Zombies'), ZC.utf8(v), IV16)),
         S('Base64 + 5 newlines', 'the newlines are in Treyarch\'s intermediate text', v => ZC.b64(v) + '\n\n\n\n\n'),
         S('Blowfish encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.Blowfish('Zombies'), ZC.fromLatin1(v), IV8)),
         S('hex, reverse, + 6 newlines', '', v => ZC.reverse(ZC.hex(v)) + '\n\n\n\n\n\n'),
         S('RC2 encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.RC2('Zombies'), ZC.fromLatin1(v), IV8)),
         S('Base64, wrap 50', '', v => wrap(ZC.b64(v), 50)) ] },

{ id: 'rev6', title: 'Revelations #6', map: 'Revelations (2016)', album: 9, image: 'images/09_MQrzVPL.png',
  where: 'Torn sheet of 3-digit decimals', status: 'solved', solvedBy: 'Randomiser (credit: JessesOcean)', when: '22 Feb 2026',
  layers: ['decimal', 'reverse', 'hex', 'Serpent-CFB8', 'substitution'], key: 'Zombies',
  published: 'oh zombies what will we do when your gone life without you will be dull but it is time to go somewhere new and sing a new song',
  ct: D.rev6,
  dec: [ S('decimal ASCII', '3-digit codes → a hex string', v => nums(v, 10).trim()),
         S('reverse', '', v => ZC.reverse(v)),
         S('hex decode', '', v => ZC.unhex(v)),
         S('Serpent decrypt (CFB-8)', 'key "Zombies" NUL-padded to 16 bytes, IV "0000000000000000"', v => ZC.cfb8Decrypt(ZC.Serpent('Zombies'), v, IV16)),
         S('keyed substitution', 'plain a–z ↔ cipher ZOMBIESACDFGHJKLNPQRTUVWXY (the tracker\'s inverse table has e/s and u/w wrong)', v => ZC.substitute(asText(v), SUB6)) ],
  enc: [ S('keyed substitution', 'ZOMBIES alphabet', v => ZC.unsubstitute(v.toLowerCase(), SUB6)),
         S('Serpent encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.Serpent('Zombies'), ZC.fromLatin1(v), IV16)),
         S('hex, reverse', '', v => ZC.reverse(ZC.hex(v))),
         S('decimal ASCII', '', v => toNums(v + '\r\n', 10, 3)) ] },

{ id: 'rev7', title: 'Revelations #7 (Origins trench paper)', map: 'Revelations (2016)', album: 4, image: 'images/04_xITLBze.png',
  where: 'Hex in 5-groups', status: 'solved', solvedBy: 'Nick Bettencourt (credit: GPT-6 Astra Ultra; Randomiser\'s AMSCO lead)', when: '21–22 Sep 2026',
  layers: ['Blowfish-compat-CFB8', 'HEX', 'AMSCO (CrypTool, buggy)', 'group 5', 'reverse'], key: 'Zombies / 1947038265',
  published: D.rev7_published_plaintext.trim(),
  ct: D.rev7,
  dec: [ S('reverse the grouped text', 'the stray "83" at the start is the tail of a 5-group', v => ZC.reverse(v.trim().split(/\s+/).join(' '))),
         S('drop spaces', '1,092 hex digits survive', v => v.replace(/\s+/g, '')),
         S('invert AMSCO 1947038265', 'CrypTool-Online never printed the column labelled 0: 2 digits × 84 rows = 168 digits lost (shown as ?)', v => ZC.amscoInvert(v, '1947038265', ZC.amscoFullLen(v.length))),
         S('rebuild the lost nibbles', 'depth-first CFB-8 search: keep only fillings whose plaintext is ASCII/typographic UTF-8 → 64 complete ciphertexts for the paper; pick the one that reads as English', v => {
           const lay = ZC.rev7LayoutFromHex(v); const r = ZC.rev7Search(lay); const bf = ZC.Blowfish('Zombies', true);
           const scored = r.candidates.map(c => ({ c, t: ZC.str(ZC.cfb8Decrypt(bf, c, IV8)) }));
           if (!scored.length) throw new Error('no filling decrypts to text');
           const inGame = scored.find(s => /psey is still/.test(s.t) && /cover was blown/.test(s.t) && /reads: ‘I am/.test(s.t) && /careful\.\n\n\n\n$/.test(s.t));
           const best = inGame || scored.slice().sort((a, b) => ZC.englishScore(b.t) - ZC.englishScore(a.t))[0];
           CIPHERS_BY_ID.rev7.candidates = scored; CIPHERS_BY_ID.rev7.chosen = scored.indexOf(best); return best.c; }),
         S('Blowfish-compat decrypt (CFB-8)', 'little-endian Blowfish, key "Zombies" (7 bytes), IV "00000000"', v => ZC.cfb8Decrypt(ZC.Blowfish('Zombies', true), v, IV8)),
         S('UTF-8', '', v => utf8(v)) ],
  enc: [ S('Blowfish-compat encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.Blowfish('Zombies', true), ZC.utf8(v), IV8)),
         S('uppercase hex', '', v => ZC.hex(v).toUpperCase()),
         S('AMSCO (CrypTool-Online 2008 code)', 'key 1947038265; the column labelled 0 is silently dropped', v => ZC.amscoCrypTool(v, '1947038265')),
         S('group in 5s, reverse', '', v => ZC.reverse(ZC.group5(v))) ] },

{ id: 'rev8', title: 'Revelations #8', map: 'Revelations (2016)', album: 6, image: 'images/06_z6xcP3y.jpeg',
  where: 'Two-page book of hex', status: 'solved', solvedBy: 'Randomiser (credit: JessesOcean)', when: '22 Feb 2026',
  layers: ['hex', 'reverse', 'hex', 'Blowfish-compat-CFB8', 'Base64'], key: 'Zombies',
  published: 'Final entry: I have run out of pages for this journal so it seems fitting that this is my last entry. I am leaving the house today for good, and I dont think I will ever return. Father has been gone for many years now, and I miss him. I think of him often. Monty says he is not dead but has just evolved into a new form. I guess you can say that Monty is my father now, really the father to all of us kids that grew up at the house. We know the sacrifices that were made to get us here and keep us safe. I will always love them for that. A debt that can never be repaid. Monty was going to  take me to the lake today to go swimming. I love floating in the water with the warm sun dancing on the surface and watching the clouds slowly pass overhead. Sometimes I think I see father in those clouds looking down at me and I smile-I know he will always be with me. Samantha',
  ct: D.rev8,
  dec: [ S('insert the missing "63"', 'between pair 131 and 132 (a line wrap in the texture)', v => { const p = v.trim().split(/\s+/); p.splice(REV8_INSERT_AT, 0, '63'); return p.join(' '); }, true),
         S('hex → ASCII', 'a 2,304-digit hex string + CRLF', v => ZC.latin1(ZC.unhex(v)).replace(/\s+/g, '')),
         S('reverse', '', v => ZC.reverse(v)),
         S('hex decode', '', v => ZC.unhex(v)),
         S('Blowfish-compat decrypt (CFB-8)', 'key "Zombies", IV "00000000" → Base64 text', v => ZC.cfb8Decrypt(ZC.Blowfish('Zombies', true), v, IV8)),
         S('Base64 decode, marking the hole', '8 garbled Base64 bytes near the end: 5–21 ciphertext bytes are missing from the texture, first flagged by Randomiser (see report)', v => b64WithHole(asText(v))),
         S('UTF-8', '', v => utf8(v)) ],
  enc: [ S('Base64 + newline', '', v => ZC.b64(ZC.utf8(v)) + '\n'),
         S('Blowfish-compat encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.Blowfish('Zombies', true), ZC.fromLatin1(v), IV8)),
         S('hex, reverse', '', v => ZC.reverse(ZC.hex(v))),
         S('ASCII → hex pairs', '', v => hexPairs(v + '\r\n')) ] },

{ id: 'rev9', title: 'Revelations #9', map: 'Revelations (2016)', album: 5, image: 'images/05_bq5h0MG.png',
  where: 'Torn sheet of Base64', status: 'solved', solvedBy: 'Randomiser (credit: JessesOcean)', when: '22 Feb 2026',
  layers: ['DES-CFB8', 'decimal', 'reverse', 'Base64', 'Twofish-CFB8'], key: 'Zombies',
  published: 'My love we are now flowing among the stars, among creation, as one. I love this feeling. Me too. Where shall we go. Everywhere my love…Everywhere.',
  ct: D.rev9,
  dec: [ S('Base64 decode', '', v => ZC.unb64(v)),
         S('DES decrypt (CFB-8)', 'key "Zombies" → 3-digit decimal codes', v => ZC.cfb8Decrypt(ZC.DES('Zombies'), v, IV8)),
         S('decimal ASCII', '', v => nums(asText(v), 10)),
         S('reverse', '', v => ZC.reverse(v).trim()),
         S('Base64 decode', '', v => ZC.unb64(v)),
         S('Twofish decrypt (CFB-8)', 'key "Zombies" NUL-padded to 16 bytes, IV "0000000000000000"', v => ZC.cfb8Decrypt(ZC.Twofish('Zombies'), v, IV16)),
         S('UTF-8', '', v => utf8(v)) ],
  enc: [ S('Twofish encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.Twofish('Zombies'), ZC.utf8(v), IV16)),
         S('Base64, reverse, CRLF', '', v => ZC.reverse(ZC.b64(v)) + '\r\n'),
         S('decimal ASCII + 2 newlines', '', v => toNums(v, 10, 3) + '\n\n'),
         S('DES encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.DES('Zombies'), ZC.fromLatin1(v), IV8)),
         S('Base64, wrap', '', v => wrap(ZC.b64(v), 75)) ] },

{ id: 'rev10', title: 'Revelations #10', map: 'Revelations (2016)', album: 7, image: 'images/07_uwfQkGF.png',
  where: 'Two half-pages of hex', status: 'solved', solvedBy: 'JessesOcean (RC4 layer, 13 Feb 2026) & Randomiser', when: '22 Feb 2026',
  layers: ['hex', 'RC4', 'octal', 'hex', 'SAFER+-CFB8'], key: 'Zombies',
  published: 'With the blood secured, Samuel, Russman, Abigail, and Marlton have been taken care of permanently. I buried them under the island prison below the lab. No one will ever find them. Not even Monty. There is not much time left. –R',
  ct: D.rev10,
  dec: [ S('hex decode', '', v => ZC.unhex(v)),
         S('RC4', 'key "Zombies" → 3-digit octal codes', v => ZC.RC4('Zombies', v)),
         S('octal ASCII', '→ a hex string', v => nums(asText(v), 8)),
         S('hex decode', '', v => ZC.unhex(v)),
         S('SAFER+ decrypt (CFB-8)', 'key "Zombies" NUL-padded to 16; libmcrypt word order; IV "0000000000000000"', v => ZC.cfb8Decrypt(ZC.SaferPlus('Zombies'), v, IV16)),
         S('UTF-8', '', v => utf8(v)) ],
  enc: [ S('SAFER+ encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.SaferPlus('Zombies'), ZC.utf8(v), IV16)),
         S('hex', '', v => ZC.hex(v)),
         S('octal ASCII + 4 newlines', '', v => toNums(v, 8, 3) + '\n\n\n\n'),
         S('RC4', '', v => ZC.RC4('Zombies', ZC.fromLatin1(v))),
         S('hex', '', v => ZC.hex(v)) ] },

{ id: 'rev11', title: 'Revelations #11', map: 'Revelations (2016)', album: 10, image: 'images/10_PcM55CK.jpeg',
  where: 'Letter pairs on stained paper ("cipher where the huge breakthrough happened")', status: 'solved', solvedBy: 'Randomiser', when: '10 Mar 2026 (outer layers 4 Oct 2025)',
  layers: ['reverse', 'ROT', 'Playfair', 'Trifid'], key: 'ZOMBIES',
  display: 'I was there in my visions. It seems so real. I am Pablo. As we were preparing for battle the four called Primis raised their staves in unison releasing a great energy that surrounded our whole army. We found a sudden surge of strenght and confidence for the battle ahead. Images flashed before my eyes. Future or past I could not tell. I saw many strange worlds pass before me with shadowy creatures devouring all that lay before them. In the final image I saw all humanity consumed. To this day I feel that something lingers in my being placed there by the staves.',
  published: 'iwasthereinmyvisions.itseemssoreal.iampablo.aswewerepreparingforbattlethefourcalledprimusraisedtheirstavesinunisonreleasingagreatenergythatsurroundedourwholearmy.wefoundasuddensurgeofstrengthandconfidenceforthebattleahead.imagesflashedbeforemyeyes.futureorpasticouldnottell.isawmanystrangeworldspassbeforemewithshadowycreaturesdevouringallthatlaybeforethem.inthefinalimageisawallhumanityconsumed.tothisdayifeelthatsomethinglingersinmybeingplacedtherebythestaves.',
  ct: D.rev11,
  dec: [ S('reverse', 'whole text, letters and pairs', v => ZC.reverse(v.replace(/\s+/g, ''))),
         S('ROT −6', 'the ciphertext never uses "p", which ROT−6 turns into the Playfair-less "j"', v => ZC.rot(v, -6)),
         S('Playfair decrypt', 'key ZOMBIES (I=J): z o m b i / e s a c d / f g h k l / n p q r t / u v w x y', v => ZC.playfair('ZOMBIES').dec(v)),
         S('drop padding X', '9 padding x\'s removed (8 between doubled letters + 1 final); 2 genuine x\'s kept', v => Array.from(v).filter((c, i) => !REV11_PADDING_X.includes(i)).join(''), true),
         S('restore J and "."', 'Playfair cannot carry j or "."; the solver put back 18 j\'s and 11 periods (positions from the published solve)', v => {
           const a = Array.from(v); for (const i of REV11_J) a[i] = 'j'; let s = a.join(''); for (const d of REV11_DOTS) s = s.slice(0, d) + '.' + s.slice(d); return s; }, true),
         S('Trifid decrypt', 'alphabet a–z then "."; cube coordinates (layer, column, row); period = whole message (462)', v => ZC.trifid().dec(v)) ],
  enc: [ S('normalize', 'lower case, letters and "." only', v => v.toLowerCase().replace(/[^a-z.]/g, '')),
         S('Trifid encrypt', 'a–z., whole-message period', v => ZC.trifid().enc(v)),
         S('Playfair encrypt', 'key ZOMBIES; j→i, "." dropped, x between doubles, x pad', v => ZC.playfair('ZOMBIES').enc(v.replace(/\./g, ''))),
         S('ROT +6', '', v => ZC.rot(v, 6)),
         S('reverse, pairs', '', v => ZC.reverse(v).match(/.{1,2}/g).join(' ')) ] },

{ id: 'rev12', title: 'Revelations #12', map: 'Revelations (2016)', album: 11, image: 'images/11_iuy8Goa.png',
  where: 'Torn sheet of lower-case hex', status: 'solved', solvedBy: 'Randomiser (credit: JessesOcean)', when: '22 Feb 2026',
  layers: ['hex', 'XTEA-CFB8', 'reverse', 'ROT'], key: 'Zombies',
  published: 'Now that the many worlds are one, it has all reset. There are no Apothicon, Keepers, or 115 knocking around to cause trouble. Now I can focus on the children, making sure they grow up in a better place. –M',
  ct: D.rev12,
  dec: [ S('hex decode', '', v => ZC.unhex(v)),
         S('XTEA decrypt (CFB-8)', 'key "Zombies" NUL-padded to 16, big-endian words (mcrypt), IV "00000000"', v => ZC.cfb8Decrypt(ZC.XTEA('Zombies'), v, IV8)),
         S('UTF-8, drop the 3 trailing newlines, reverse', 'reverse by code point so the en dash survives', v => ZC.reverse(utf8(v).replace(/\n+$/, ''))),
         S('ROT −6', '', v => ZC.rot(v, -6)) ],
  enc: [ S('ROT +6, reverse, + 3 newlines', '', v => ZC.reverse(ZC.rot(v, 6)) + '\n\n\n'),
         S('XTEA encrypt (CFB-8)', '', v => ZC.cfb8Encrypt(ZC.XTEA('Zombies'), ZC.utf8(v), IV8)),
         S('hex', '', v => ZC.hex(v)) ] },
];
const CIPHERS_BY_ID = {}; CIPHERS.forEach(c => { CIPHERS_BY_ID[c.id] = c; });

function run(steps, input) { const out = []; let v = input;
  for (const s of steps) { try { v = s.f(v); out.push({ op: s.op, note: s.note, value: v }); } catch (e) { out.push({ op: s.op, note: s.note, error: String(e && e.message || e) }); break; } }
  return out; }

const API = { CIPHERS, CIPHERS_BY_ID, run, REV11_J, REV11_DOTS, REV11_PADDING_X, REV8_INSERT_AT };
if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.ZCHAINS = API;
})(typeof window !== 'undefined' ? window : globalThis);
