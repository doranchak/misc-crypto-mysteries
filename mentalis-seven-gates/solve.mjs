// MENTALIS / TRANSMISSION 001: solve the seven gates, build the HKDF info
// string, and test the sealed AES-256-GCM message.
//
//   node mentalis-seven-gates/solve.mjs
//
// Reads source/transmission-001.txt, writes results.json.  Prints counts and
// keys only, never candidate plaintexts (a wrong key fails the GCM tag check
// anyway, so there is nothing to print).
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SRC = fs.readFileSync(path.join(HERE, 'source/transmission-001.txt'), 'utf8');
const lines = SRC.split('\n');

// ---------------------------------------------------------------- gates
function block(header) {
  const i = lines.findIndex(l => l.trim() === header);
  if (i < 0) throw new Error('missing ' + header);
  const out = [];
  for (let j = i + 1; j < lines.length && lines[j].trim() !== ''; j++) out.push(lines[j].trim());
  return out;
}
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const MORSE = {
  '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G', '....': 'H',
  '..': 'I', '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P',
  '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X',
  '-.--': 'Y', '--..': 'Z',
};
const gates = [
  { n: 'I', title: 'THE AWAKENING', principle: 'Mentalism', method: 'Acrostic: first letter of each line',
    clue: block('I / THE AWAKENING'), solve: c => c.map(l => l[0]).join('') },
  { n: 'II', title: 'THE MIRROR', principle: 'Correspondence', method: 'Reverse the letters',
    clue: block('II / THE MIRROR'), solve: c => [...c[0]].reverse().join('') },
  { n: 'III', title: 'THE FREQUENCY', principle: 'Vibration', method: 'A1Z26: number = alphabet position',
    clue: block('III / THE FREQUENCY'), solve: c => c[0].split(/\s+/).map(x => A[+x - 1]).join('') },
  { n: 'IV', title: 'THE DUALITY', principle: 'Polarity', method: 'Atbash: A↔Z, B↔Y, …',
    clue: block('IV / THE DUALITY'), solve: c => [...c[0].replace(/\s/g, '')].map(ch => A[25 - A.indexOf(ch)]).join('') },
  { n: 'V', title: 'THE CYCLE', principle: 'Rhythm', method: 'Caesar shift −1',
    clue: block('V / THE CYCLE'), solve: c => c[0].split(/\s+/).map(ch => A[(A.indexOf(ch) + 25) % 26]).join('') },
  { n: 'VI', title: 'THE ORIGIN', principle: 'Cause and Effect', method: 'International Morse code',
    clue: block('VI / THE ORIGIN'), solve: c => c[0].split(/\s+/).map(x => MORSE[x]).join('') },
  { n: 'VII', title: 'THE UNITY', principle: 'Gender', method: 'Plain text, letters spaced out',
    clue: block('VII / THE UNITY'), solve: c => c[0].replace(/\s/g, '') },
];
for (const g of gates) g.answer = g.solve(g.clue).toLowerCase();
const answers = gates.map(g => g.answer);
console.log('gates:', answers.join(' | '));

// The Kybalion, ch. II: "THE ALL IS MIND; The Universe is Mental."
const PRINCIPLE = 'the all is mind; the universe is mental';
const INFO = `MENTALIS/001|${PRINCIPLE}|${answers.join('|')}`;
console.log('HKDF info:', JSON.stringify(INFO), Buffer.byteLength(INFO), 'bytes');

// ---------------------------------------------------------------- seal
const field = name => SRC.match(new RegExp(`^${name}: (\\S+)`, 'm'))[1];
const b64u = s => Buffer.from(s, 'base64url');
const SALT = b64u(field('SALT'));
const NONCE = b64u(field('NONCE'));
const CT = b64u(field('CIPHERTEXT'));
const AAD = Buffer.from('MENTALIS/001', 'utf8');
for (const [k, v] of [['SALT', SALT], ['NONCE', NONCE], ['CIPHERTEXT', CT]])
  if (v.toString('base64url') !== field(k)) throw new Error(k + ' is not canonical base64url');
console.log(`salt ${SALT.length} B, nonce ${NONCE.length} B, ciphertext ${CT.length - 16} B + tag 16 B`);

