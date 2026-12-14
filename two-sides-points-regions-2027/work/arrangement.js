/*
 * arrangement.js -- exact planar arrangement of line segments with integer endpoints.
 * Used by the report's visualizer (inlined into index.html) and testable with node:
 *     node arrangement_test.js
 *
 * Exactness: every crossing point is stored as a reduced integer triple (X, Y, D) meaning
 * (X/D, Y/D); all intermediate products stay below 2^53 for the model sizes used here
 * (|coordinates| <= ~4.1e4), so points where several segments meet are merged exactly.
 * Orientation tests use integer direction vectors (exact); only drawing uses floats.
 */
(function (root) {
  'use strict';

  function gcd(a, b) {
    a = Math.abs(a); b = Math.abs(b);
    while (b) { const t = a % b; a = b; b = t; }
    return a;
  }

  /*
   * segs: array of {p:[x,y], q:[x,y], tag:any, chord:bool}
   * returns {nv, vX, vY, vD, vx, vy, vChords, vSegs, faces:[{v:[...], he:[segIndex...], sides}], nEdges}
   */
  function build(segs) {
    const S = segs.length;
    const keyOf = new Map();
    const vX = [], vY = [], vD = [], vx = [], vy = [];
    function addV(X, Y, D) {
      const g = gcd(gcd(X, Y), D);
      if (g > 1) { X /= g; Y /= g; D /= g; }
      const k = X + ',' + Y + ',' + D;
      let id = keyOf.get(k);
      if (id === undefined) {
        id = vX.length; keyOf.set(k, id);
        vX.push(X); vY.push(Y); vD.push(D); vx.push(X / D); vy.push(Y / D);
      }
      return id;
    }
    const px = new Float64Array(S), py = new Float64Array(S), dx = new Float64Array(S), dy = new Float64Array(S);
    const lists = new Array(S);
    for (let i = 0; i < S; i++) {
      const s = segs[i];
      px[i] = s.p[0]; py[i] = s.p[1]; dx[i] = s.q[0] - s.p[0]; dy[i] = s.q[1] - s.p[1];
      const a = addV(s.p[0], s.p[1], 1), b = addV(s.q[0], s.q[1], 1);
      lists[i] = [0, 1, a, 1, 1, b]; // flat triples (tnum, tden, vid)
    }
    // bounding boxes for a cheap reject
    const x0 = new Float64Array(S), x1 = new Float64Array(S), y0 = new Float64Array(S), y1 = new Float64Array(S);
    for (let i = 0; i < S; i++) {
      x0[i] = Math.min(px[i], px[i] + dx[i]); x1[i] = Math.max(px[i], px[i] + dx[i]);
      y0[i] = Math.min(py[i], py[i] + dy[i]); y1[i] = Math.max(py[i], py[i] + dy[i]);
    }
    for (let i = 0; i < S; i++) {
      const pix = px[i], piy = py[i], dxi = dx[i], dyi = dy[i], Li = lists[i];
      for (let j = i + 1; j < S; j++) {
        if (x1[j] < x0[i] || x0[j] > x1[i] || y1[j] < y0[i] || y0[j] > y1[i]) continue;
        const dxj = dx[j], dyj = dy[j];
        let den = dxi * dyj - dyi * dxj;
        if (den === 0) continue; // parallel (no collinear overlaps in our inputs)
        const wx = px[j] - pix, wy = py[j] - piy;
        let tn = wx * dyj - wy * dxj, un = wx * dyi - wy * dxi;
        if (den < 0) { den = -den; tn = -tn; un = -un; }
        if (tn < 0 || tn > den || un < 0 || un > den) continue;
        const vid = addV(pix * den + tn * dxi, piy * den + tn * dyi, den);
        Li.push(tn, den, vid);
        lists[j].push(un, den, vid);
      }
    }
    const nv = vX.length;
    // per segment: sort points along it, dedupe, emit edges
    const eU = [], eV = [], eS = [];
    const vChords = new Int32Array(nv), vSegsCount = new Int32Array(nv);
    const vSegs = new Array(nv);
    for (let i = 0; i < S; i++) {
      const L = lists[i], m = L.length / 3;
      const idx = new Array(m);
      for (let k = 0; k < m; k++) idx[k] = k;
      idx.sort((a, b) => {
        const ta = L[3 * a] / L[3 * a + 1], tb = L[3 * b] / L[3 * b + 1];
        if (L[3 * a + 2] === L[3 * b + 2]) return 0;
        if (Math.abs(ta - tb) > 1e-12) return ta - tb;
        const l = BigInt(L[3 * a]) * BigInt(L[3 * b + 1]), r = BigInt(L[3 * b]) * BigInt(L[3 * a + 1]);
        return l < r ? -1 : l > r ? 1 : 0;
      });
      let prev = -1;
      for (let k = 0; k < m; k++) {
        const v = L[3 * idx[k] + 2];
        if (v === prev) continue;
        if (prev >= 0) { eU.push(prev); eV.push(v); eS.push(i); }
        prev = v;
        vSegsCount[v]++;
        if (segs[i].chord) vChords[v]++;
        (vSegs[v] || (vSegs[v] = [])).push(i);
      }
      lists[i] = null;
    }
    const E = eU.length;
    // half-edges: 2e = u->v (dir +d), 2e+1 = v->u (dir -d)
    const heTo = new Int32Array(2 * E), heFrom = new Int32Array(2 * E);
    const heDx = new Float64Array(2 * E), heDy = new Float64Array(2 * E);
    const deg = new Int32Array(nv);
    for (let e = 0; e < E; e++) {
      const s = eS[e];
      heFrom[2 * e] = eU[e]; heTo[2 * e] = eV[e]; heDx[2 * e] = dx[s]; heDy[2 * e] = dy[s];
      heFrom[2 * e + 1] = eV[e]; heTo[2 * e + 1] = eU[e]; heDx[2 * e + 1] = -dx[s]; heDy[2 * e + 1] = -dy[s];
      deg[eU[e]]++; deg[eV[e]]++;
    }
    const start = new Int32Array(nv + 1);
    for (let v = 0; v < nv; v++) start[v + 1] = start[v] + deg[v];
    const fill = start.slice(0, nv);
    const out = new Int32Array(2 * E);
    for (let h = 0; h < 2 * E; h++) out[fill[heFrom[h]]++] = h;
    const half = (h) => (heDy[h] < 0 || (heDy[h] === 0 && heDx[h] < 0)) ? 1 : 0;
    const posInV = new Int32Array(2 * E);
    for (let v = 0; v < nv; v++) {
      const a = start[v], b = start[v + 1];
      const arr = Array.prototype.slice.call(out, a, b);
      arr.sort((h1, h2) => {
        const d = half(h1) - half(h2);
        if (d) return d;
        const c = heDx[h1] * heDy[h2] - heDy[h1] * heDx[h2];
        return c > 0 ? -1 : c < 0 ? 1 : 0;
      });
      for (let k = 0; k < arr.length; k++) { out[a + k] = arr[k]; posInV[arr[k]] = k; }
    }
    // next(h): at v = to(h), twin = h^1; take the outgoing edge just before twin in CCW order
    const visited = new Uint8Array(2 * E);
    const faces = [];
    let outer = -1, minArea = Infinity;
    for (let h0 = 0; h0 < 2 * E; h0++) {
      if (visited[h0]) continue;
      const vs = [], hs = [];
      let h = h0, area = 0, guard = 0;
      do {
        visited[h] = 1;
        vs.push(heFrom[h]); hs.push(h);
        const v = heTo[h], t = h ^ 1, a = start[v], d = start[v + 1] - a;
        const k = posInV[t];
        h = out[a + ((k - 1 + d) % d)];
        if (++guard > 1e7) throw new Error('face walk runaway');
      } while (h !== h0);
      for (let k = 0; k < vs.length; k++) {
        const a = vs[k], b = vs[(k + 1) % vs.length];
        area += vx[a] * vy[b] - vx[b] * vy[a];
      }
      area /= 2;
      // corners = vertices where the boundary actually turns (exact integer test)
      let sides = 0;
      for (let k = 0; k < hs.length; k++) {
        const hin = hs[(k - 1 + hs.length) % hs.length], hout = hs[k];
        if (heDx[hin] * heDy[hout] - heDy[hin] * heDx[hout] !== 0) sides++;
      }
      faces.push({ v: vs, s: hs.map((x) => eS[x >> 1]), sides: sides, area: area });
      if (area < minArea) { minArea = area; outer = faces.length - 1; }
    }
    faces.splice(outer, 1);
    return { nv, vX, vY, vD, vx, vy, vChords, vSegsCount, vSegs, faces, nEdges: E };
  }

  /* ---------- the configurations ---------- */
  // simple deterministic PRNG for the "generic" placement
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  /*
   * model 'axes': apex (0,0), side points (A[a],0) and (0,B[b]); chords (A[a],0)-(0,B[b]); sides cut into pieces.
   *   spacing 'equal' -> A[a]=B[b]=a (Ayliean / A332953); 'generic' -> a*K + jitter.
   * model 'parallel': points (i,0) and (j,1), i,j = 1..n, chords between them; the two lines cut into pieces
   *   between consecutive points.  This is the regular drawing of K(n,n) (BC(1,n-1)), and, after the
   *   projective map (X,Y) -> ((1-Y)/X, Y/X), the triangle with points at 1, 1/2, ..., 1/n (A332358).
   */
  function config(n, spacing, seed) {
    const segs = [];
    if (spacing === 'harmonic') {
      for (let i = 1; i <= n; i++) for (let j = 1; j <= n; j++) segs.push({ p: [i, 0], q: [j, 1], tag: [i, j], chord: true });
      for (let i = 1; i < n; i++) {
        segs.push({ p: [i, 0], q: [i + 1, 0], tag: null, chord: false });
        segs.push({ p: [i, 1], q: [i + 1, 1], tag: null, chord: false });
      }
      return { model: 'parallel', segs, sx: 1, sy: 1, A: null, B: null };
    }
    const A = [0], B = [0];
    let K = 1;
    if (spacing === 'generic') {
      K = 1000;
      const rnd = mulberry32(seed || 12345);
      for (let i = 1; i <= n; i++) { A.push(i * K + Math.round((rnd() - 0.5) * 600)); B.push(i * K + Math.round((rnd() - 0.5) * 600)); }
    } else {
      for (let i = 1; i <= n; i++) { A.push(i); B.push(i); }
    }
    for (let a = 1; a <= n; a++) for (let b = 1; b <= n; b++) segs.push({ p: [A[a], 0], q: [0, B[b]], tag: [a, b], chord: true });
    for (let i = 0; i < n; i++) {
      segs.push({ p: [A[i], 0], q: [A[i + 1], 0], tag: null, chord: false });
      segs.push({ p: [0, B[i]], q: [0, B[i + 1]], tag: null, chord: false });
    }
    return { model: 'axes', segs, sx: A[n], sy: B[n], A, B };
  }

  root.Arr = { build, config, gcd };
})(typeof window !== 'undefined' ? window : globalThis);
