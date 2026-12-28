"""Mountain roadside: boulders, spectators, marshal, parked truck, fence, bend sign, hay bale.
blender -b --factory-startup -P tools/blender/mountain.py -- models/mountain.js [preview folder]"""
import os, sys, random; sys.path.insert(0, os.path.dirname(__file__)); from kit import *
from mathutils import noise
reset(); A = sys.argv[sys.argv.index('--') + 1:]; R = random.Random(11)
rock = mat('rock', '#8d7768', .95); basalt = mat('basalt', '#5d5650', .95); wood = mat('wood', '#7c6a56', .95); wire = mat('wire', '#8a8f90', .5, .6); dark = mat('dark', '#1d2427', .7); hot = mat('hot', '#ff3d6e', .6); white = mat('white', '#efe9dc', .5); teal = mat('teal', '#1f8a8c', .7); gold = mat('gold', '#f0b93a', .6); blue = mat('blue', '#3f5fa8', .7); denim = mat('denim', '#39506b', .9); plaid = mat('plaid', '#9c3b32', .85); skin = mat('skin', '#c98f6b', .7); skin2 = mat('skin2', '#8a5a3e', .7); hiviz = mat('hiviz', '#d8f03a', .5, glow=.12); orange = mat('orange', '#ff7a1f', .5); paint = mat('paint', '#6d7f86', .32, .35, tint=True); glass = mat('glass', '#10181b', .08, .2); chrome = mat('chrome', '#c9ced0', .2, .9); rubber = mat('rubber', '#17191a', .9); lamp = mat('lamp', '#fff3d6', .2, glow=.6); red = mat('red', '#c62a2a', .3, glow=.2); straw = mat('straw', '#cfae62', .95); twine = mat('twine', '#e07b39', .8)
def boulder(name, seed, size, m, sub=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); R2 = random.Random(seed)
    cuts = [(Vector((R2.uniform(-1, 1), R2.uniform(-1, 1), R2.uniform(-.5, 1))).normalized(), R2.uniform(.55, .85)) for _ in range(9)]
    for v in bm.verts:
        p = v.co.copy()
        for n, d in cuts:
            e = p.dot(n) - d
            if e > 0: p -= n * e * .92 # flat broken faces
        p *= 1 + .10 * noise.noise(p * 2.3 + Vector((seed, 0, 0))) + .05 * noise.noise(p * 6 + Vector((0, seed, 0))); v.co = Vector((p.x * size[0], p.y * size[1], p.z * size[2]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(24); return apply(o)
def limb(a, b, r, m, n=6): return tube('l', [a, tuple((Vector(a) + Vector(b)) / 2 + Vector((0, .015, 0))), b], lambda t: r * (1 - .25 * t), m, n)
def person(x, y, a, top, legs, sk, pose='stand', hat=None, vest=False):
    """Standing adult facing +Y after turning by a. About 1.75 m."""
    o = []; h = R.uniform(.95, 1.05); P = lambda u, v, z: (x + (u * math.cos(a) - v * math.sin(a)) * h, y + (u * math.sin(a) + v * math.cos(a)) * h, z * h)
    for s in (-1, 1): o += [limb(P(s * .09, 0, .88), P(s * .12, .02, .07), .085, legs), box('shoe', (.10, .26, .09), P(s * .12, .06, .045), dark, (0, 0, a), .02, 1)]
    prof = [(.0, .82), (.15, .84), (.17, .95), (.165, 1.15), (.20, 1.36), (.15, 1.47), (.06, 1.50), (.0, 1.5)]
    t = lathe('torso', prof, hiviz if vest else top, 10, 'Z'); t.scale = (h, h * .68, h); t.rotation_euler = (0, 0, a); t.location = (x, y, 0); o.append(t)
    if vest:
        b = lathe('band', [(.172, 1.0), (.176, 1.0), (.176, 1.07), (.172, 1.07)], white, 10, 'Z'); b.scale = (h, h * .7, h); b.rotation_euler = (0, 0, a); b.location = (x, y, 0); o.append(b)
    for s in (-1, 1):
        S = P(s * .2, 0, 1.40)
        if pose == 'cheer' or pose == 'phone' and s > 0 or pose == 'stop' and s > 0:
            E = P(s * .27, .20 if pose != 'cheer' else .05, 1.42 if pose == 'phone' else 1.55); Hn = P(s * (.12 if pose == 'phone' else .2), .38 if pose == 'phone' else .1, 1.60 if pose == 'phone' else 1.88)
        elif pose == 'fold': E = P(s * .27, .08, 1.17); Hn = P(-s * .08, .22, 1.22)
        else: E = P(s * .27, -.03, 1.13); Hn = P(s * .24, .09, .88)
        o += [limb(S, E, .052, top), limb(E, Hn, .042, sk if top in (white, gold, teal, hot) else top)]; o.append(boulderless(Hn, sk))
        if pose == 'phone' and s > 0: o.append(box('phone', (.08, .012, .15), P(.12, .43, 1.63), dark, (0, 0, a), .004, 1))
        if pose == 'stop' and s > 0: o += [cyl('stick', .012, .7, P(.2, .1, 2.08), wood, n=6), box('flag', (.55, .02, .40), P(.48, .1, 2.24), orange, (0, 0, a), 0)]
    o.append(cyl('neck', .05, .12, P(0, 0, 1.52), sk, n=8)); H = lathe('head', [(0, -.13), (.06, -.12), (.092, -.04), (.10, .03), (.08, .10), (.04, .125), (0, .13)], sk, 10, 'Z'); H.location = P(0, .01, 1.66); H.scale = (h, h * 1.1, h); o.append(H)
    c = hat or R.choice([dark, wood, straw, dark]); K = lathe('hair', [(.104, .015), (.108, .05), (.086, .115), (.04, .14), (0, .145)], c, 10, 'Z'); K.location = P(0, -.005, 1.66); K.scale = (h, h * 1.12, h); o.append(K)
    if hat: o.append(box('peak', (.15, .13, .015), P(0, .16, 1.69), hat, (0, 0, a), .004, 1))
    return o
def boulderless(p, m): return cyl('hand', .045, .09, p, m, n=6, bev=.012)
def group(n, w):
    o = []
    for i in range(n):
        x = -w / 2 + w * (i + .5) / n + R.uniform(-.14, .14); o += person(x, R.uniform(-.5, .3) - (i % 2) * .55, R.uniform(-.3, .3), R.choice([hot, teal, white, gold, blue, plaid, dark, denim]), R.choice([denim, dark, denim, wood]), R.choice([skin, skin, skin2]), R.choice(['stand', 'phone', 'cheer', 'fold', 'phone', 'stand']), R.choice([None, None, hot, dark, teal, gold]))
    return o
crowdA = group(6, 5.2); crowdB = group(5, 4.0)
marshal = person(0, 0, 0, orange, dark, skin, 'stop', orange, True)
# crew-cab pickup
def shell(name, rows, m): # rows: (y, half width, z low, z high)
    v = []; f = []
    for y, w, a, b in rows: v += [(-w, y, a), (w, y, a), (w, y, b), (-w, y, b)]
    for i in range(len(rows) - 1): k = i * 4; f += [(k + j, k + (j + 1) % 4, k + 4 + (j + 1) % 4, k + 4 + j) for j in range(4)]
    return bevel(obj(name, v, f + [(0, 1, 2, 3), tuple(range(len(v) - 4, len(v)))], m, False), .05, 3)
T = [shell('nose', [(2.85, .90, .62, 1.02), (2.75, .97, .52, 1.14), (1.35, .99, .50, 1.22), (1.2, .99, .50, 1.22)], paint), shell('cab', [(1.22, .99, .50, 1.20), (-1.05, .99, .50, 1.20)], paint), shell('glass', [(1.12, .86, 1.16, 1.2), (.45, .80, 1.16, 1.80), (-.85, .80, 1.16, 1.80), (-1.02, .84, 1.16, 1.24)], glass), shell('roof', [(.52, .77, 1.77, 1.80), (.35, .80, 1.78, 1.86), (-.80, .80, 1.78, 1.86), (-.90, .78, 1.77, 1.80)], paint)]
for s in (-1, 1):
    for a, b in (((s * .92, 1.18, 1.18), (s * .79, .46, 1.82)), ((s * .87, -.22, 1.18), (s * .80, -.20, 1.82)), ((s * .90, -1.02, 1.18), (s * .79, -.84, 1.82))): T.append(tube('pillar', [a, b], .035, paint, 6))
    T += [box('bed', (.09, 1.85, .68), (s * .95, -2.0, .86), paint, bev=.03), box('step', (.10, 2.1, .06), (s * 1.0, .1, .42), dark, bev=.01), box('mirror', (.16, .10, .20), (s * 1.12, 1.0, 1.28), dark, bev=.03), box('hl', (.34, .06, .18), (s * .70, 2.84, .93), lamp, bev=.02), box('tl', (.12, .05, .34), (s * .92, -2.94, .98), red, bev=.015)]
    for y in (1.85, -1.95):
        w = lathe('tyre', [(.21, -.13), (.36, -.135), (.40, -.10), (.41, 0), (.40, .10), (.36, .135), (.21, .13)], rubber, 24); w.location = (s * .86, y, .41); r = lathe('rim', [(0, .06), (.05, .07), (.08, .03), (.19, .05), (.22, .11), (.22, -.10)], chrome, 16); r.location = (s * .88, y, .41); r.rotation_euler = (0, 0, 0 if s > 0 else math.pi); T += [w, r, box('arch', (.05, 1.06, .06), (s * .995, y, .92), dark, bev=.02)]
T += [box('floor', (1.82, 1.85, .10), (0, -2.0, .62), dark, bev=.01), box('gate', (1.86, .08, .62), (0, -2.90, .88), paint, bev=.03), box('bump', (1.95, .18, .20), (0, 2.90, .56), chrome, bev=.05), box('bumpr', (1.9, .16, .18), (0, -3.0, .52), chrome, bev=.05), box('grille', (1.02, .06, .30), (0, 2.85, .88), dark, bev=.03), box('chassis', (1.2, 4.6, .16), (0, -.1, .46), dark, bev=.02)]
fence = [cyl('post', .07, 1.5, (x, 0, .62), wood, (R.uniform(-.05, .05), R.uniform(-.05, .05), 0), 8, bev=.01) for x in (0, 3)] + [tube('w', [(0, .07, z), (1.5, .07, z - .05), (3, .07, z), (4.5, .07, z - .05), (6, .07, z)], .012, wire, 4) for z in (.45, .8, 1.15)]
sign = [box('post', (.09, .06, 1.9), (0, 0, .9), wood, bev=.01), box('plate', (.62, .02, .78), (0, .045, 1.65), gold, bev=.006), box('c1', (.36, .012, .10), (.03, .062, 1.76), dark, (0, .72, 0), 0), box('c2', (.36, .012, .10), (.03, .062, 1.54), dark, (0, -.72, 0), 0)]
bale = [box('b', (1.15, .5, .46), (0, 0, .23), straw, bev=.05, seg=2)] + [box('t', (.03, .515, .475), (x, 0, .23), twine, bev=0) for x in (-.28, .28)]
G = dict(rockA=[boulder('a', 1, (1, .8, .7), rock)], rockB=[boulder('b', 5, (.9, 1.1, .85), rock)], rockC=[boulder('c', 9, (1.1, .9, .6), basalt)], crowdA=crowdA, crowdB=crowdB, marshal=marshal, truck=T, fence=fence, sign=sign, bale=bale)
export(A[0], 'mountain', {k: (v, (0, 0, 0)) for k, v in G.items()}); print({k: sum(map(tris, v)) for k, v in G.items()})
if len(A) > 1:
    pos = dict(rockA=(-7, 3), rockB=(-4.5, 3.4), rockC=(-2, 3), crowdA=(-4, 0), crowdB=(1.2, 0), marshal=(4.2, 0), truck=(7.5, 1), fence=(-1, 5), sign=(5.4, 0), bale=(3.6, 2.4))
    for k, v in G.items():
        for o in v: o.location.x += pos[k][0]; o.location.y += pos[k][1]
    g = obj('g', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], straw); render(os.path.join(A[1], 'mountain.png'), (2, 13, 3.4), (.5, 0, .9), 34, (1300, 640))
