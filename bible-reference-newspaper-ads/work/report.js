/* Decoder / encoder for Victorian Bible-reference ads.  Inlined into index.html by build_report.py.
   Needs data/bible_kjv.js (and optionally data/bible_asv.js): BIBLES[id] = {label, b:[book][chapter][verse]}. */
"use strict";
const NAMES = ["Genesis","Exodus","Leviticus","Numbers","Deuteronomy","Joshua","Judges","Ruth","1 Samuel","2 Samuel","1 Kings","2 Kings","1 Chronicles","2 Chronicles","Ezra","Nehemiah","Esther","Job","Psalms","Proverbs","Ecclesiastes","Song of Solomon","Isaiah","Jeremiah","Lamentations","Ezekiel","Daniel","Hosea","Joel","Amos","Obadiah","Jonah","Micah","Nahum","Habakkuk","Zephaniah","Haggai","Zechariah","Malachi","Matthew","Mark","Luke","John","Acts","Romans","1 Corinthians","2 Corinthians","Galatians","Ephesians","Philippians","Colossians","1 Thessalonians","2 Thessalonians","1 Timothy","2 Timothy","Titus","Philemon","Hebrews","James","1 Peter","2 Peter","1 John","2 John","3 John","Jude","Revelation"];
const VICT = ["Gen.","Exod.","Lev.","Num.","Deut.","Josh.","Judg.","Ruth","1 Sam.","2 Sam.","1 Kings","2 Kings","1 Chron.","2 Chron.","Ezra","Neh.","Esth.","Job","Psa.","Prov.","Eccles.","Cant.","Isa.","Jer.","Lam.","Ezek.","Dan.","Hos.","Joel","Amos","Obad.","Jonah","Micah","Nahum","Hab.","Zeph.","Hag.","Zech.","Mal.","Matt.","Mark","Luke","John","Acts","Rom.","1 Cor.","2 Cor.","Gal.","Eph.","Phil.","Col.","1 Thess.","2 Thess.","1 Tim.","2 Tim.","Titus","Philem.","Heb.","James","1 Pet.","2 Pet.","1 John","2 John","3 John","Jude","Rev."];
// unnumbered book names -> index; numbered families -> index of the "1" book
const BK = {}; const NUMBERED = {};
[["gen genesis",0],["exo exod exodus ex",1],["lev leviticus",2],["num numb numbers",3],["deut deu deuteronomy",4],["josh joshua",5],["judg judges",6],["ruth",7],
 ["ezra",14],["neh nehemiah",15],["esth est esther",16],["job",17],["ps psa psal psalm psalms",18],["prov pro proverbs",19],["eccl eccles ecc ecclesiastes",20],
 ["cant cantt canticles song",21],["isa isaiah",22],["jer jeremiah",23],["lam lamentations",24],["ezek eze ezekiel",25],["dan daniel",26],["hos hosea",27],["joel",28],
 ["amos",29],["obad obadiah",30],["jonah",31],["mic micah",32],["nah nahum",33],["hab habakkuk",34],["zeph zephaniah",35],["hag haggai",36],["zech zechariah",37],
 ["mal malachi",38],["matt mat matthew",39],["mark mar",40],["luke luk",41],["acts act",43],["rom romans",44],["gal gsl galatians",47],["eph ephesians",48],
 ["phil philippians",49],["col colossians",50],["tit titus",55],["philem philemon",56],["heb hebrews",57],["jas james",58],["jude",64],["rev revelation",65]
].forEach(([ks, i]) => ks.split(" ").forEach(k => BK[k] = i));
[["sam samuel",8],["kings kgs",10],["chron chr chronicles",12],["cor corinthians",45],["thess thes thessalonians",51],["tim timothy",53],["pet peter",59]]
  .forEach(([ks, i]) => ks.split(" ").forEach(k => NUMBERED[k] = [i, 2]));
NUMBERED["john"] = [61, 3];          // 1-3 John only with a number in front; bare "John" = the Gospel
BK["john"] = 42;
const ROMV = {i:1, v:5, x:10, l:50, c:100};
function rom(s) { s = s.toLowerCase(); let t = 0; for (let i = 0; i < s.length; i++) { const v = ROMV[s[i]], n = ROMV[s[i+1]] || 0; t += n > v ? -v : v; } return t; }
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const toRoman = n => { const T=[[100,"c"],[90,"xc"],[50,"l"],[40,"xl"],[10,"x"],[9,"ix"],[5,"v"],[4,"iv"],[1,"i"]]; let s=""; for (const [v,r] of T) while (n>=v) {s+=r;n-=v;} return s; };

