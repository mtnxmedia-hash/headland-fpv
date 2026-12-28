"""A pine and a broadleaf tree made of branch cards. The needle and leaf pictures are drawn by the game.
blender -b --factory-startup -P tools/blender/trees.py -- models/trees.js"""
import os, sys, random; sys.path.insert(0, os.path.dirname(__file__)); from kit import *
reset(); A = sys.argv[sys.argv.index('--') + 1:]; random.seed(4)
bark = mat('bark', '#5e4433', .95); needle = mat('needle', '#ffffff', .95); leaf = mat('leaf', '#ffffff', .95)
def cards(name, quads, m, centre):
    """quads: (grid rows of points). Normals point out from the middle of the tree, which lights the crown softly."""
    V = []; F = []; UV = []
    for g in quads:
        k = len(V); r = len(g); c = len(g[0])
        for i, row in enumerate(g):
            for j, p in enumerate(row): V.append(tuple(p)); UV.append((j / (c - 1), i / (r - 1)))
        F += [(k + i * c + j, k + i * c + j + 1, k + (i + 1) * c + j + 1, k + (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); u = me.uv_layers.new()
    for l in me.loops: u.data[l.index].uv = UV[l.vertex_index]
    for f in me.polygons: f.use_smooth = True
    me.materials.append(m); me.normals_split_custom_set_from_vertices([centre(Vector(v)) for v in V]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
# pine, 7.6 m tall: whorls of drooping boughs, longest near the bottom
P = [tube('trunk', [(0, 0, -.4), (.02, 0, 2), (-.02, .02, 5), (0, 0, 7.4)], lambda t: .2 * (1 - t) + .02, bark, 6)]; Q = []; H = 7.6; lv = 12
for i in range(lv):
    t = i / (lv - 1); z = 1.25 + t * 5.7; R = (2.15 * (1 - t) ** .85 + .28) ; n = 7 if i < 7 else 5
    for b in range(n):
        a = (b + .5 * (i % 2) + random.uniform(-.18, .18)) * math.tau / n; r = R * random.uniform(.85, 1.12); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); w = r * .36 + .12; up = .16 - .1 * t
        row = lambda f, dz: [d * (r * f) + s * (w * x) + Vector((0, 0, z + dz - abs(x) * .16 * r)) for x in (-1, 0, 1)]
        Q.append([row(.04, 0), row(.55, up * r * .3 - .10 * r), row(1.02, -.30 * r)])
for a in (0, math.pi / 2): d = Vector((math.cos(a), math.sin(a), 0)); Q.append([[d * (.34 * x) + Vector((0, 0, z)) for x in (-1, 0, 1)] for z in (6.4, 7.0, 7.75)])
P.append(cards('boughs', Q, needle, lambda v: (Vector((v.x, v.y, 0)).normalized() * .8 + Vector((0, 0, .75))).normalized()))
# broadleaf: a forked trunk under clumps of leaves
O = [tube('trunk', [(0, 0, -.4), (.05, .02, 1), (0, .05, 2.2), (.1, 0, 3.4)], lambda t: .26 * (1 - t) + .09, bark, 7)]; L = []; C = [(Vector((0, 0, 4.7)), 1.65)]
for i in range(6):
    a = i * math.tau / 6 + .3; r = random.uniform(1.05, 1.4); z = random.uniform(3.5, 4.4); e = Vector((math.cos(a) * r, math.sin(a) * r, z)); O.append(tube('limb', [(.04, .03, 2.0 + i * .12), tuple(e * .5 + Vector((0, 0, 1.35))), tuple(e)], lambda t: .10 * (1 - t) + .02, bark, 5)); C.append((e, random.uniform(.95, 1.25)))
for c, r in C:
    for i in range(17 if r > 1.5 else 11):
        g = 2.399963 * i; z = 1 - 2 * (i + .5) / (17 if r > 1.5 else 11); d = Vector((math.cos(g) * math.sqrt(1 - z * z), math.sin(g) * math.sqrt(1 - z * z), z)); n = (d + Vector([random.uniform(-.5, .5) for _ in range(3)])).normalized(); s = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0))).normalized(); t = n.cross(s); w = r * random.uniform(.62, .82); m = c + d * r * .62
        L.append([[m + s * w * x + t * w * y for x in (-1, 1)] for y in (-1, 1)])
O.append(cards('leaves', L, leaf, lambda v: (v - Vector((0, 0, 3.6))).normalized()))
# aspen: a tall pale stem with a narrow crown of small leaf clumps
W = mat('white', '#ded9c8', .9); N = [tube('trunk', [(0, 0, -.4), (.05, .03, 2.4), (-.04, .04, 5), (.03, 0, 8.2)], lambda t: .13 * (1 - t) + .02, W, 6)]; K = []
for i in range(15):
    t = i / 14; a = i * 2.4; r = (.95 * math.sin(math.pi * (.16 + .8 * t)) + .05) * random.uniform(.75, 1.15); e = Vector((math.cos(a) * r, math.sin(a) * r, 2.7 + t * 5.7)); w = .95 - .45 * t
    if i % 2 == 0: N.append(tube('limb', [(0, 0, e.z - .7), tuple(e)], .025, W, 4))
    for j in range(6):
        g = 2.399963 * j + i; z = 1 - 2 * (j + .5) / 6; d = Vector((math.cos(g) * math.sqrt(1 - z * z), math.sin(g) * math.sqrt(1 - z * z), z)); n = (d + Vector([random.uniform(-.5, .5) for _ in range(3)])).normalized(); s = n.cross(Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0))).normalized(); q = n.cross(s); m = e + d * w * .45
        K.append([[m + s * w * .72 * x + q * w * .72 * y for x in (-1, 1)] for y in (-1, 1)])
N.append(cards('leaves', K, leaf, lambda v: (v - Vector((0, 0, 5.2))).normalized()))
export(A[0], 'trees', {'pine': (P, (0, 0, 0)), 'oak': (O, (0, 0, 0)), 'aspen': (N, (0, 0, 0))}); print('pine', sum(map(tris, P)), 'oak', sum(map(tris, O)), 'aspen', sum(map(tris, N)))
