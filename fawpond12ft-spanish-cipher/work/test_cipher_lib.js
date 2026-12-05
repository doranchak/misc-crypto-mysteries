const fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');
const lib=html.split('<script id="lib">')[1].split('</script>')[0];
eval(lib+`
const t=[];
t.push(['enigma AAA', enigma('AAAAA',['I','II','III'],'B',[0,0,0],[0,0,0],'').out,'BDZGO']);
t.push(['enigma rings BBB', enigma('AAAAA',['I','II','III'],'B',[1,1,1],[0,0,0],'').out,'EWTYX']);
t.push(['hill ACT', hill('ACT','6 24 1 13 16 10 20 17 15',false).out,'POH']);
t.push(['hill dec', hill('POH','6 24 1 13 16 10 20 17 15',true).out,'ACT']);
t.push(['vig', polyalpha('ATTACKATDAWN','LEMON','vig',false).out,'LXFOPVEFRNHR']);
const a=autokey('HOLAAMIGO','CLAVE',false).out; t.push(['autokey rt', autokey(a,'CLAVE',true).out,'HOLAAMIGO']);
const b=polyalpha('HOLAAMIGO','CLAVE','beau',false).out; t.push(['beau rt', polyalpha(b,'CLAVE','beau',true).out,'HOLAAMIGO']);
const v=polyalpha('HOLAAMIGO','CLAVE','var',false).out; t.push(['var rt', polyalpha(v,'CLAVE','var',true).out,'HOLAAMIGO']);
const e=enigma('QUERIDOAMIGO',['III','I','V'],'B',[2,7,13],[16,3,10],'AR BT CZ DX').out; t.push(['enigma rt', enigma(e,['III','I','V'],'B',[2,7,13],[16,3,10],'AR BT CZ DX').out,'QUERIDOAMIGO']);
for(const [n,g,w] of t) console.log(g===w?'ok  ':'FAIL',n,g,w);
console.log('clean', clean('Año ñandú, ¡Hola!'));
`);
