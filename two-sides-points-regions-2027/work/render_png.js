// node render_png.js N > ../results/figure_nN.json : face polygons (triangle frame, apex (500,40), corners (40,1110),(960,1110)), segments, multiple points
const path = require('path'); require(path.join(__dirname, 'arrangement.js'));
const n = +(process.argv[2] || 10), cfg = Arr.config(n, 'equal'), A = Arr.build(cfg.segs);
const W = (x, y) => [500 + (x / n) * (40 - 500) + (y / n) * (960 - 500), 40 + (x / n) * 1070 + (y / n) * 1070];
const faces = A.faces.map(f => ({ k: f.sides, p: f.v.map(v => W(A.vx[v], A.vy[v])) }));
const segs = cfg.segs.map(s => [...W(s.p[0], s.p[1]), ...W(s.q[0], s.q[1])]);
const multi = []; for (let i = 0; i < A.nv; i++) if (A.vChords[i] >= 3 && A.vX[i] > 0 && A.vY[i] > 0) multi.push([...W(A.vx[i], A.vy[i]), A.vChords[i]]);
console.log(JSON.stringify({ n, faces, segs, multi }));