function deriveKey(fragment, info, salt = SALT) {
  return Buffer.from(crypto.hkdfSync('sha256', fragment, salt, Buffer.from(info, 'utf8'), 32));
}
function open(fragment, info, { salt = SALT, nonce = NONCE, ct = CT } = {}) {
  const d = crypto.createDecipheriv('aes-256-gcm', deriveKey(fragment, info, salt), nonce);
  d.setAAD(AAD);
  d.setAuthTag(ct.subarray(ct.length - 16));
  try { return Buffer.concat([d.update(ct.subarray(0, ct.length - 16)), d.final()]); } catch { return null; }
}
function seal(fragment, info, salt, nonce, plaintext) {
  const c = crypto.createCipheriv('aes-256-gcm', deriveKey(fragment, info, salt), nonce);
  c.setAAD(AAD);
  const body = Buffer.concat([c.update(Buffer.from(plaintext, 'utf8')), c.final()]);
  return Buffer.concat([body, c.getAuthTag()]);
}

// 1. Self-test: seal and reopen a demo message with the exact protocol, so a
//    failure on the real seal can't be blamed on the implementation.
const sha = x => crypto.createHash('sha256').update(x).digest();
const demoFragment = sha('MENTALIS demo fragment - not the Keeper\'s');
const demoSalt = sha('demo salt');
const demoNonce = sha('demo nonce').subarray(0, 12);
const demoText = 'DEMO SEAL. This is not the Keeper\'s message. If you can read this, the decryptor works: the all is mind; the universe is mental.';
const demoCT = seal(demoFragment, INFO, demoSalt, demoNonce, demoText);
const demoBack = open(demoFragment, INFO, { salt: demoSalt, nonce: demoNonce, ct: demoCT });
if (!demoBack || demoBack.toString('utf8') !== demoText) throw new Error('self-test failed');
const tampered = Buffer.from(demoCT); tampered[0] ^= 1;
if (open(demoFragment, INFO, { salt: demoSalt, nonce: demoNonce, ct: tampered })) throw new Error('tag not checked');
console.log('self-test: demo seal opens, tampered copy is rejected');

