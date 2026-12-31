const bwipjs = require('bwip-js');
const txt = process.argv[2]; const opts = process.argv[3] || '';
const r = bwipjs.raw('dotcode', txt, opts);
for (const s of r) {
  console.log('pixx',s.pixx,'pixy',s.pixy, Object.keys(s));
  for (let y=0;y<s.pixy;y++){ let line=''; for(let x=0;x<s.pixx;x++) line+= s.pixs[y*s.pixx+x]?'1':'0'; console.log(line); }
}
