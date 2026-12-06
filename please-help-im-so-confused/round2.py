"""Round 2: files the user collected from the Discord server.

  grid.webp  - the original grid image
  0-.wav     - 10 s audio clip
  clue       - "32 80 80 40 10" (posted in a channel)

Writes spectrogram.png, spectrogram_low.png and results_round2.json.
Run from this folder:  /opt/homebrew/bin/python3.11 -I round2.py
"""
import json, wave
import numpy as np
from PIL import Image
from scipy import signal
from scipy.ndimage import gaussian_filter
from scipy.signal import convolve2d

out = {}
A = np.array([[int(c) for c in r] for r in json.load(open('grids.json'))['grids']['TL']])
N = 15

# ---------------------------------------------------------------- grid.webp
g = np.array(Image.open('grid.webp').convert('L')).astype(float)
H, W = g.shape
read = np.array([[int(g[int((r + .3) * H / N):int((r + .7) * H / N), int((c + .3) * W / N):int((c + .7) * W / N)].mean() < 128)
                  for c in range(N)] for r in range(N)])
out['grid_webp'] = {'size': [W, H], 'identical_to_top_left_tile': bool((read == A).all())}

# ---------------------------------------------------------------- 0-.wav
w = wave.open('0-.wav')
x = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(float)
raw = open('0-.wav', 'rb').read()
lsb = (x.astype(np.int32) & 1).astype(float)
out['wav'] = {'channels': w.getnchannels(), 'rate': w.getframerate(), 'bits': 8 * w.getsampwidth(),
              'seconds': w.getnframes() / w.getframerate(), 'bytes_after_data': len(raw) - 44 - 2 * w.getnframes(),
              'lsb_mean': round(float(lsb.mean()), 4), 'lsb_lag1_corr': round(float(np.corrcoef(lsb[:-1], lsb[1:])[0, 1]), 4),
              'full_scale_samples': int((np.abs(x) >= 32767).sum()),
              'spectrogram_text': '生命の循環、そして死の兆し。',
              'translation': 'The cycle of life, and the signs of death.'}


def spec(nper, hop, fmax, fname, size):
    f, t, S = signal.spectrogram(x, fs=48000, nperseg=nper, noverlap=nper - hop)
    keep = f <= fmax
    L = gaussian_filter(10 * np.log10(S[keep] + 1e-9), 1.0)
    L = L - np.median(L, axis=1, keepdims=True)
    lo, hi = np.percentile(L, 40), np.percentile(L, 99.8)
    a = (255 * (1 - np.clip((L - lo) / (hi - lo), 0, 1)[::-1])).astype(np.uint8)
    Image.fromarray(a).resize(size, Image.LANCZOS).save(fname)


spec(1024, 128, 24000, 'spectrogram.png', (1400, 700))
spec(4096, 256, 1600, 'spectrogram_low.png', (1400, 420))

# ---------------------------------------------------------------- Game of Life
K = np.ones((3, 3), int); K[1, 1] = 0


