// Run the real cryptii Enigma encoder (from a clone of github.com/cryptii/cryptii) on given settings.
// usage: node cryptii_ref.mjs CRYPTII_REPO '{"model":"M3",...}' "text"     (prints the cryptii output)
//        node cryptii_ref.mjs CRYPTII_REPO --batch FILE.jsonl   (each line {"settings":{...},"text":"..."})
import path from 'path'
import fs from 'fs'
const repo = path.resolve(process.argv[2])
const { default: EnigmaEncoder } = await import(path.join(repo, 'src/Encoder/Enigma.js'))
const { default: Chain } = await import(path.join(repo, 'src/Chain.js'))
async function run (settings, text) {
  const e = new EnigmaEncoder()
  e.setSettingValues(settings)
  const r = await Promise.resolve(e.encode(Chain.wrap(text)))
  return r.getString()
}
if (process.argv[3] === '--batch') {
  for (const line of fs.readFileSync(process.argv[4], 'utf8').split('\n')) {
    if (!line.trim()) continue
    const j = JSON.parse(line)
    console.log(await run(j.settings, j.text))
  }
} else {
  console.log(await run(JSON.parse(process.argv[3]), process.argv[4]))
}
