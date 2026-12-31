import sys, subprocess
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from dotcode_decode import decode_grid
from leaflocker_grids import GRIDS
def enc(t,opt=''):
    out = subprocess.run(['node',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'bwip_enc.js'),t,opt],capture_output=True,text=True)
    return [list(map(int,l)) for l in out.stdout.split('\n')[1:] if l.strip()]
print('--- BWIPP round trips')
for t in ['43sy84sy','8u3s3y11','014r3ru3','Hello World','12345678']:
    for m in ['','mask=2']:
        r=decode_grid(enc(t,m)); print(repr(t),m,'->',repr(r['text']),r['status'],'mask',r['mask'],'data',r['data'])
print('--- Leaflocker transcriptions')
for k,g in GRIDS.items():
    r=decode_grid(g); print(k,repr(r['text']),r['status'],'mask',r['mask'],'bad',r['bad_patterns'],'data',r['data'],'gs1',r['gs1'])
