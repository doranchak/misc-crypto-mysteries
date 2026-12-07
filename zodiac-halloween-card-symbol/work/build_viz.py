"""Collect everything the page's visualizer and decoder need into data/viz.json."""
import json, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cassiopeia import procrustes, apply   # re-runs the Cassiopeia fit (prints its summary)
T = json.load(open('data/trace.json')); C = json.load(open('data/cassiopeia.json'))
K = json.load(open('data/keys.json')); X = json.load(open('data/chance_tests.json'))
env, card = T['envelope'], T['card']
Ve, Vc = np.array(env['vertices']), np.array(card['vertices'])
def line_x(a, b, c, d):
    """intersection of line ab with line cd"""
    a, b, c, d = map(np.array, (a, b, c, d)); r, s = b - a, d - c
    cr = lambda u, v: u[0] * v[1] - u[1] * v[0]
    t = cr(c - a, s) / cr(r, s); return a + t * r
def clip_tick(tr):
    tk = tr['tick']; V = np.array(tr['vertices'])
    start = line_x(tk[0], tk[1], V[2], V[3]); return [start.round(1).tolist(), tk[1]]
env_tick, card_tick = clip_tick(env), clip_tick(card)
e, Tc = procrustes(Vc, Ve)
card_in_env = dict(vertices=apply(Tc, Vc).round(1).tolist(), dots=apply(Tc, np.array(card['dots'])).round(1).tolist(),
                   tick=apply(Tc, np.array(card_tick)).round(1).tolist(), rms_over_size=round(float(e), 3))
c30 = np.cos(np.radians(30)); Z = np.array([[0, 0], [c30, .5], [2 * c30, 0], [3 * c30, .5], [4 * c30, 0]])
ez, Tz = procrustes(Z * [1, 1], Ve * [1, -1])
zig = (apply(Tz, Z) * [1, -1]).round(1).tolist()
viz = dict(envelope=dict(vertices=env['vertices'], dots=env['dots'], tick=env_tick, Z=env['Z'], hw=env['stroke_halfwidth'], size=env['size']),
           card_raw=dict(vertices=card['vertices'], dots=card['dots'], tick=card_tick, size=card['size']),
           card_in_env=card_in_env, zigzag120=dict(points=zig, rms_over_size=round(float(ez), 3)),
           cassiopeia=dict(W=C['copies']['envelope']['W_fitted'], stars=C['copies']['envelope']['stars_in_view'],
                           W_names=[s['name'] for s in C['W_stars']], order=C['copies']['envelope']['order'],
                           rms=C['copies']['envelope']['rms_over_size'], rms_card=C['copies']['card']['rms_over_size'],
                           dots=C['copies']['envelope']['dots'], dots_card=C['copies']['card']['dots'],
                           null_pct=C['copies']['envelope']['null_percentile'], null_pct_card=C['copies']['card']['null_percentile'],
                           rnd=C['copies']['envelope']['median_random_point_nearest'], ref=C['reference_shapes'], copies=C['card_vs_envelope']),
           measures={k: {kk: T[k][kk] for kk in ('segment_lengths_rel', 'segment_angles_deg', 'interior_angles_deg', 'tick_angle_deg', 'right_wing_angle_deg',
                                                 'tick_vs_wing_deg', 'tick_vs_stem_deg', 'depth_ratio', 'dots_in_V_frame')} for k in ('card', 'envelope')},
           keys=dict(z408=K['z408_full'], z340=K['z340_full']), chance=X)
json.dump(viz, open('data/viz.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('viz.json', os.path.getsize('data/viz.json'), 'bytes; card->envelope rms', card_in_env['rms_over_size'], 'zigzag rms', ez)
