import sys; sys.path.insert(0,'work3')
from lines import L
from crop import crop
import os; os.makedirs("work3/crops",exist_ok=True)
for li,(y0,y1) in L.items():
    crop(f'work3/crops/l{li:02d}a.png',y0,y1,295,880,3,'red')
    crop(f'work3/crops/l{li:02d}b.png',y0,y1,840,1435,3,'red')
