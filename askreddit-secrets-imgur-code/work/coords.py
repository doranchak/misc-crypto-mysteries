#!/usr/bin/env python3
"""Where do the odd decimal seconds (35.1414", 10.434") come from, and do they hide anything?

Usage: python3 -I coords.py <results_dir>
"""
import json, math, os, sys
from fractions import Fraction as F

LAT_DMS = (48, 44, F('35.1414'))
LON_DMS = (120, 16, F('10.434'))


def dd(d, m, s):
    return d + F(m, 60) + s / 3600


def dms(x):
    d = int(x); m = int((x - d) * 60); s = (x - d - F(m, 60)) * 3600
    return d, m, s


out = {}
lat = dd(*LAT_DMS); lon = dd(*LON_DMS)
out['decimal_degrees'] = [float(lat), -float(lon)]
out['degrees_decimal_minutes'] = [f"N48 {float(44 + LAT_DMS[2] / 60):.5f}", f"W120 {float(16 + LON_DMS[2] / 60):.5f}"]
# 1) the seconds are exact products of a decimal-minute reading: 0.58569' * 60 and 0.1739' * 60
out['lat_minutes_exact'] = str(44 + LAT_DMS[2] / 60)   # 44.58569
out['lon_minutes_exact'] = str(16 + LON_DMS[2] / 60)   # 16.1739
# 2) a 6-decimal Google-Maps style value (as u/br0die posted: 48.743095,-120.269565) gives 35.142", 10.434"
for name, v in (('lat_6dp', F('48.743095')), ('lon_6dp', F('120.269565'))):
    d, m, s = dms(v)
    out[name + '_to_dms'] = f"{d} {m} {float(s):.4f}"
# 3) digit readings of the fractional seconds
frac = {'lat_frac': '1414', 'lon_frac': '434', 'lat_sec': '351414', 'lon_sec': '10434'}
A1Z26 = {}
for k, digs in frac.items():
    # all ways to split the digit string into 1..26 chunks
    res = []

    def rec(i, acc):
        if i == len(digs):
            res.append(''.join(acc)); return
        for L in (1, 2):
            if i + L <= len(digs):
                n = int(digs[i:i + L])
                if 1 <= n <= 26 and not (L == 2 and digs[i] == '0'):
                    rec(i + L, acc + [chr(64 + n)])
    rec(0, [])
    A1Z26[k] = res
out['a1z26_readings'] = A1Z26
# 4) base-62 lengths: imgur IDs are 5 (pre-2013) or 7 characters
out['base62_lengths'] = {s: (math.floor(math.log(int(s), 62)) + 1) for s in
                         ['351414', '10434', '1414', '434', '35141410434', '4435141416', '1610434']}
json.dump(out, open(os.path.join(sys.argv[1], 'coords.json'), 'w'), indent=1)
for k, v in out.items():
    print(k, v)