function tokenize(src) {
  let s = " " + src + " ";
  s = s.replace(/’/g, "'").replace(/\blI\./g, "II.").replace(/\b1x([ivxl]*)\b/gi, (m, a) => "lx" + a)
       .replace(/\b([123])(st|nd|rd)\b/g, "$1")
       .replace(/\bv\.\s+(?=\d)/g, "verse ")
       .replace(/(\d)\s*[-–]\s*(\d)/g, "$1-$2")
       .replace(/\b([ivxlc]+)(\.?)\s*-\s*([ivxlc]+)\b/gi, "$1$2-$3")
       .replace(/\s[–—]\s?|\s?—\s?/g, " | ");
  const re = /(\|)|(\d+)|([A-Za-zÆæ']+)|([-;,.:])/g; const toks = []; let m;
  while ((m = re.exec(s))) {
    const st = m.index, en = re.lastIndex;
    if (m[1]) toks.push({t:"brk", st, en});
    else if (m[2]) toks.push({t:"num", v:+m[2], st, en});
    else if (m[3]) {
      const w = m[3], lw = w.toLowerCase();
      if (lw in BK || lw in NUMBERED) toks.push({t:"book", v:lw, st, en});
      else if (/^[ivxlc]+$/i.test(w)) toks.push({t:"rom", v:rom(w), w, st, en});
      else if (["to","chap","v","ver","verse","verses","and","ch","vv"].includes(lw)) toks.push({t:lw === "to" ? "to" : "skip", st, en});
      else toks.push({t:"word", v:w, st, en});
    } else toks.push({t:"p", v:m[4], st, en});
  }
  return {s, toks};
}

function parseRefs(src) {
  const {s, toks} = tokenize(src);
  const refs = [], unparsed = [], pending = []; let book = null, bookFlags = [], chap = null, cur = null, bookUsed = false, bookTok = null;
  const nextSig = (i) => { let j = i + 1; while (j < toks.length && toks[j].t === "p" && (toks[j].v === "." || toks[j].v === ",")) j++; return j; };
  const mk = (o) => { if (bookTok && !bookTok.rawUsed) { o.st = bookTok.st; bookTok.rawUsed = true; } return o; };
  const flushBook = () => { if (book !== null && !bookUsed) refs.push({book, ch:null, ch2:null, vs:null, flags:bookFlags.concat(["no chapter printed: whole book"]), st:bookTok.st, en:bookTok.en}); };
  for (let i = 0; i < toks.length; i++) {
    const k = toks[i];
    if (k.t === "brk" || (k.t !== "word" && k.t !== "p" && k.t !== "book" && book === null)) { if (k.t === "brk") { flushBook(); book = null; chap = null; cur = null; } pending.length = 0; if (k.t === "brk") continue; }
    if (k.t !== "word" && k.t !== "p" && pending.length && k.t === "book") { if (pending.length <= 3) unparsed.push(s.slice(pending[0].st, pending[pending.length - 1].en)); pending.length = 0; }
    // numbered-book prefix: 1 / I / II / 1. followed by a book name
    if ((k.t === "num" || k.t === "rom") && k.v >= 1 && k.v <= 3) {
      let j = i + 1; if (toks[j] && toks[j].t === "p" && toks[j].v === ".") j++;
      if (toks[j] && toks[j].t === "book" && (toks[j].v in NUMBERED)) { toks[j].prefix = k.v; toks[j].st = k.st; continue; }
    }
    if (k.t === "book") {
      flushBook();
      const nb = NUMBERED[k.v]; bookFlags = [];
      if (nb && k.prefix) { book = nb[0] + Math.min(k.prefix, nb[1] + 1) - 1; }
      else if (nb && !(k.v in BK)) { book = nb[0]; bookFlags = ["book number not printed: 1 assumed"]; }
      else book = BK[k.v];
      chap = null; cur = null; bookUsed = false; bookTok = k; continue;
    }
    if (k.t === "word") { pending.push(k); flushBook(); book = null; chap = null; cur = null; continue; }
    if (book === null) continue;
    if (k.t === "rom") {
      let j = i + 1; if (toks[j] && toks[j].t === "p" && toks[j].v === ".") j++;
      let r2 = null, jj = j; if (toks[jj] && toks[jj].t === "p" && toks[jj].v === ",") jj++;
      if (toks[jj] && (toks[jj].t === "to" || (toks[jj].t === "p" && toks[jj].v === "-")) && toks[jj + 1] && (toks[jj + 1].t === "rom" || (toks[jj].t === "to" && toks[jj+1].t === "num"))) { r2 = toks[jj + 1]; }
      bookUsed = true;
      if (r2) {
        const after = nextSig(toks.indexOf(r2));
        const isPrefix = (q) => { let z = q + 1; if (toks[z] && toks[z].t === "p" && toks[z].v === ".") z++; return toks[z] && toks[z].t === "book"; };
        if (toks[after] && toks[after].t === "num" && !isPrefix(after) && toks[jj].t === "p") {   // iv.-vii., 14-16  ->  ch. 4 whole, ch. 7 verses
          refs.push(mk({book, ch:k.v, ch2:null, vs:null, flags:bookFlags.slice(), st:k.st, en:k.en}));
          chap = r2.v; cur = {book, ch:chap, ch2:null, vs:[], flags:bookFlags.slice(), st:r2.st, en:r2.en}; refs.push(cur);
        } else {
          cur = mk({book, ch:k.v, ch2:r2.v, vs:null, flags:bookFlags.slice(), st:k.st, en:r2.en}); refs.push(cur); chap = null; cur = null;
        }
        i = toks.indexOf(r2); continue;
      }
      chap = k.v; cur = mk({book, ch:chap, ch2:null, vs:null, flags:bookFlags.slice(), st:k.st, en:k.en}); refs.push(cur); continue;
    }
    if (k.t === "num") {
      bookUsed = true;
      if (toks[i + 1] && toks[i + 1].t === "p" && toks[i + 1].v === ":" && toks[i + 2] && toks[i + 2].t === "num" && toks[i + 2].st === toks[i + 1].en) {
        chap = k.v; cur = mk({book, ch:chap, ch2:null, vs:null, flags:bookFlags.slice(), st:k.st, en:toks[i+1].en}); refs.push(cur); i++; continue;
      }
      if (!cur || cur.ch2) { cur = mk({book, ch:chap, ch2:null, vs:null, flags:bookFlags.slice(), st:k.st, en:k.en}); refs.push(cur); }
      if (cur.ch === null && !cur.flags.includes("no chapter printed")) cur.flags.push("no chapter printed");
      if (!cur.vs) cur.vs = [];
      let a = k.v, b = a, end = k.en;
      if (toks[i + 1] && toks[i + 1].t === "p" && toks[i + 1].v === "-" && toks[i + 2] && toks[i + 2].t === "num") { b = toks[i + 2].v; end = toks[i + 2].en; i += 2; }
      if (toks[i + 1] && toks[i + 1].t === "to" && toks[i + 2] && toks[i + 2].t === "num") { b = toks[i + 2].v; end = toks[i + 2].en; i += 2; }
      cur.vs.push([a, b]); cur.en = end; continue;
    }
  }
  flushBook();
  refs.forEach(r => r.raw = s.slice(r.st, r.en).trim());
  return {refs, unparsed};
}

function bible(id) { return (window.BIBLES || {})[id]; }
function chapterVerses(B, r, c) { const bk = B.b[r.book]; return bk && bk[c - 1] ? bk[c - 1] : null; }
function refLabel(r) {
  let s = NAMES[r.book];
  if (r.ch === null) return s + (r.vs ? " ?:" + r.vs.map(v => v[0] === v[1] ? v[0] : v[0] + "–" + v[1]).join(", ") : " (whole book)");
  s += " " + r.ch + (r.ch2 ? "–" + r.ch2 : "");
  if (r.vs) s += ":" + r.vs.map(v => v[0] === v[1] ? v[0] : v[0] + "–" + v[1]).join(", ");
  return s;
}
// list of cited verses [{c, v, text}] plus validation flags
function resolve(B, r, wholeMode) {
  const out = [], flags = r.flags.slice(); const bk = B.b[r.book];
  if (r.ch === null && !r.vs) {   // whole book
    for (let c = 1; c <= bk.length; c++) { if (wholeMode === "first" && c > 1) break; addCh(c); }
    return {out, flags};
  }
  if (r.ch === null) { flags.push("cannot resolve without a chapter"); return {out, flags}; }
  const last = r.ch2 || r.ch;
  if (r.ch > bk.length || last > bk.length) flags.push(`${NAMES[r.book]} has only ${bk.length} chapters`);
  for (let c = r.ch; c <= Math.min(last, bk.length); c++) {
    if (!r.vs) { addCh(c); if (wholeMode === "first" && r.ch2) break; continue; }
    const cv = bk[c - 1];
    for (const [a, b] of r.vs) {
      if (b > cv.length) flags.push(`${NAMES[r.book]} ${c} has only ${cv.length} verses`);
      for (let v = a; v <= Math.min(b, cv.length); v++) out.push({c, v, text: cv[v - 1], cv});
    }
  }
  return {out, flags};
  function addCh(c) { const cv = bk[c - 1]; const n = wholeMode === "first" ? 1 : cv.length; for (let v = 1; v <= n; v++) out.push({c, v, text: cv[v - 1], cv, whole: cv.length}); }
}
const words = t => (t.replace(/¶/g, "").match(/[A-Za-zÆæ’']+/g) || []).map(w => w.replace(/[’']/g, ""));
const RULES = {
  text: ["Whole verse text (how the ads were meant to be read)", null],
  first: ["First letter of each verse", (vs) => vs.map(x => (words(x.text)[0] || "?")[0]).join("")],
  last: ["Last letter of each verse", (vs) => vs.map(x => { const w = words(x.text); return w.length ? w[w.length - 1].slice(-1) : "?"; }).join("")],
  fword: ["First word of each verse", (vs) => vs.map(x => words(x.text)[0] || "?").join(" ")],
  lword: ["Last word of each verse", (vs) => vs.map(x => { const w = words(x.text); return w[w.length - 1] || "?"; }).join(" ")],
  nth: ["n-th word of the n-th verse (Piper's idea)", (vs) => vs.map((x, i) => { const w = words(x.text); return w.length ? w[i % w.length] : "?"; }).join(" ")],
  vletter: ["Verse number = letter index in its chapter", (vs) => vs.map(x => { const L = x.cv.join(" ").replace(/[^A-Za-z]/g, ""); return L[x.v - 1] || "?"; }).join("")],
  vword: ["Verse number = word index in its chapter (initial)", (vs) => vs.map(x => { const W = words(x.cv.join(" ")); return (W[x.v - 1] || "?")[0]; }).join("")],
};
function numbersOf(refs) { const n = []; refs.forEach(r => { if (r.ch) n.push(r.ch); if (r.ch2) n.push(r.ch2); (r.vs || []).forEach(([a, b]) => { n.push(a); if (b !== a) n.push(b); }); }); return n; }

function runDecoder() {
  const id = document.getElementById("dTr").value, B = bible(id);
  const out = document.getElementById("dOut"), msg = document.getElementById("dMsg");
  if (!B) { out.innerHTML = '<p class="muted">Loading the Bible text…</p>'; loadBible(id, runDecoder); return; }
  const {refs, unparsed} = parseRefs(document.getElementById("dIn").value);
  const rule = document.getElementById("dRule").value, whole = document.getElementById("dWhole").value;
  let html = "", all = [], bad = 0;
  refs.forEach((r, k) => {
    const {out: vs, flags} = resolve(B, r, whole);
    if (flags.some(f => /only|cannot/.test(f))) bad++;
    all = all.concat(vs);
    html += `<div class="ref${flags.some(f => /only|cannot/.test(f)) ? " badref" : ""}"><div class="rh"><span class="mono">${esc(r.raw)}</span> → <b>${esc(refLabel(r))}</b>` +
      flags.map(f => `<span class="flag">${esc(f)}</span>`).join("") + `</div>`;
    let shown = 0;
    for (const x of vs) {
      if (x.whole && shown >= 2) { html += `<div class="vv muted">… (${x.whole} verses in chapter ${x.c})</div>`; while (vs[shown] && vs[shown].c === x.c) shown++; break; }
      const pil = /¶/.test(x.text);
      html += `<div class="vv"><span class="vn">${x.c}:${x.v}</span>${pil ? '<span class="pil" title="paragraph mark in the KJV">¶</span>' : ""} ${esc(x.text.replace(/¶\s*/g, ""))}</div>`;
      shown++;
    }
    if (vs.length && vs[0].whole && whole === "all" && vs.length > 2) html += "";
    html += "</div>";
  });
  if (unparsed.length) html = `<p class="note">Not a Bible reference: ${unparsed.map(u => "<b>" + esc(u) + "</b>").join(", ")}</p>` + html;
  out.innerHTML = `<p class="small muted">${refs.length} references, ${all.length} verses, ${bad} impossible (${esc(B.label)}).</p>` + html;
  if (rule === "text") msg.textContent = all.map(x => x.text.replace(/¶\s*/g, "")).join(" ");
  else if (rule === "books") msg.textContent = refs.map(r => NAMES[r.book].replace(/^\d /, "")[0]).join("");
  else if (rule === "a1z26") msg.textContent = numbersOf(refs).map(n => String.fromCharCode(65 + (n - 1) % 26)).join("");
  else msg.textContent = RULES[rule][1](all);
}
const loading = {};
function loadBible(id, cb) {
  if (bible(id)) { cb(); return; }
  if (loading[id]) { loading[id].push(cb); return; }
  loading[id] = [cb];
  const sc = document.createElement("script"); sc.src = "data/bible_" + id.toLowerCase() + ".js";
  sc.onload = () => { loading[id].forEach(f => f()); delete loading[id]; };
  sc.onerror = () => { document.getElementById("dOut").innerHTML = '<p class="bad">Could not load data/bible_' + id.toLowerCase() + '.js</p>'; };
  document.head.appendChild(sc);
}
function fmtVict(list) {   // list of {book, c, v}, in order -> "Psa. xxxii., 7, 8; Mal. iii., 6."
  const groups = [];
  for (const x of list) {
    const g = groups[groups.length - 1];
    if (g && g.book === x.book && g.c === x.c) g.vs.push(x.v); else groups.push({book:x.book, c:x.c, vs:[x.v]});
  }
  let s = "", prevBook = -1;
  groups.forEach((g, i) => {
    const vs = []; let a = g.vs[0], b = a;
    for (let k = 1; k <= g.vs.length; k++) { const v = g.vs[k]; if (v === b + 1) b = v; else { vs.push(a === b ? "" + a : (b === a + 1 ? a + ", " + b : a + "-" + b)); a = b = v; } }
    const part = toRoman(g.c) + "., " + vs.join(", ");
    if (g.book === prevBook) s += "; " + part; else s += (s ? ". " : "") + VICT[g.book] + " " + part;
    prevBook = g.book;
  });
  return s ? s + "." : "";
}
// ---------- encoder A: verse-text message (concordance) ----------
let picked = [];
function encSearch() {
  const B = bible("KJV"); const box = document.getElementById("eCand");
  if (!B) { box.innerHTML = '<p class="muted">Loading the KJV…</p>'; loadBible("KJV", encSearch); return; }
  const lines = document.getElementById("eIn").value.split("\n").map(l => l.trim()).filter(Boolean);
  let html = "";
  lines.forEach((line, li) => {
    const ws = (line.toLowerCase().match(/[a-z']+/g) || []).filter(w => w.length > 2 || /^(i|o|me|my|we|us|he|no|go|be)$/.test(w));
    const res = [];
    const phrase = line.toLowerCase().replace(/[^a-z' ]/g, "").trim();
    B.b.forEach((bk, bi) => bk.forEach((ch, ci) => ch.forEach((t, vi) => {
      const lt = t.toLowerCase();
      if (ws.every(w => new RegExp("\\b" + w + "\\b").test(lt))) res.push({book:bi, c:ci + 1, v:vi + 1, t, sc:(lt.includes(phrase) ? 0 : 1000) + t.length});
    })));
    res.sort((a, b) => a.sc - b.sc);
    html += `<div class="cand"><div class="small"><b>${esc(line)}</b> — ${res.length} verse${res.length === 1 ? " contains" : "s contain"} ${ws.map(esc).join(" + ")}</div>` +
      res.slice(0, 6).map(x => `<button class="chip" data-b="${x.book}" data-c="${x.c}" data-v="${x.v}" title="${esc(x.t.replace(/¶\s*/g, ""))}">${esc(NAMES[x.book] + " " + x.c + ":" + x.v)}: ${esc(x.t.replace(/¶\s*/g, "").slice(0, 70))}…</button>`).join("") + "</div>";
  });
  box.innerHTML = html || '<p class="muted">Type one idea per line.</p>';
  box.querySelectorAll("button.chip").forEach(b => b.onclick = () => { picked.push({book:+b.dataset.b, c:+b.dataset.c, v:+b.dataset.v}); encShow(); });
}
function encShow() {
  document.getElementById("eOut").textContent = fmtVict(picked);
  const B = bible("KJV");
  document.getElementById("ePicked").innerHTML = picked.map((x, i) => `<div class="vv"><span class="vn">${esc(NAMES[x.book] + " " + x.c + ":" + x.v)}</span> ${esc(B.b[x.book][x.c - 1][x.v - 1].replace(/¶\s*/g, ""))} <button class="x" data-i="${i}">×</button></div>`).join("");
  document.querySelectorAll("#ePicked button.x").forEach(b => b.onclick = () => { picked.splice(+b.dataset.i, 1); encShow(); });
}
// ---------- encoder B: hidden-letter book cipher (for comparison) ----------
function encAcrostic() {
  const B = bible("KJV"); const out = document.getElementById("aOut");
  if (!B) { out.textContent = "Loading the KJV…"; loadBible("KJV", encAcrostic); return; }
  const msg = document.getElementById("aIn").value.toUpperCase().replace(/[^A-Z]/g, "");
  if (!encAcrostic.idx) {   // first letter -> list of verses
    encAcrostic.idx = {};
    B.b.forEach((bk, bi) => bk.forEach((ch, ci) => ch.forEach((t, vi) => { const w = words(t)[0]; if (!w) return; const L = w[0].toUpperCase(); (encAcrostic.idx[L] = encAcrostic.idx[L] || []).push({book:bi, c:ci + 1, v:vi + 1}); })));
  }
  const list = [];
  for (const L of msg) { const pool = encAcrostic.idx[L]; if (!pool) { out.textContent = "No KJV verse starts with " + L + "."; return; } list.push(pool[Math.floor(Math.random() * pool.length)]); }
  out.textContent = list.map(x => VICT[x.book] + " " + toRoman(x.c) + "., " + x.v).join("; ") + (list.length ? "." : "");
}
function useInDecoder(text, rule) { document.getElementById("dIn").value = text; if (rule) document.getElementById("dRule").value = rule; runDecoder(); document.getElementById("decoder").scrollIntoView(); }
document.addEventListener("DOMContentLoaded", () => {
  const sel = document.getElementById("dRule");
  Object.entries(RULES).forEach(([k, [lab]]) => { const o = document.createElement("option"); o.value = k; o.textContent = lab; sel.appendChild(o); });
  [["books", "Initial letters of the book names"], ["a1z26", "All numbers as A1Z26 (mod 26, Ernst-style)"]].forEach(([k, lab]) => { const o = document.createElement("option"); o.value = k; o.textContent = lab; sel.appendChild(o); });
  document.querySelectorAll("button[data-ad]").forEach(b => b.onclick = () => { document.getElementById("dIn").value = AD_TEXT[b.dataset.ad][b.dataset.v]; runDecoder(); if (!b.closest("#decoder")) document.getElementById("decoder").scrollIntoView(); });
  ["dTr", "dRule", "dWhole"].forEach(id => document.getElementById(id).onchange = runDecoder);
  document.getElementById("dGo").onclick = runDecoder;
  document.getElementById("eGo").onclick = encSearch;
  document.getElementById("eClear").onclick = () => { picked = []; encShow(); };
  document.getElementById("eTry").onclick = () => useInDecoder(document.getElementById("eOut").textContent, "text");
  document.getElementById("aGo").onclick = encAcrostic;
  document.getElementById("aTry").onclick = () => useInDecoder(document.getElementById("aOut").textContent, "first");
  document.getElementById("dIn").value = AD_TEXT["2"].printed;
  runDecoder();
});
