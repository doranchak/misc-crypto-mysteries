import mpmath as mp, json
mp.mp.dps=2100
C={
'pi':mp.pi,'e':mp.e,'sqrt2':mp.sqrt(2),'sqrt3':mp.sqrt(3),'sqrt5':mp.sqrt(5),'phi':(1+mp.sqrt(5))/2,
'ln2':mp.log(2),'ln10':mp.log(10),'gamma':mp.euler,'catalan':mp.catalan,'apery':mp.zeta(3),
'sqrt7':mp.sqrt(7),'sqrt6':mp.sqrt(6),'sqrt8':mp.sqrt(8),'sqrt10':mp.sqrt(10),'cbrt2':mp.cbrt(2),'pi2':mp.pi**2,
'1/pi':1/mp.pi,'2pi':2*mp.pi,'pi/2':mp.pi/2,'e^pi':mp.e**mp.pi,'pi^e':mp.pi**mp.e,'1/e':1/mp.e,'log10e':mp.log10(mp.e),
'sqrtpi':mp.sqrt(mp.pi),'ln3':mp.log(3),'sqrt11':mp.sqrt(11),'sqrt13':mp.sqrt(13),'feig':mp.mpf('4.669201609102990671853203820466201617258185577475768632745651343004134330211314737138689744023948013817165984855189815134408627142027932522312442988890890859944935463236713411532481714219947455644365823793202009561058330575458617652222070385410646749494284981453391726200568755665952339875603825637225'),
'sqrt2/2':mp.sqrt(2)/2,'ln5':mp.log(5),'tau':2*mp.pi,'e^2':mp.e**2,'sqrte':mp.sqrt(mp.e),'cbrt3':mp.cbrt(3),
'sqrt12':mp.sqrt(12),'sqrt15':mp.sqrt(15),'sqrt17':mp.sqrt(17),'plastic':mp.findroot(lambda x:x**3-x-1,1.3),
'gelfond':mp.e**mp.pi,'khinchin':mp.khinchin,'glaisher':mp.glaisher,'1/7':mp.mpf(1)/7,'22/7':mp.mpf(22)/7,'355/113':mp.mpf(355)/113,
}
out={}
for k,v in C.items():
    s=mp.nstr(v,2050,strip_zeros=False).replace('.','').replace('-','')
    out[k]=s[:2000]
json.dump(out,open('consts.json','w'))
print(len(out))