// 2. Guess the withheld fragment.  The Keeper says it is 32 random bytes, so
//    this is a long shot: it only covers "lazy" choices such as a hash of a
//    phrase from the puzzle.
const phrases = [
  '', 'MENTALIS', 'mentalis', 'MENTALIS/001', 'MENTALIS 001', 'TRANSMISSION 001', 'THE AWAKENING',
  'VII.I.INFINITY', 'VII · I · ∞', 'VII I INFINITY', '71∞', 'THE KEEPER', 'the keeper', 'keeper',
  PRINCIPLE, 'The All is Mind; the Universe is Mental.', 'THE ALL IS MIND; The Universe is Mental.',
  'the all is mind', 'the universe is mental', 'The All', 'the all', 'all', 'one', 'one mind',
  answers.join('|'), answers.join(''), answers.join(' '), answers.join(','), INFO,
  ...answers, ...answers.map(a => a.toUpperCase()),
  'mentalism', 'correspondence', 'vibration', 'polarity', 'rhythm', 'cause and effect', 'gender',
  'kybalion', 'the kybalion', 'The Kybalion', 'hermes', 'hermes trismegistus', 'Hermes Trismegistus',
  'as above, so below', 'As above, so below', 'seven', '7', 'infinity', 'infinite', 'universe', 'key',
  'Seven gates. One mind. Infinite reality.',
  'The key is not hidden in the universe.', 'The universe is hidden in the key.',
  'The key is not hidden in the universe. The universe is hidden in the key.',
  'THE SEAL REMAINS CLOSED.', 'THE SEAL', 'seal', 'witness', 'memory', 'dreams', 'architecture',
  '05 DECEMBER 2026', '05.12.2026', '2026-12-05', '20261205',
  '76227dd1-fc20-4435-b7f7-c5a6e9bbe27c', 'user_3KkYI8IVicfi2LvJ88XqIs5QVC0',
];
const fragments = [
  ['zero bytes', Buffer.alloc(32)], ['0xff bytes', Buffer.alloc(32, 0xff)],
  ['salt', SALT], ['nonce', NONCE], ['sha256(salt)', sha(SALT)], ['sha256(ciphertext)', sha(CT)],
  ['sha256(transmission file)', sha(SRC)], ['sha256(transmission file, trimmed)', sha(SRC.trim())],
  ['file UUID bytes', Buffer.from('76227dd1fc204435b7f7c5a6e9bbe27c', 'hex')],
];
for (const p of phrases) {
  const u = Buffer.from(p, 'utf8');
  fragments.push([`sha256(${JSON.stringify(p)})`, sha(u)]);
  fragments.push([`raw ${JSON.stringify(p)}`, u]);
  const pad = Buffer.alloc(32); u.copy(pad, 0, 0, 32);
  fragments.push([`padded ${JSON.stringify(p)}`, pad]);
  fragments.push([`sha512/2(${JSON.stringify(p)})`, crypto.createHash('sha512').update(u).digest().subarray(0, 32)]);
}
// Readings of the info string, in case the answers or principle were meant
// differently (VII could be read as the principle's name, IV as "polarity", ...).
const principleVariants = [PRINCIPLE, 'the all is mind; the universe is mental.', 'the all is mind;the universe is mental'];
const answerVariants = [
  answers,
  [...answers.slice(0, 6), 'gender'],
  [...answers.slice(0, 6), 'one'],
  ['mentalism', 'correspondence', 'vibration', 'polarity', 'rhythm', 'cause and effect', 'gender'],
  ['mind', 'mirror', 'wave', 'polarity', 'cycle', 'cause', 'unity'],
];
const infos = [];
for (const p of principleVariants) for (const a of answerVariants) infos.push(`MENTALIS/001|${p}|${a.join('|')}`);
let tries = 0, opened = null;
for (const [name, frag] of fragments) for (const info of infos) {
  tries++;
  const pt = open(frag, info);
  if (pt) { opened = { name, info, plaintext: pt.toString('utf8') }; console.log('OPENED with', name); }
}
console.log(`guesses: ${fragments.length} fragments x ${infos.length} info strings = ${tries} tries, opened: ${opened ? 'YES' : 'none'}`);

// ---------------------------------------------------------------- output
const results = {
  source: 'https://d2ol7oe51mr4n9.cloudfront.net/user_3KkYI8IVicfi2LvJ88XqIs5QVC0/76227dd1-fc20-4435-b7f7-c5a6e9bbe27c.txt',
  reddit: [
    'https://www.reddit.com/r/ciphers/comments/1yd2hv4/seven_gates_seven_answers_one_sealed_message/',
    'https://www.reddit.com/r/Cipher/comments/1yd2ggx/i_created_a_sevenstage_cryptographic_puzzle/',
  ],
  author: 'u/XrbDan',
  gates: gates.map(({ n, title, principle, method, clue, answer }) => ({ n, title, principle, method, clue, answer })),
  principle: PRINCIPLE,
  hkdf_info: INFO,
  hkdf_info_bytes: Buffer.byteLength(INFO),
  seal: {
    salt_b64u: field('SALT'), nonce_b64u: field('NONCE'), ciphertext_b64u: field('CIPHERTEXT'),
    salt_hex: SALT.toString('hex'), nonce_hex: NONCE.toString('hex'), ciphertext_hex: CT.toString('hex'),
    plaintext_bytes: CT.length - 16, aad: 'MENTALIS/001', status: opened ? 'opened' : 'closed (fragment withheld)',
  },
  guesses: { fragments: fragments.length, info_strings: infos.length, tries, opened },
  demo: {
    note: 'Sealed by this script with a made-up fragment, to test the decryptor. Not the Keeper\'s message.',
    fragment_b64u: demoFragment.toString('base64url'), salt_b64u: demoSalt.toString('base64url'),
    nonce_b64u: demoNonce.toString('base64url'), ciphertext_b64u: demoCT.toString('base64url'),
    info: INFO, plaintext: demoText,
  },
};
fs.writeFileSync(path.join(HERE, 'results.json'), JSON.stringify(results, null, 1) + '\n');
console.log('wrote results.json');
