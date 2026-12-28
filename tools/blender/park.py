"""Drift park pieces: grandstand, floodlight, judges' tower, barrier, clipping marker, gantry, container, tyres.
blender -b --factory-startup -P tools/blender/park.py -- models/park.js [preview folder]"""
import os, sys, random; sys.path.insert(0, os.path.dirname(__file__)); from kit import *
reset(); A = sys.argv[sys.argv.index('--') + 1:]; R = random.Random(4)
conc = mat('conc', '#b9b1a4', .9); steel = mat('steel', '#7d868a', .45, .7); dark = mat('dark', '#1d2427', .7); hot = mat('hot', '#ff3d6e', .5); white = mat('white', '#f4efe4', .5); teal = mat('teal', '#1f8a8c', .5); gold = mat('gold', '#f7c948', .5); blue = mat('blue', '#3f5fa8', .6); lamp = mat('lamp', '#fff1cf', .2, 0, 2.2); glass = mat('glass', '#12222a', .08, .4); rubber = mat('rubber', '#1b1c1d', .95); skin = mat('skin', '#c08a64', .8); skin2 = mat('skin2', '#7d5138', .8); wood = mat('wood', '#8d6a48', .85)
def person(x, y, z, sit, face=0):
    """A small, low-detail spectator. Facing +Y."""
    c = R.choice([hot, teal, gold, white, blue, dark, hot, white]); s = R.choice([skin, skin, skin2]); o = []; up = R.random() < .22; h = 0 if sit else .42
    o.append(box('t', (.36, .22, .52), (x, y, z + .30 + h), c, (0, R.uniform(-.08, .08), 0), 0)); o.append(cyl('h', .105, .22, (x, y + .02, z + .69 + h), s, n=7)); o.append(box('hr', (.21, .22, .08), (x, y - .01, z + .80 + h), R.choice([dark, wood, gold, hot]), bev=0))
    if sit: o.append(box('l', (.34, .42, .14), (x, y + .22, z + .06), R.choice([dark, blue]), bev=0)); o.append(box('s', (.32, .13, .40), (x, y + .42, z - .16), dark, bev=0))
    else: o.append(box('l', (.30, .18, .5), (x, y, z + .22), R.choice([dark, blue]), bev=0))
    for a in (-1, 1): o.append(box('a', (.09, .10, .46), (x + a * .23, y + (.02 if up else .10), z + (.78 if up else .30) + h), c, (0 if up else .5, a * (.25 if up else 0), 0), 0))
    return o
