(function(){
  // overlay modes
  document.querySelectorAll('input[name=ovm]').forEach(function(r){
    r.addEventListener('change', function(){
      document.querySelectorAll('svg.ov').forEach(function(s){
        s.classList.remove('m-letters','m-photo'); s.classList.add('m-' + r.value);
      });
    });
  });

  var SINGLE = 'abcdefghilmnoprstuv';
  var TILE = {'*':'star','~':'lig','U':'box-u','E':'box-e','I':'box-i','Q':'box-q','R':'box-r','A':'box-a'};
  function src(t){ return 'img/glyphs/' + (TILE[t] || t) + '.png'; }
  var LIGBOX = {um:'U', un:'I', 'in':'I', em:'E', en:'E', an:'A', qu:'Q', rr:'R'};

  function isLig(w, i){
    var p = w.substr(i, 2);
    if (p === 'qu' || p === 'rr') return true;
    if (['um','un','in','em','en','an'].indexOf(p) < 0) return false;
    if (w === 'in') return false;                       // the short word "in" is never joined
    var nx = w.charAt(i + 2);
    return nx === '' || 'aeiou'.indexOf(nx) < 0;        // only at word end or before a consonant
  }

  // Latin -> list of written words, each a list of sign codes
  function encode(text, useLig){
    var words = text.toLowerCase().replace(/j/g,'i').replace(/[^a-z]+/g,' ').trim().split(/\s+/).filter(Boolean);
    return words.map(function(w){
      var units = [], i = 0;
      while (i < w.length){
        if (useLig && isLig(w, i)){ units.push({lig: w.substr(i, 2)}); i += 2; }
        else { units.push({ch: w.charAt(i)}); i += 1; }
      }
      units.reverse();
      var codes = [];
      units.forEach(function(u){
        if (u.lig){ codes.push({c:'~', grp:1}); codes.push({c:LIGBOX[u.lig], grp:2}); }
        else codes.push({c: SINGLE.indexOf(u.ch) >= 0 ? u.ch : '?'});
      });
      return codes;
    });
  }

  function renderEnc(){
    var txt = document.getElementById('encIn').value;
    var useLig = document.getElementById('encLig').checked;
    var ws = encode(txt, useLig);
    var out = document.getElementById('encOut'); out.innerHTML = '';
    var codeStr = [];
    ws.forEach(function(w, wi){
      if (wi){ var s = document.createElement('img'); s.src = src('*'); s.alt = 'star'; out.appendChild(s); codeStr.push('*'); }
      for (var k = 0; k < w.length; k++){
        var c = w[k];
        if (c.c === '?'){ var u = document.createElement('span'); u.className = 'unk'; u.textContent = '?'; out.appendChild(u); codeStr.push('?'); continue; }
        if (c.grp === 1){
          var box = document.createElement('span'); box.className = 'lp';
          [c, w[k+1]].forEach(function(cc){ var im = document.createElement('img'); im.src = src(cc.c); im.alt = cc.c; box.appendChild(im); codeStr.push(cc.c); });
          out.appendChild(box); k++; continue;
        }
        var im = document.createElement('img'); im.src = src(c.c); im.alt = c.c; out.appendChild(im); codeStr.push(c.c);
      }
    });
    document.getElementById('encCodes').textContent = codeStr.join(' ');
  }

  // sign codes (written order) -> Latin
  var PAIR = {U:['m','u'], E:['[m|n]','e'], I:['n','[i|u]'], Q:['u','q'], R:['r','r'], A:['n','a']};
  function decode(txt){
    var toks = txt.replace(/\n/g,' \n ').split(/[ \t]+/).filter(Boolean);
    var words = [], cur = [], joinNext = false;
    for (var i = 0; i < toks.length; i++){
      var t = toks[i];
      if (t === '\n'){ if (!joinNext && cur.length){ words.push(cur); cur = []; } joinNext = false; continue; }
      if (t === '-'){ joinNext = true; continue; }
      joinNext = false;
      if (t === '*' || t === '.'){ if (cur.length){ words.push(cur); cur = []; } continue; }
      if (t === '~' && PAIR[toks[i+1]]){ cur.push(PAIR[toks[i+1]][0]); cur.push(PAIR[toks[i+1]][1]); i++; continue; }
      if (PAIR[t]){ cur.push('(' + t + ')'); continue; }
      cur.push(SINGLE.indexOf(t) >= 0 ? t : '?');
    }
    if (cur.length) words.push(cur);
    return {written: words.map(function(w){ return w.join(''); }).join(' '),
            latin: words.map(function(w){ return w.slice().reverse().join(''); }).join(' ')};
  }
  function renderDec(){
    var r = decode(document.getElementById('decIn').value);
    document.getElementById('decOut').innerHTML = '<b>as written:</b> ' + esc(r.written) + '<br><b>Latin:</b> ' + esc(r.latin);
  }
  function renderRev(){
    var t = document.getElementById('revIn').value;
    var o = t.split(/(\s+)/).map(function(w){ return /\s/.test(w) ? w : w.split('').reverse().join(''); }).join('');
    document.getElementById('revOut').textContent = o;
  }
  function esc(s){ return s.replace(/[&<>]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]; }); }

  ['encIn','encLig'].forEach(function(id){ document.getElementById(id).addEventListener('input', renderEnc); document.getElementById(id).addEventListener('change', renderEnc); });
  document.getElementById('decIn').addEventListener('input', renderDec);
  document.getElementById('revIn').addEventListener('input', renderRev);
  renderEnc(); renderDec(); renderRev();
})();
