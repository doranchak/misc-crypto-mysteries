"""Letter-by-letter transcription of u/JustaBitBrit's Old Andean prayer song
(r/codes 18oia8u, 2023-12-22).

Coordinates are pixels in img/prayer-song.png (1169 x 858).

Two kinds of frame:
  col   : an upright word; a/b are y values (top -> bottom), bar at x.
  spoke : a word on one of the 8 spokes around the circle. The spoke at
          angle k*45 deg (clockwise from straight up) is the same upright word
          rotated by that angle, so it is read from its OUTER end inward.
          a/b are distances r from the circle centre (a = outer, b = inner);
          dx is the bar's sideways offset in the upright frame.

Each letter: (letter, form, a, b).  form = init | med | med2 | med3 | fin | iso
"""
import math

CENTER = (580.0, 455.0)   # Hough-circle centre of the central ring

WORDS = [
    # ---- left column: title 1 -------------------------------------------
    dict(id='hymn', text='HYMN', group='left', frame=dict(type='col', x=164),
         letters=[('H', 'init', 60, 112), ('Y', 'med', 112, 163), ('M', 'med', 163, 222),
                  ('N', 'fin', 222, 287)]),
    dict(id='of1', text='OF', group='left', compact=True, frame=dict(type='col', x=164),
         letters=[('O', 'init', 280, 312), ('F', 'fin', 312, 348)]),
    dict(id='penance', text='PENANCE', group='left', frame=dict(type='col', x=164),
         letters=[('P', 'init', 360, 414), ('E', 'med', 414, 448), ('N', 'med', 448, 506),
                  ('A', 'med', 506, 543), ('N', 'med', 543, 588), ('C', 'med', 588, 662),
                  ('E', 'fin', 662, 742)]),
    # ---- right column: title 2 ------------------------------------------
    dict(id='song', text='SONG', group='right', frame=dict(type='col', x=1050),
         letters=[('S', 'init', 35, 110), ('O', 'med', 110, 160), ('N', 'med', 160, 212),
                  ('G', 'fin', 212, 283)]),
    dict(id='of2', text='OF', group='right', compact=True, frame=dict(type='col', x=1050),
         letters=[('O', 'init', 283, 314), ('F', 'fin', 314, 348)]),
    dict(id='sorrow', text='SORROW', group='right', frame=dict(type='col', x=1050),
         letters=[('S', 'init', 350, 400), ('O', 'med', 400, 456), ('R', 'med', 456, 535),
                  ('R', 'med2', 535, 627), ('O', 'med', 627, 717), ('W', 'fin', 717, 797)]),
    # ---- spokes: orthogonal sentence (N, E, S, W) ------------------------
    dict(id='i', text='I', group='orth', compact=True, spoke=0, frame=dict(type='spoke', k=0, dx=-2),
         letters=[('I', 'iso', 414, 384)]),
    dict(id='worship', text='WORSHIP', group='orth', spoke=0, frame=dict(type='spoke', k=0, dx=-2),
         letters=[('W', 'init', 372, 330), ('O', 'med', 330, 300), ('R', 'med', 300, 270),
                  ('S', 'med', 270, 227), ('H', 'med3', 227, 205), ('I', 'med', 205, 175),
                  ('P', 'fin', 175, 118)], stop=113),
    dict(id='we', text='WE', group='orth', compact=True, spoke=2, frame=dict(type='spoke', k=2, dx=-20),
         letters=[('W', 'init', 356, 318), ('E', 'fin', 318, 287)]),
    dict(id='pray', text='PRAY', group='orth', spoke=2, frame=dict(type='spoke', k=2, dx=-20),
         letters=[('P', 'init', 287, 245), ('R', 'med', 245, 182), ('A', 'med', 182, 153),
                  ('Y', 'fin', 153, 118)], stop=112),
    dict(id='all', text='ALL', group='orth', compact=True, spoke=4, frame=dict(type='spoke', k=4, dx=-1),
         letters=[('A', 'init', 332, 312), ('L', 'med', 312, 298), ('L', 'fin', 298, 280)]),
    dict(id='guilt', text='GUILT', group='orth', spoke=4, frame=dict(type='spoke', k=4, dx=-1),
         letters=[('G', 'init', 283, 243), ('U', 'med', 243, 226), ('I', 'med', 226, 202),
                  ('L', 'med', 202, 165), ('T', 'fin', 165, 120)], stop=117),
    dict(id='away', text='AWAY', group='orth', spoke=6, frame=dict(type='spoke', k=6, dx=3),
         letters=[('A', 'init', 300, 222), ('W', 'med', 222, 188), ('A', 'med', 188, 160),
                  ('Y', 'fin', 160, 120)], stop=118),
    # ---- spokes: diagonal sentence (NW, NE, SE, SW) ---------------------
    dict(id='the1', text='THE', group='diag', compact=True, spoke=7, frame=dict(type='spoke', k=7, dx=5),
         letters=[('T', 'init', 302, 289), ('H', 'med3', 289, 276), ('E', 'fin', 276, 262)]),
    dict(id='fire', text='FIRE', group='diag', spoke=7, frame=dict(type='spoke', k=7, dx=5),
         letters=[('F', 'init', 256, 236), ('I', 'med', 236, 217), ('R', 'med', 217, 172),
                  ('E', 'fin', 172, 108)]),
    dict(id='the2', text='THE', group='diag', compact=True, spoke=1, frame=dict(type='spoke', k=1, dx=6),
         letters=[('T', 'init', 350, 336), ('H', 'med3', 336, 322), ('E', 'fin', 322, 307)]),
    dict(id='flame', text='FLAME', group='diag', spoke=1, frame=dict(type='spoke', k=1, dx=6),
         letters=[('F', 'init', 300, 276), ('L', 'med', 276, 224), ('A', 'med', 224, 203),
                  ('M', 'med', 203, 170), ('E', 'fin', 170, 106)]),
    dict(id='of3', text='OF', group='diag', compact=True, spoke=3, frame=dict(type='spoke', k=3, dx=2),
         letters=[('O', 'init', 380, 356), ('F', 'fin', 356, 330)]),
    dict(id='faceless', text='FACELESS', group='diag', spoke=3, frame=dict(type='spoke', k=3, dx=2),
         letters=[('F', 'init', 325, 302), ('A', 'med', 302, 283), ('C', 'med', 283, 250),
                  ('E', 'med', 250, 233), ('L', 'med', 233, 192), ('E', 'med', 192, 176),
                  ('S', 'med', 176, 145), ('S', 'fin', 145, 98)]),
    dict(id='fame', text='FAME', group='diag', spoke=5, frame=dict(type='spoke', k=5, dx=17),
         letters=[('F', 'init', 252, 222), ('A', 'med', 222, 200), ('M', 'med', 200, 155),
                  ('E', 'fin', 155, 100)]),
]

HALF_LEFT, HALF_RIGHT = 62, 78   # box half-widths (left / right of the bar)


def to_img(frame, s, off):
    """Point at reading-coordinate s with sideways offset off (word frame: +off = word's right)."""
    if frame['type'] == 'col':
        return (frame['x'] + off, s)
    th = math.radians(45 * frame['k'])
    ux, uy = math.sin(th), -math.cos(th)      # outward along the spoke
    vx, vy = math.cos(th), math.sin(th)       # the upright word's right-hand side
    cx, cy = CENTER
    d = frame['dx'] + off
    return (cx + s * ux + d * vx, cy + s * uy + d * vy)


def letter_quad(frame, a, b, hl=HALF_LEFT, hr=HALF_RIGHT):
    return [to_img(frame, a, -hl), to_img(frame, a, hr), to_img(frame, b, hr), to_img(frame, b, -hl)]


def plaintext_lines():
    return {
        'left': 'HYMN OF PENANCE',
        'right': 'SONG OF SORROW',
        'orth': 'I WORSHIP. WE PRAY. ALL GUILT. AWAY.',
        'diag': 'THE FIRE, THE FLAME OF FACELESS FAME',
    }
