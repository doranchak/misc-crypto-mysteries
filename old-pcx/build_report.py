#!/usr/bin/env python3
"""Rebuild the old-pcx report from the lossless PNG that GIMP produced.

GIMP drew the carved .pcx at 1 bit per pixel, 1800 px = 225 bytes per row, so
packing the 1200 rows back into bytes gives exactly the byte stream that the
PCX run-length decoder produced (270,000 bytes).  Everything below works on
that stream:

  * runs of 0x00 that are exact multiples of 512 bytes = floppy sectors that
    ddrescue could not read and filled with zeros (zero bytes are literals, so
    they pass through the decoder 1:1);
  * the readable stretches between them are either 1-bit scan data (the image
    the header describes) or 8-bit samples from a second, 24-bit colour PCX
    (3 planes x 1683 bytes per scanline) whose header sector was unreadable;
  * re-encoding each stretch with a standard PCX encoder gives its size on
    disk, which lands on whole sectors and lays out on an 18-sector x 2-head
    cylinder grid.

Run with /opt/homebrew/bin/python3.11 build_report.py (numpy, scipy, Pillow).
Writes img/*.png, report_data.json and index.html.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import median_filter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'tuke9u99ew4i1.png')
IMG = os.path.join(HERE, 'img')
os.makedirs(IMG, exist_ok=True)

W, H, BPL = 1800, 1200, 225
P = 1683                       # bytes per colour plane line
SECTOR = 512

# ---------------------------------------------------------------- decode
rgb = np.array(Image.open(SRC).convert('RGB'))
assert rgb.shape == (H, W, 3)
colours = np.unique(rgb.reshape(-1, 3), axis=0)
bits = (rgb[:, :, 0] >= 128).astype(np.uint8)          # white = 1
B = np.packbits(bits, axis=1)                           # 1200 x 225
S = B.reshape(-1).astype(int)
nonff = np.flatnonzero(S != 0xFF)
EOF = int(nonff[-1]) + 1                                # GIMP fills past EOF with 0xFF

# ---------------------------------------------------------------- zero runs
def zero_runs(s, minlen=256):
    out, i, n = [], 0, len(s)
    while i < n:
        if s[i] == 0:
            j = i
            while j < n and s[j] == 0:
                j += 1
            if j - i >= minlen:
                out.append((i, j))
            i = j
        else:
            i += 1
    return out

zr = zero_runs(S[:EOF])
segs = []          # (kind, a, b)
pos = 0
for a, b in zr:
    if a > pos:
        segs.append(['good', pos, a])
    segs.append(['zero', a, b])
    pos = b
segs.append(['good', pos, EOF])

# ---------------------------------------------------------------- classify good stretches
pc = np.array([bin(i).count('1') for i in range(256)])
def numdiff(x):
    m = (x != 0) & (x != 255)
    mm = m[:-1] & m[1:]
    d = np.abs(np.diff(x))[mm]
    return float(d.mean()) if len(d) else 0.0

def pcx_enclen(x, line=None):
    """Bytes a standard PCX RLE encoder needs for decoded bytes x."""
    n = i = 0
    L = len(x)
    while i < L:
        v = x[i]
        lim = L if not line else min(L, (i // line + 1) * line)
        j = i + 1
        while j < lim and x[j] == v and j - i < 63:
            j += 1
        n += 1 if (j - i == 1 and v < 0xC0) else 2
        i = j
    return n

rows = []
first = True
for k, a, b in segs:
    x = S[a:b]
    if k == 'zero':
        L = b - a
        sec = L // SECTOR
        rows.append(dict(kind='zero', a=a, b=b, dec=L, sectors=sec, extra=L - sec * SECTOR))
    else:
        nd = numdiff(x)
        ext = float(np.isin(x, [0x00, 0xFF]).mean())   # 1-bit scans are mostly 00/FF bytes
        kind = 'mono' if ext > 0.4 else 'colour'
        enc = pcx_enclen(x, BPL if kind == 'mono' else P) + (128 if first else 0)
        rows.append(dict(kind=kind, a=a, b=b, dec=b - a, numdiff=round(nd, 1), ext=round(ext, 2),
                         enc=enc, enc_sectors=round(enc / SECTOR, 2),
                         sectors=max(1, int(round(enc / SECTOR)))))
    first = False
# two mono stretches re-encode slightly long (their encoder lets runs cross rows)
for r in rows:
    if r['kind'] == 'mono' and r['enc_sectors'] > 4 and r['enc_sectors'] % 1 < 0.45:
        r['sectors'] = int(r['enc_sectors'])

# ---------------------------------------------------------------- sector map on the cylinder grid
seq = ''.join(('Z' if r['kind'] == 'zero' else ('M' if r['kind'] == 'mono' else 'C')) * r['sectors']
              for r in rows)
CYL_OFFSET = 10                 # carve sector 0 = head 0, sector 11 of a cylinder
grid = ['?'] * CYL_OFFSET + list(seq)
grid += ['.'] * ((-len(grid)) % 36)
cyl_rows = [grid[i:i + 36] for i in range(0, len(grid), 36)]
carve_sectors = len(seq)

# ---------------------------------------------------------------- 1-bit fragments
mono = [r for r in rows if r['kind'] == 'mono']
names = ['F%d' % i for i in range(len(mono))]
# bytes at the start of a fragment that the decoder read one byte out of step
# (runs of 63 x a PCX count byte); shown as unknown
MISALIGNED = {'F2': 182, 'F3': 400}   # d6x63 c1x63 c6x56 / ffx63 cex63 c1x63 c5x211

def frag_image(r, shift, prefix):
    a, b = r['a'], r['b']
    p0 = a + shift
    r0 = p0 // BPL
    r1 = (b - 1 + shift) // BPL + 1
    arr = np.full((r1 - r0) * BPL, -1, int)
    seg = S[a:b].copy()
    arr[p0 - r0 * BPL: p0 - r0 * BPL + len(seg)] = seg
    if prefix:
        arr[p0 - r0 * BPL: p0 - r0 * BPL + prefix] = -1
    rr = arr.reshape(-1, BPL)
    out = np.zeros((rr.shape[0], W), np.uint8)
    unk = rr < 0
    bitsv = np.unpackbits(np.where(unk, 0, rr).astype(np.uint8), axis=1) * 255
    out[:] = bitsv
    out[np.repeat(unk, 8, axis=1)] = 170
    return out, r0

def vertical_edge(r):
    img, _ = frag_image(r, 0, 0)
    a = img[2:]
    ok = (a != 170).all(1)
    blk = (a[ok] == 0).mean(0)
    d = blk[:-1] - blk[1:]                      # black -> white going right
    x = int(np.argmax(d)) + 1
    return x, float(blk[x - 1]), float(blk[x])

edges = {}
for n, r in zip(names, mono):
    edges[n] = vertical_edge(r)
REF_BYTE = edges['F2'][0] // 8                  # F2's left dark block ends at byte 12
shifts = {}
for n in names:
    x, before, after = edges[n]
    strong = before - after > 0.15 and x % 8 == 0
    if n == 'F0' or not strong:
        shifts[n] = 0
    else:
        s = REF_BYTE - x // 8
        shifts[n] = 0 if abs(s) <= 1 else s
good_mono_rows = sum(r['dec'] for r in mono) / BPL
good_mono_sectors = sum(r['sectors'] for r in mono)
rows_per_sector = good_mono_rows / good_mono_sectors

# restored (stacked) image with estimated gaps
FONT_PATHS = ['/System/Library/Fonts/Helvetica.ttc', '/System/Library/Fonts/SFNS.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
def font(sz):
    for p in FONT_PATHS:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

pieces = []          # (kind, array or height, label)
mono_idx = 0
for r in rows:
    if r['a'] >= mono[-1]['b']:
        break
    if r['kind'] == 'mono':
        n = names[mono_idx]
        img, _ = frag_image(r, shifts[n], MISALIGNED.get(n, 0))
        pieces.append(('frag', img, n))
        mono_idx += 1
    elif r['kind'] == 'zero':
        h = int(round(r['sectors'] * rows_per_sector))
        pieces.append(('gap', h, '%d unreadable sector%s  (~%d rows missing, estimate)'
                       % (r['sectors'], '' if r['sectors'] == 1 else 's', h)))
MARGIN = 330
total_h = sum(p[1].shape[0] if p[0] == 'frag' else p[1] for p in pieces)
canvas = Image.new('RGB', (W + MARGIN, total_h), (255, 255, 255))
dr = ImageDraw.Draw(canvas)
y = 0
f_lab, f_small = font(30), font(22)
frag_y = {}
labels = []
for kind, obj, lab in pieces:
    if kind == 'frag':
        canvas.paste(Image.fromarray(obj).convert('RGB'), (0, y))
        frag_y[lab] = (y, y + obj.shape[0])
        labels.append((y, lab))
        y += obj.shape[0]
    else:
        h = obj
        tile = Image.new('RGB', (W, h), (232, 228, 220))
        td = ImageDraw.Draw(tile)
        for k in range(-h, W, 18):
            td.line([(k, h), (k + h, 0)], fill=(214, 208, 198), width=3)
        canvas.paste(tile, (0, y))
        if h >= 26:
            dr.text((20, y + h // 2 - 13), lab, fill=(110, 100, 90), font=f_small)
        y += h
last = -100
for y0, lab in labels:
    ty = max(y0, last + 70)
    dr.line([(W, y0 + 1), (W + 10, ty + 18)], fill=(150, 150, 150), width=2)
    dr.text((W + 16, ty), lab, fill=(20, 20, 20), font=f_lab)
    sh = shifts[lab]
    note = ('shifted %+d bytes' % sh) if sh else ('true position' if lab == 'F0' else 'not shifted')
    dr.text((W + 16, ty + 36), note, fill=(90, 90, 90), font=f_small)
    last = ty
canvas.save(os.path.join(IMG, 'restored_1bit.png'), optimize=True)

# ---------------------------------------------------------------- subject close-ups
from scipy.ndimage import binary_opening, binary_closing
aligned = {}
for n, r in zip(names, mono):
    aligned[n], _ = frag_image(r, shifts[n], MISALIGNED.get(n, 0))
INK = (180, 83, 42)

def annotated(arr, x0, x1, scale, top, notes, bottom=0, extra=None):
    """Crop columns x0:x1 of a stacked fragment array, scale it, and draw
    notes = [(text, (x, y) in source pixels, (tx, ty) label pos in output px)]."""
    crop = arr[:, x0:x1]
    h, w = crop.shape
    im = Image.fromarray(crop).convert('RGB').resize((w * scale, h * scale), Image.NEAREST)
    out = Image.new('RGB', (w * scale, h * scale + top + bottom), (255, 255, 255))
    out.paste(im, (0, top))
    d = ImageDraw.Draw(out)
    if extra:
        extra(d, lambda x, y: ((x - x0) * scale, y * scale + top))
    f = font(24)
    for text, (sx, sy), (tx, ty) in notes:
        px, py = (sx - x0) * scale, sy * scale + top
        tw = d.textlength(text, font=f)
        ax = tx + tw / 2 if abs(tx + tw / 2 - px) < tw / 2 else (tx if px < tx else tx + tw)
        d.line([(ax, ty + 28 if ty < py else ty - 2), (px, py)], fill=INK, width=3)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], outline=INK, width=3)
        d.text((tx, ty), text, fill=INK, font=f)
    return out

# saw close-up: F4 rows 205..317, fitted back line of the blade
f4 = aligned['F4']
R0 = 205
blk = binary_opening(f4[R0:] == 0, structure=np.ones((3, 3)))
topedge = {}
for x in range(1150, 1800):
    ys = np.flatnonzero(blk[:, x])
    if len(ys):
        topedge[x] = R0 + int(ys[0])
X = np.array([x for x in range(1240, 1580) if x in topedge])
Y = np.array([topedge[x] for x in X])
fit = np.polyfit(X, Y, 1)
back_resid = float(np.std(Y - np.polyval(fit, X)))
handle_top = min(topedge[x] for x in range(1650, 1760) if x in topedge)
hole = (f4[300:318, 1630:1720] != 0)          # white columns inside the grip
hole_cols = np.flatnonzero(hole.mean(0) > 0.7) + 1630
def texture(rows, cols):
    r = f4[rows, cols] == 0
    m = binary_closing(r, np.ones((7, 7)))
    return float(r[m].mean()), float(np.abs(np.diff(r.astype(int), axis=1))[m[:, 1:]].mean())
tex_blade = texture(slice(305, 318), slice(1250, 1560))
tex_handle = texture(slice(280, 318), slice(1600, 1645))
saw = dict(slope_deg=round(float(np.degrees(np.arctan(-fit[0]))), 1), back_resid=round(back_resid, 1),
           back_x=[int(X[0]), int(X[-1])], back_y=[int(round(np.polyval(fit, X[0]))), int(round(np.polyval(fit, X[-1])))],
           handle_top=handle_top, handle_x=[1595, 1762], hole_x=[int(hole_cols.min()), int(hole_cols.max())],
           hole_top=289, rise=int(round(np.polyval(fit, 1700))) - handle_top,
           tex_blade=[round(v, 2) for v in tex_blade], tex_handle=[round(v, 2) for v in tex_handle])

def saw_extra(d, P):
    # dashed extension of the blade's back line under the grip
    xa, xb = 1240, 1740
    for xs in range(xa, xb, 16):
        p1 = P(xs, np.polyval(fit, xs) - R0)
        p2 = P(min(xs + 9, xb), np.polyval(fit, min(xs + 9, xb)) - R0)
        d.line([p1, p2], fill=(42, 111, 151), width=3)
sub = f4[R0:]
TOPM, IMH = 40, (f4.shape[0] - R0) * 2
saw_img = annotated(sub, 1180, 1800, 2, TOPM, [
    ('blade back: straight, ~%.0f° slope' % saw['slope_deg'], (1400, np.polyval(fit, 1400) - R0), (40, 110)),
    ('grip rises ~%d px above the back line' % saw['rise'], (1722, handle_top - R0), (520, 40)),
    ('light highlight on the grip front', (1612, 306 - R0), (250, TOPM + IMH + 12)),
    ('opening, walled on 3 sides; top above the line', (1667, 300 - R0), (700, TOPM + IMH + 12)),
], bottom=118, extra=saw_extra)
dd = ImageDraw.Draw(saw_img)
dd.text((10, TOPM + IMH + 54), 'blue dashes = the blade-back line continued under the grip', fill=(42, 111, 151), font=font(20))
dd.text((10, TOPM + IMH + 82), 'fragment F4 ends at the grey line; the next 6 sectors are unreadable, so the lower edge (teeth?) and the rest of the grip are lost',
        fill=(110, 100, 90), font=font(20))
saw_img.save(os.path.join(IMG, 'subject_saw.png'), optimize=True)

# upper middle objects: end of F1, F2, F3 (stacked with thin grey separators)
sep = np.full((5, W), 170, np.uint8)
up = np.concatenate([aligned['F1'][-18:], sep, aligned['F2'], sep, aligned['F3']], 0)
o2 = 18 + 5
up_img = annotated(up, 250, 800, 2, 130, [
    ('rounded object on a thin stem', (418, o2 + 18), (20, 15)),
    ('thin horizontal line (top edge of something larger?)', (560, o2 + 52), (20, 65)),
    ('rounded object', (325, o2 + 53), (20, up.shape[0] * 2 + 130 - 0 + 10)),
    ('upright bar with a light streak', (705, o2 + 25), (560, 15)),
    ('small ring (F3, several sectors lower)', (712, o2 + 57 + 5 + 18), (560, up.shape[0] * 2 + 130 + 10)),
], bottom=60)
up_img.save(os.path.join(IMG, 'subject_upper.png'), optimize=True)

# left-edge object: F2, F3, top of F4
le = np.concatenate([aligned['F2'], sep, aligned['F3'], sep, aligned['F4'][:105]], 0)
le_img = annotated(le, 0, 190, 3, 120, [
    ('straight right side (x = 96)', (96, 30), (300, 15)),
    ('rounded end', (60, 57 + 5 + 30 + 5 + 76), (300, 520)),
    ('light highlight', (37, 57 + 5 + 30 + 5 + 52), (300, 440)),
])
le_img.save(os.path.join(IMG, 'subject_left.png'), optimize=True)

# ---------------------------------------------------------------- annotated original
ann = np.where(bits[:, :, None] == 1, 255, 0).astype(np.uint8).repeat(3, axis=2)
flat = ann.reshape(H, BPL, 8, 3)
def paint(a, b, black, white):
    for p in range(a, b):
        rr, cc = divmod(p, BPL)
        cell = flat[rr, cc]
        m = bits[rr, cc * 8:(cc + 1) * 8] == 1
        cell[~m] = black
        cell[m] = white
for r in rows:
    if r['kind'] == 'zero':
        paint(r['a'], r['b'], (176, 54, 44), (176, 54, 44))
    elif r['kind'] == 'colour':
        paint(r['a'], r['b'], (30, 92, 120), (196, 226, 238))
paint(EOF, H * BPL, (200, 200, 200), (226, 226, 226))
annimg = Image.new('RGB', (W + 420, H), (255, 255, 255))
annimg.paste(Image.fromarray(ann.reshape(H, W, 3)), (0, 0))
da = ImageDraw.Draw(annimg)
f_ann = font(24)
def label_at(row, text, colour):
    da.line([(W + 4, row), (W + 24, row)], fill=colour, width=3)
    da.text((W + 30, row - 13), text, fill=colour, font=f_ann)
last_y = -100
for n, r in zip(names, mono):
    yy = max(r['a'] // BPL + (r['b'] - r['a']) // BPL // 2, last_y + 28)
    label_at(yy, '%s  1-bit scan data' % n, (20, 20, 20)); last_y = yy
cz = [r for r in rows if r['kind'] == 'colour']
label_at(cz[0]['a'] // BPL + 10, 'colour PCX data starts', (30, 92, 120))
label_at(780, 'colour data (teal) between', (30, 92, 120))
label_at(808, 'zero-filled sectors (red)', (176, 54, 44))
label_at(EOF // BPL + 60, 'end of carved file', (120, 120, 120))
label_at(EOF // BPL + 88, '(GIMP pads with white)', (120, 120, 120))
annimg.save(os.path.join(IMG, 'annotated.png'), optimize=True)

# ---------------------------------------------------------------- zoom: colour bytes drawn as bits
zy0, zy1 = 628, 660
z = bits[zy0:zy1, 0:400] * 255
Image.fromarray(z.astype(np.uint8)).resize((1600, (zy1 - zy0) * 4), Image.NEAREST).save(
    os.path.join(IMG, 'zoom_colour_as_bits.png'), optimize=True)
hexrows = []
for yy in [631, 632, 638, 645, 649, 650]:
    hexrows.append(dict(row=yy, hex=' '.join('%02x' % v for v in B[yy, :24])))

# ---------------------------------------------------------------- colour scanlines
def misaligned_prefix(a, b):
    """Length of a leading stretch decoded one byte out of step: long runs whose
    values are PCX escape bytes 0xC1-0xC5."""
    i = a
    while i < b:
        j = i
        while j < b and S[j] == S[i]:
            j += 1
        if (0xC1 <= S[i] <= 0xC5 and j - i >= 8) or (i > a and j - i == 256):
            i = j          # a run of 256 = GIMP reading a 0xC0 count byte as 'repeat 256'
            continue
        break
    return i - a

def find_line_start(a, b):
    """Scanline phase from the quantisation signature: only the 6-bit green
    plane holds values whose low nibble is 7 or 8 (e7, d8, ...). Score every
    phase s by (#such values inside the predicted G spans) - (# outside)."""
    L3 = 3 * P
    odd8 = np.flatnonzero(np.isin(S[a:b] % 16, [7, 8])) + a
    h = np.bincount(odd8 % L3, minlength=L3)
    cs = np.concatenate([[0], np.cumsum(np.concatenate([h, h]))])
    tot = h.sum()
    best = None
    for s in range(L3):
        g0 = (s + P) % L3                      # G span = [s+P, s+2P) mod 3P
        inside = cs[g0 + P] - cs[g0]
        sc = 2 * inside - tot
        if best is None or sc > best[0]:
            best = (sc, s)
    s = best[1]
    while s < a:                               # first line start at or after a
        s += L3
    return s - L3 if s - L3 >= a - L3 else s

strips, strip_meta = [], []
for r in cz:
    a, b = r['a'], r['b']
    pre = misaligned_prefix(a, b)
    r['misaligned_prefix'] = pre
    a2 = a + pre
    if b - a2 < 2000:
        continue
    s0 = find_line_start(a2, b)
    lines = {}
    for p in range(a2, b):
        k, o = divmod(p - s0, 3 * P)
        lines.setdefault(k, np.full((3, P), np.nan))[o // P, o % P] = S[p]
    # merge the (at most two) adjacent scanlines a fragment touches: rows k-1 and k
    # are neighbouring image rows, so a channel missing from one is taken from the other
    ks = sorted(lines, key=lambda k: -np.isfinite(lines[k]).sum())
    main = lines[ks[0]].copy()
    for k in ks[1:]:
        hole = np.isnan(main)
        main[hole] = lines[k][hole]
    cov = float(np.isfinite(main).all(0).mean())
    strips.append(main)
    strip_meta.append(dict(seg_a=a, seg_b=b, prefix=pre, line_start=int(s0 + ks[0] * 3 * P),
                           lines_used=len(ks), coverage=round(cov, 2)))
SH = 44
canv = []
for arr in strips:
    miss = np.isnan(arr).any(0)
    line = np.nan_to_num(arr, nan=0).T.clip(0, 255).astype(np.uint8)
    line[miss] = [70, 70, 70]
    canv.append(np.repeat(line[None], SH, 0))
    canv.append(np.full((8, P, 3), 255, np.uint8))
cs = np.concatenate(canv[:-1], 0)
Image.fromarray(cs).save(os.path.join(IMG, 'colour_strips.png'), optimize=True)
# per-plane statistics (R, G, B order as stored: plane 0 = R)
plane_stats = []
allv = [[], [], []]
for arr in strips:
    for c in range(3):
        allv[c] += list(arr[c][~np.isnan(arr[c])].astype(int))
for c, name in enumerate(['R', 'G', 'B']):
    v = np.array(allv[c])
    q16 = float(np.isin(v % 16, [0, 15]).mean())
    q8 = float(np.isin(v % 8, [0, 7]).mean())
    noise = []
    for arr in strips:
        u = arr[c][~np.isnan(arr[c])]
        bg = u[u > 150]
        noise.append(np.mean(np.abs(np.diff(bg))))
    vals, cnt = np.unique(v[v > 150], return_counts=True)
    top = sorted(zip(cnt, vals), reverse=True)[:8]
    plane_stats.append(dict(ch=name, median=int(np.median(v)), q16=round(q16, 3), q8=round(q8, 3),
                            distinct=int(len(np.unique(v))), noise=round(float(np.mean(noise)), 1),
                            top=['%02x' % t[1] for t in top]))
allpix = np.concatenate([a.reshape(3, -1) for a in strips], axis=1)
allpix = allpix[:, np.isfinite(allpix).all(0)]
dark = allpix[:, allpix.mean(0) < 150]
obj_rgb = [int(round(v)) for v in dark.mean(1)]
bg_rgb = [int(round(np.nanmedian(np.concatenate([a[c][:700] for a in strips])))) for c in range(3)]

# byte plot data: the longest colour stretch that decodes in step from its first byte
pm = max((m for m in strip_meta if m['prefix'] == 0), key=lambda m: m['seg_b'] - m['seg_a'])
plot_data = dict(start=pm['seg_a'], line_start=pm['line_start'], P=P,
                 vals=[int(v) for v in S[pm['seg_a']:pm['seg_b']]])

# ---------------------------------------------------------------- data for the page
segtab = []
for r in rows:
    d = dict(kind=r['kind'], a=r['a'], b=r['b'], dec=r['dec'], sectors=r['sectors'],
             row_a=r['a'] // BPL, row_b=(r['b'] - 1) // BPL)
    if r['kind'] == 'zero':
        d['extra'] = r['extra']
    else:
        d['enc'] = r['enc']; d['enc_sectors'] = r['enc_sectors']; d['numdiff'] = r['numdiff']
    segtab.append(d)
mono_names = {}
for n, r in zip(names, mono):
    mono_names[r['a']] = n
for d in segtab:
    if d['a'] in mono_names:
        d['name'] = mono_names[d['a']]
data = dict(
    colours=[list(map(int, c)) for c in colours], eof=EOF, eof_row=EOF // BPL,
    segments=segtab, carve_sectors=carve_sectors, carve_bytes=carve_sectors * SECTOR,
    cyl_offset=CYL_OFFSET, cylinders=[''.join(c) for c in cyl_rows],
    edges={n: [e[0], round(e[1], 2), round(e[2], 2)] for n, e in edges.items()},
    shifts=shifts, rows_per_sector=round(rows_per_sector, 1),
    good_mono_rows=int(good_mono_rows), good_mono_sectors=good_mono_sectors,
    plane_stats=plane_stats, obj_rgb=obj_rgb, bg_rgb=bg_rgb, strips=strip_meta,
    hexrows=hexrows, plot=plot_data, frag_y=frag_y, saw=saw,
)
json.dump(data, open(os.path.join(HERE, 'report_data.json'), 'w'), indent=1)

# ---------------------------------------------------------------- page
tpl = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
page = tpl.replace('/*__DATA__*/null', json.dumps(data, separators=(',', ':')))
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(page)

print('colours in PNG:', len(colours), '| EOF byte', EOF, 'row', EOF // BPL)
for d in segtab:
    print(d)
print('carve sectors', carve_sectors, '=', carve_sectors * SECTOR, 'bytes')
for c in cyl_rows:
    print(''.join(c[:18]), '|', ''.join(c[18:]))
print('edges', edges, 'shifts', shifts, 'rows/sector %.1f' % rows_per_sector)
print('plane stats', plane_stats)
print('bg', bg_rgb, 'object', obj_rgb)
print('strips', strip_meta)
print('saw', saw)