stand = []; W = 26; N = 9
for i in range(N):
    y, z = -i * .85, .9 + i * .48; stand.append(box('deck', (W, .85, .10), (0, y, z), conc, bev=0)); stand.append(box('riser', (W, .05, .42), (0, y + .42, z - .22), conc, bev=0)); stand.append(box('bench', (W - .4, .32, .06), (0, y - .10, z + .44), [teal, white, hot][i // 3], bev=0))
    for k in range(int(W / .62)):
        x = -W / 2 + .5 + k * .62
        if abs(abs(x) - 4.4) < .5 or R.random() < .30: continue
        stand += person(x + R.uniform(-.08, .08), y - .12, z + .47, R.random() < .8)
for x in [-W / 2 + .2 + i * (W - .4) / 6 for i in range(7)]:
    stand.append(tube('leg', [(x, .3, 0), (x, .3, .9)], .07, steel, 6)); stand.append(tube('back', [(x, -N * .85, 0), (x, -N * .85, 9.4)], .10, steel, 8)); stand.append(tube('rake', [(x, .3, .7), (x, -N * .85, 4.9)], .07, steel, 6)); stand.append(tube('truss', [(x, -N * .85, 9.4), (x, .4, 8.5)], .08, steel, 6)); stand.append(tube('tr2', [(x, -N * .85, 7.2), (x, -3.2, 8.75)], .05, steel, 6))
stand.append(box('roof', (W + 1, 8.6, .12), (0, -3.7, 9.05), white, (-.115, 0, 0), .02)); stand.append(box('fascia', (W + 1, .10, .75), (0, .62, 8.45), hot, bev=.02)); stand.append(box('rail', (W, .05, .06), (0, .62, 1.95), steel, bev=0)); [stand.append(box('post', (.05, .05, 1.1), (-W / 2 + i * W / 13, .62, 1.4), steel, bev=0)) for i in range(14)]; stand.append(box('kick', (W, .06, .7), (0, .60, 1.15), white, bev=0))
light = [tube('mast', [(0, 0, 0), (0, 0, 19)], lambda t: .24 - .11 * t, steel, 12), box('foot', (1.1, 1.1, .5), (0, 0, .25), conc, bev=.04), box('head', (3.6, .2, 2.1), (0, .1, 19.6), dark, (-.35, 0, 0), .03)]
for i in range(4):
    for j in range(3): light.append(cyl('lamp', .34, .16, (-1.3 + i * .87, .26 - (j - 1) * .22 * 0 + (1 - j) * -.23, 19.6 + (j - 1) * .62), lamp, (math.pi / 2 - .35, 0, 0), 14))
for i in range(16): light.append(box('rung', (.42, .03, .03), (0, -.26, 1.5 + i), steel, bev=0))
tower = [box('t', (.22, .22, 5.2), (x, y, 2.6), steel, bev=.01) for x in (-2.2, 2.2) for y in (-1.7, 1.7)] + [box('floor', (5, 4, .2), (0, 0, 5.2), conc, bev=.02), box('base', (5, .12, 1.0), (0, 1.95, 5.8), hot, bev=.01), box('baseb', (5, .12, 1.0), (0, -1.95, 5.8), white, bev=.01), box('bl', (.12, 4, 1.0), (-2.45, 0, 5.8), white, bev=.01), box('br', (.12, 4, 1.0), (2.45, 0, 5.8), white, bev=.01), box('win', (4.8, 3.8, 1.25), (0, 0, 6.9), glass, bev=.02), box('roof', (5.9, 5.0, .22), (0, .2, 7.65), dark, bev=.04), box('sign', (3.6, .1, .7), (0, 2.5, 8.15), gold, bev=.02)]
for s in (-1, 1): tower += [tube('x', [(s * 2.2, -1.7, .3), (s * 2.2, 1.7, 4.9)], .05, steel, 6), tube('x', [(s * 2.2, 1.7, .3), (s * 2.2, -1.7, 4.9)], .05, steel, 6)]
for i in range(14): tower.append(box('step', (1.0, .3, .05), (3.1, 2.2 - i * .30, .37 * (i + 1)), steel, bev=0))
for i in range(3): tower += person(-1.3 + i * 1.3, 1.2, 5.45, False)
P = [(-.30, 0), (.30, 0), (.30, .10), (.13, .32), (.10, .95), (-.10, .95), (-.13, .32), (-.30, .10)]; V = [(x, y, z) for x in (-1.96, 1.96) for y, z in P]
bar = bevel(obj('bar', V, [tuple(range(8)), tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)], conc, False), .02, 2)
barrier = [bar] + [box('stripe', (.62, .005, .26), (-1.3 + i * 1.3, s * .118, .74), hot if i % 2 else white, (s * .048, 0, 0), 0) for i in range(3) for s in (-1, 1)]
clip = [cyl('b', .26, .06, (0, 0, .03), rubber, n=14), box('p', (.42, .05, 1.35), (0, 0, .75), hot, bev=.02), box('w1', (.43, .055, .2), (0, 0, 1.1), white, bev=0), box('w2', (.43, .055, .2), (0, 0, .6), white, bev=0)]
cone = [box('b', (.40, .40, .04), (0, 0, .02), rubber, bev=.01), cyl('c', .14, .52, (0, 0, .30), hot, n=14, r2=.03), cyl('w', .105, .12, (0, 0, .34), white, n=14, r2=.079)]
gantry = [tube(f'g{i}', [(-9 + a, b, c) for a, b, c in p], .06, steel, 6) for i, p in enumerate([[(0, y, 0), (0, y, 7.3), (18, y, 7.3), (18, y, 0)] for y in (-.35, .35)] + [[(0, y, 6.3), (18, y, 6.3)] for y in (-.35, .35)])]
for i in range(18): gantry += [tube('d', [(-9 + i, .35, 6.3 if i % 2 else 7.3), (-8 + i, .35, 7.3 if i % 2 else 6.3)], .035, steel, 5), tube('d', [(-9 + i, -.35, 7.3 if i % 2 else 6.3), (-8 + i, -.35, 6.3 if i % 2 else 7.3)], .035, steel, 5)]
gantry += [box('ban', (12, .06, 1.5), (0, s * .46, 6.8), hot, bev=.01) for s in (-1, 1)] + [box('chk', (.5, .07, .5), (-5.75 + i * .5, s * .47, 6.3 + (i % 2) * .5), white, bev=0) for i in range(24) for s in (-1, 1)] + [box('ft', (.7, 1.3, .5), (x, 0, .25), conc, bev=.03) for x in (-9, 9)]
for i in range(5): gantry.append(cyl('l', .17, .12, (-1.6 + i * .8, -.55, 5.85), lamp, (math.pi / 2, 0, 0), 14))
box_ = [box('c', (6.06, 2.44, 2.59), (0, 0, 1.3), teal, bev=.02)] + [box('r', (.10, 2.5, 2.3), (-2.85 + i * .30, 0, 1.3), teal, bev=.02, seg=1) for i in range(20)] + [box('e', (.12, 2.52, 2.62), (x, 0, 1.31), dark, bev=.01) for x in (-3.0, 3.0)] + [box('br', (.03, .04, 2.3), (3.07, y, 1.3), steel, bev=0) for y in (-.7, -.25, .25, .7)]
tyres = [lathe('t', [(.17, z - .11), (.30, z - .11), (.34, z - .06), (.34, z + .06), (.30, z + .11), (.17, z + .11), (.17, z - .11)], hot if k == 2 else rubber if k % 2 else white, 14, 'Z') for k, z in enumerate((.11, .33, .55, .77))]
G = dict(stand=stand, light=light, tower=tower, barrier=barrier, clip=clip, cone=cone, gantry=gantry, container=box_, tyres=tyres)
export(A[0], 'park', {k: (v, (0, 0, 0)) for k, v in G.items()}); print({k: sum(map(tris, v)) for k, v in G.items()})
if len(A) > 1:
    for k, x, y in (('light', 17, -2), ('tower', -19, -1), ('gantry', 0, 14), ('container', 17, 7), ('barrier', 6, 7), ('clip', 2, 7), ('cone', 0, 7), ('tyres', -2, 7)):
        for o in G[k]: o.matrix_world = Matrix.Translation((x, y, 0)) @ o.matrix_basis
    obj('g', [(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [(0, 1, 2, 3)], mat('ground', '#b98d63', .9)); render(A[1] + '/park1.png', (9, 30, 6), (-1, 0, 4.5), 30); render(A[1] + '/park2.png', (3, 12.5, 2.6), (1, -3, 2.6), 28)
