"""Cipher 71: apply F B' U2 R2 L2 U D' to a solved Rubik's cube; print each face's 3x3 colour pattern."""
import numpy as np, itertools
# stickers: (position vector, normal vector, colour=initial face)
faces = {'U': (0, 1, 0), 'D': (0, -1, 0), 'F': (0, 0, 1), 'B': (0, 0, -1), 'R': (1, 0, 0), 'L': (-1, 0, 0)}
st = []
for f, n in faces.items():
    n = np.array(n)
    for p in itertools.product((-1, 0, 1), repeat=3):
        p = np.array(p)
        if np.dot(p, n) == 1: st.append([p.copy(), n.copy(), f])
def rot(axis, k):  # rotation by k*90deg clockwise looking at the face along +axis
    a = np.array(axis); M = np.eye(3, dtype=int)
    for _ in range(k % 4):
        # clockwise when viewed from outside along axis = rotation by -90 about axis
        x, y, z = a
        R = np.array([[x*x, x*y - z, x*z + y], [y*x + z, y*y, y*z - x], [z*x - y, z*y + x, z*z]])  # +90 about axis
        M = R.T @ M  # -90
    return M
def move(m):
    f = m[0]; k = 1 if len(m) == 1 else (2 if m[1] == '2' else 3)
    ax = np.array(faces[f])
    R = rot(ax, k)
    for s in st:
        if np.dot(s[0], ax) == 1:
            s[0] = R @ s[0]; s[1] = R @ s[1]
seq = "F B' U2 R2 L2 U D'".split()
for m in seq: move(m)
# face grids: define for each face the (row, col) coordinates
view = {'U': ((0,0,-1),(1,0,0)), 'D': ((0,0,1),(1,0,0)), 'F': ((0,-1,0),(1,0,0)), 'B': ((0,-1,0),(-1,0,0)), 'R': ((0,-1,0),(0,0,-1)), 'L': ((0,-1,0),(0,0,1))}
for f, n in faces.items():
    down, right = map(np.array, view[f]); g = [['?']*3 for _ in range(3)]
    for p, nn, c in st:
        if tuple(nn) == n:
            g[int(np.dot(p, down))+1][int(np.dot(p, right))+1] = c
    print(f, ' '.join(''.join(r) for r in g))