def step(M, board, rule=((3,), (2, 3))):
    if board == 'torus':
        n = sum(np.roll(np.roll(M, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
    else:
        n = convolve2d(M, K, mode='same')
    b, s = rule
    return np.where(M == 1, np.isin(n, s), np.isin(n, b)).astype(int)


def run(seed, board, gens=3000):
    if board == 'plane':
        M = np.zeros((seed.shape[0] + 240, seed.shape[1] + 240), int)
        M[120:120 + seed.shape[0], 120:120 + seed.shape[1]] = seed
    else:
        M = seed.copy()
    pops, seen = [int(M.sum())], {M.tobytes(): 0}
    for gen in range(1, gens):
        M = step(M, board)
        pops.append(int(M.sum()))
        if M.sum() == 0:
            return {'fate': 'dies', 'generation': gen, 'pops': pops}, M
        k = M.tobytes()
        if k in seen:
            return {'fate': 'settles', 'generation': seen[k], 'period': gen - seen[k], 'final_pop': int(M.sum()),
                    'pops': pops}, M
        seen[k] = gen
    return {'fate': 'running', 'pops': pops}, M


life = {}
for board in ('plane', 'torus', 'dead_border'):
    info, M = run(A, 'torus' if board == 'torus' else ('plane' if board == 'plane' else 'dead'))
    p = info['pops']
    info['pops_at_10_32_40_80'] = [p[i] if i < len(p) else p[-1] for i in (10, 32, 40, 80)]
    info['pops'] = p[:70]
    life[board] = info
out['life_on_grid'] = life

# ---------------------------------------------------------------- the clue "32 80 80 40 10"
CLUE = [32, 80, 80, 40, 10]
P = np.array([[int(c) for c in format(v, '07b')] for v in CLUE])
out['clue'] = {'ascii': ''.join(chr(v) for v in CLUE).replace('\n', '\\n'),
               'hex': ' '.join(f'{v:02X}' for v in CLUE),
               'bitmap_7bit': [''.join('#' if b else '.' for b in r) for r in P]}
info, _ = run(P, 'plane', 500)
out['clue']['bitmap_as_life_seed'] = {k: v for k, v in info.items() if k != 'pops'} | {'pops': info['pops'][:25]}

# bitmap as a sub-pattern of the grid (any orientation, black cells only)
Q0 = P[:, :6]
hit = False
for k in range(4):
    for Q in (np.rot90(Q0, k), np.rot90(Q0, k).T):
        h, w_ = Q.shape
        Z = np.zeros((N + 2 * h, N + 2 * w_), int); Z[h:h + N, w_:w_ + N] = A
        for y in range(Z.shape[0] - h + 1):
            for xx in range(Z.shape[1] - w_ + 1):
                if (Z[y:y + h, xx:xx + w_][Q == 1] == 1).all():
                    hit = True
out['clue']['bitmap_inside_grid'] = hit

# bitmap anywhere in the first 120 generations of the grid (exact 5x6 window)
best = {}
for board in ('plane', 'torus', 'dead'):
    M = A.copy()
    if board == 'plane':
        M = np.zeros((60, 60), int); M[22:37, 22:37] = A
    b = 0
    for gen in range(120):
        for k in range(4):
            for Q in (np.rot90(Q0, k), np.rot90(Q0, k).T):
                h, w_ = Q.shape
                for y in range(M.shape[0] - h + 1):
                    for xx in range(M.shape[1] - w_ + 1):
                        b = max(b, int((M[y:y + h, xx:xx + w_] == Q).sum()))
        M = step(M, board)
    best[board] = f'{b} of 30 cells'
out['clue']['best_window_match_in_evolution'] = best

# numbers inside the WAV
xs = x.astype(int)
out['clue']['in_wav_bytes'] = any(raw.find(p) >= 0 for p in (bytes(CLUE), b'3280804010', b'32 80 80 40 10'))
out['clue']['in_wav_samples'] = bool(any((xs[i:i + 5] == CLUE).all() or (xs[i:i + 5] == -np.array(CLUE)).all()
                                         for i in np.where(np.abs(xs) == 32)[0] if i + 5 <= len(xs)))

# ---------------------------------------------------------------- more readings of the numbers
import base64
num = {}
for B in range(81, 101):
    v = 0
    for d in CLUE:
        v = v * B + d
    num[f'base{B}'] = v.to_bytes((v.bit_length() + 7) // 8, 'big').hex(' ')
num['ascii85_chars'] = ''.join(chr(33 + d) for d in CLUE)
num['ascii85_bytes'] = base64.a85decode(num['ascii85_chars']).hex(' ')
PAGER = {1: 'あいうえおABCDE', 2: 'かきくけこFGHIJ', 3: 'さしすせそKLMNO', 4: 'たちつてとPQRST', 5: 'なにぬねのUVWXY',
         6: 'はひふへほZ?!-/', 7: 'まみむめも¥&   ', 8: 'や(ゆ)よ*#    ', 9: 'らりるれろ12345', 0: 'わをん゛゜67890'}
num['pager'] = ''.join(PAGER[d // 10][(d % 10 - 1) % 10] for d in CLUE)
num['jis_kuten_32-80_80-40'] = bytes([0xA0 + 32, 0xA0 + 80, 0xA0 + 80, 0xA0 + 40]).decode('euc_jp')
out['clue']['other_readings'] = num

# population fingerprint: does the live-cell count ever run 32,80,80,40,10?
QR = np.array([int(c) for c in
               '111111100100101111111100000101001001000001101110100100001011101101110101001001011101101110100011101011101100000101110101000001111111101010101111111000000000011100000000111110111100110101010010000000110110101101010101110101001111001010011010000010001100000110110101001000000000000001100110111100111111101000111100110100000100110110001101101110101010101000101101110101000100011110101110101101111000000100000101011000101011111111101101111000010']).reshape(21, 21)
G = {k: np.array([[int(c) for c in r] for r in v]) for k, v in json.load(open('grids.json'))['grids'].items()}
seeds = {'grid': A, 'grid_inv': 1 - A, 'qr': QR, 'qr_inv': 1 - QR,
         'composite': np.block([[G['TL'], G['TR']], [G['BL'], G['BR']]])}
fp = {}
for name, S in seeds.items():
    for board in ('plane', 'torus', 'dead'):
        if board == 'plane':
            M = np.zeros((S.shape[0] + 200, S.shape[1] + 200), int); M[100:100 + S.shape[0], 100:100 + S.shape[1]] = S
        else:
            M = S.copy()
        pops = [int(M.sum())]
        for _ in range(400):
            M = step(M, board); pops.append(int(M.sum()))
        hit = any([pops[i + j * k] for j in range(5)] == CLUE for k in range(1, 60) for i in range(len(pops) - 4 * k))
        fp[f'{name}/{board}'] = hit
out['clue']['population_fingerprint_found'] = fp

# overlay (XOR) of frames 32, 80, 80, 40, 10
ov = {}
for board in ('plane', 'torus', 'dead'):
    M = A.copy()
    if board == 'plane':
        M = np.zeros((45, 45), int); M[15:30, 15:30] = A
    fr = [M]
    for _ in range(80):
        M = step(M, board); fr.append(M)
    X = fr[32] ^ fr[80] ^ fr[80] ^ fr[40] ^ fr[10]
    ov[board] = int(X.sum())
out['clue']['xor_overlay_live_cells'] = ov

# how unusual is dying out on a 15x15 wrap-around board?
rng = np.random.default_rng(7)
dies, late = 0, 0
for _ in range(3000):
    M = np.zeros(225, int); M[rng.choice(225, 57, replace=False)] = 1
    info, _ = run(M.reshape(15, 15), 'torus')
    if info['fate'] == 'dies':
        dies += 1; late += info['generation'] >= 61
out['torus_death_baseline'] = {'random_grids': 3000, 'die_fraction': round(dies / 3000, 3),
                               'die_at_gen_61_or_later': round(late / 3000, 3)}

json.dump(out, open('results_round2.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: (v if k != 'life_on_grid' else {b: {kk: vv for kk, vv in i.items() if kk != 'pops'} for b, i in v.items()})
                  for k, v in out.items()}, indent=1, ensure_ascii=False))
