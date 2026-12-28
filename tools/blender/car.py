"""Three original drift cars, chosen by the file name: car (90s coupe), saloon (boxy four-door), muscle (fastback).
blender -b --factory-startup -P tools/blender/car.py -- models/car.js [preview folder]"""
import os, sys; sys.path.insert(0, os.path.dirname(__file__)); from kit import *
reset(); A = sys.argv[sys.argv.index('--') + 1:]
paint = mat('paint', '#ff3d6e', .28, .15, tint=True); trim = mat('trim', '#15181a', .55); glass = mat('glass', '#0b1216', .06, .4); rubber = mat('rubber', '#141516', .92); rim = mat('rim', '#d9d4c6', .3, .75); steel = mat('steel', '#8b9094', .35, .9); lamp = mat('lamp', '#fff3d6', .15, 0, 1.6); tail = mat('tail', '#ff2222', .25, 0, 1.5); amber = mat('amber', '#ff9a2b', .3, 0, .4); line = mat('line', '#0a0b0c', .9); white = mat('white', '#f2efe6', .4)
KEY = os.path.basename(A[0])[:-3]; SAL = KEY == 'saloon'; MUS = KEY == 'muscle'
SY = lambda f: [f(s) for s in (-1, 1)]
body = []
# lower body: cross-sections from the tail to the nose [y, half width, bottom, waist, shoulder, centre top]
ST = [(-2.20, .74, .36, .62, .84, .86), (-2.13, .83, .27, .62, .90, .92), (-1.9, .885, .22, .62, .935, .965), (-1.4, .905, .19, .60, .93, .965), (-.95, .885, .17, .58, .90, .95), (-.3, .87, .16, .56, .875, .93), (.35, .87, .16, .55, .855, .915), (.8, .88, .16, .55, .835, .90), (1.2, .895, .17, .55, .805, .865), (1.6, .89, .18, .53, .75, .80), (1.95, .855, .19, .47, .67, .71), (2.14, .78, .20, .42, .59, .625), (2.21, .66, .23, .40, .53, .56)]
if SAL: ST = [(-2.20, .80, .34, .64, .90, .915), (-2.14, .855, .27, .64, .945, .96), (-1.9, .875, .22, .63, .955, .985), (-1.4, .89, .19, .61, .95, .985), (-.95, .885, .17, .60, .935, .975), (-.3, .88, .16, .58, .915, .96), (.35, .88, .16, .57, .895, .945), (.8, .885, .16, .57, .88, .935), (1.2, .89, .17, .57, .86, .915), (1.6, .885, .18, .56, .83, .885), (1.95, .865, .19, .53, .79, .845), (2.14, .83, .20, .50, .75, .80), (2.21, .77, .23, .47, .70, .755)]
if MUS: ST = [(-2.22, .80, .36, .64, .88, .90), (-2.14, .88, .28, .64, .935, .95), (-1.9, .925, .22, .63, .96, .985), (-1.4, .945, .19, .61, .955, .985), (-.95, .915, .17, .59, .92, .965), (-.3, .885, .16, .57, .885, .94), (.35, .885, .16, .56, .87, .935), (.8, .895, .16, .56, .86, .93), (1.2, .91, .17, .56, .84, .915), (1.6, .905, .18, .55, .805, .88), (1.95, .885, .19, .52, .76, .83), (2.14, .86, .20, .49, .71, .77), (2.21, .80, .23, .45, .66, .71)]
HZ = .60 if SAL else .575 if MUS else .50; TZ = .79 if SAL else .77 if MUS else .765
sec = lambda y, w, b, m, s, t: [(0, y, b), (w * .7, y, b), (w * .95, y, b + .03), (w, y, (b + m) / 2), (w * 1.005, y, m), (w * .985, y, (m + s) / 2 + .02), (w * .95, y, s - .015), (w * .86, y, s + (t - s) * .3), (w * .5, y, t - .008), (0, y, t)]
def loft(name, rows, m):
    v = []; k = len(rows[0])
    for r in rows: v += r
    f = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k - 1)]
    f += [tuple(range(k)), tuple(range((len(rows) - 1) * k, len(rows) * k))]; o = obj(name, v, f, m)
    mm = o.modifiers.new('m', 'MIRROR'); mm.use_clip = True; mm.merge_threshold = .002; apply(o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(abs(q.co.x) < .001 for q in f.verts)], context='FACES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
shell = loft('shell', [sec(*s) for s in ST], paint); q = shell.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2; apply(shell)
for y in (-1.4, 1.4):
    for s in (-1, 1): cut(shell, cyl('w', .405, .5, (s * .86, y, .34), trim, (0, math.pi / 2, 0), 40))
for s in (-1, 1): cut(shell, box('duct', (.34, .3, .1), (s * .5, 2.17, .31), trim, bev=0))
cut(shell, box('mouth', (.62, .3, .15), (0, 2.18, .33), trim, bev=0))
for f in shell.data.polygons: f.use_smooth = True
shell.data.materials.clear(); shell.data.materials.append(paint); shell.data.materials.append(line)
for f in shell.data.polygons: # insides of the front openings are dark
    c = f.center; f.material_index = int(c.y > 1.9 and .26 <= c.z <= .41 and (abs(c.x) <= .311 or .329 <= abs(c.x) <= .671) and abs(f.normal.y) + abs(f.normal.z) + abs(f.normal.x) > 0 and ((f.normal.y > .98 and (KEY == 'car' or c.y < 2.08)) or f.normal.y < .2))
e = shell.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(32); apply(shell); body.append(shell)
bv = BVHTree.FromPolygons([v.co.copy() for v in shell.data.vertices], [p.vertices[:] for p in shell.data.polygons])
def on_side(s, y, z): h = bv.ray_cast(Vector((s * 1.6, y, z)), Vector((-s, 0, 0))); return h[0] + h[1] * .001 if h[0] else Vector((s * .88, y, z))
def on_top(x, y): h = bv.ray_cast(Vector((x, y, 2)), Vector((0, 0, -1))); return h[0] + Vector((0, 0, .001)) if h[0] else Vector((x, y, .8))
def on_front(x, z, s=1): h = bv.ray_cast(Vector((x, s * 4, z)), Vector((0, -s, 0))); return h[0]
def dens(p, n=8): return [tuple(a + (b - a) * i / n for a, b in zip(p[k], p[k + 1])) for k in range(len(p) - 1) for i in range(n)] + [p[-1]]
for s in (-1, 1): # shut lines
    if SAL:
        for q in ([(.72, .86), (.74, .55), (.68, .27), (-.18, .27), (-.20, .88)], [(-.20, .3), (-.24, .27), (-.80, .27), (-1.0, .62), (-.98, .90)]): body.append(tube('door', [on_side(s, *p) for p in dens(q)], .0045, line, 4))
        body.append(box('handle', (.03, .15, .035), on_side(s, -.86, .80), trim, bev=.01)); body.append(tube('rub', [on_side(s, y * .1, .53) for y in range(-9, 10)], .012, trim, 5))
    else: body.append(tube('door', [on_side(s, *p) for p in dens([(.62, .84), (.66, .55), (.60, .27), (-.55, .27), (-.72, .5), (-.70, .87)])], .0045, line, 4))
    body.append(tube('bonnet', [on_top(s * x, y) for x, y in dens([(.70, .82), (.72, 1.3), (.66, 1.85)])], .0045, line, 4)); body.append(tube('boot', [on_top(s * x, y) for x, y in dens([(.62, -1.42), (.66, -1.8), (.64, -2.06)])], .0045, line, 4))
    body.append(tube('bump', [on_side(s, *p) for p in dens([(1.83, .68), (1.84, .45), (1.82, .30)])], .0045, line, 4)); body.append(tube('bumpr', [on_side(s, *p) for p in dens([(-1.86, .72), (-1.86, .45), (-1.84, .30)])], .0045, line, 4))
    body.append(box('handle', (.03, .16, .035), on_side(s, -.42, .76), trim, bev=.01))
body.append(tube('bonnetf', [on_top(x, 1.86) for x in [-.66 + i * .066 for i in range(21)]], .0045, line, 4)); body.append(tube('bootf', [on_top(x, -2.06) for x in [-.64 + i * .064 for i in range(21)]], .0045, line, 4))
# cabin: dark glass with painted roof and pillars
G = [(-1.5, .66, .955, .60), (-1.02, .70, 1.17, .575), (-.62, .725, 1.285, .565), (-.2, .735, 1.315, .565), (.14, .735, 1.285, .56), (.5, .72, 1.10, .60), (.84, .68, .90, .62)]
if SAL: G = [(-1.72, .66, .99, .62), (-1.30, .70, 1.20, .60), (-.95, .73, 1.335, .59), (-.3, .745, 1.375, .59), (.10, .745, 1.36, .585), (.5, .73, 1.17, .61), (.88, .69, .95, .64)]
if MUS: G = [(-1.95, .62, .985, .56), (-1.45, .68, 1.12, .545), (-.95, .71, 1.235, .54), (-.5, .73, 1.30, .54), (-.1, .73, 1.30, .54), (.3, .715, 1.12, .575), (.66, .68, .94, .60)]
RZ, YF, YR, YB = (1.30, .12, -.98, -1.62) if SAL else (1.22, -.10, -.98, -1.80) if MUS else (1.235, .14, -.62, -1.38)
cab = loft('cab', [[(0, y, .86), (w, y, .86), ((w + t) / 2 + .02, y, .86 + (z - .86) * .55), (t, y, z - .035 * min(1, (z - .86) * 4)), (t * .86, y, z - .008), (0, y, z)] for y, w, z, t in G], glass); q = cab.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2; apply(cab); body.append(cab)
cb = BVHTree.FromPolygons([v.co.copy() for v in cab.data.vertices], [p.vertices[:] for p in cab.data.polygons])
def skin(name, inside, m, off): # a panel lifted off the glass wherever inside(co) holds
    vs = {}; V = []; F = []
    for p in cab.data.polygons:
        if inside(p.center):
            r = []
            for i in p.vertices:
                if i not in vs: c = cab.data.vertices[i]; vs[i] = len(V); V.append(tuple(c.co + c.normal * off))
                r.append(vs[i])
            F.append(r)
    o = obj(name, V, F, m); d = o.modifiers.new('d', 'SOLIDIFY'); d.thickness = .012; d.offset = -1; body.append(apply(o))
skin('roof', lambda c: c.z > RZ, paint, .008)
def pillar(a, b, r, m=paint):
    for s in (-1, 1):
        P = []
        for i in range(13):
            t = i / 12; p = Vector([a[k] + (b[k] - a[k]) * t for k in range(3)]); p.x *= s; h = cb.find_nearest(p); P.append(h[0] + h[1] * .004)
        body.append(tube('pil', P, r, m, 8))
for a, b in ((YF + .02, .03), (YR - .02, .03)): body.append(tube('hdr', [(lambda h: h[0] + h[1] * .004)(cb.find_nearest(Vector((x * .09, a, 1.4)))) for x in range(-6, 7)], b, paint, 8))
T_ = G[3][2] - .04; pillar((.68, YF + .60, .9), (.545, YF, T_), .026); pillar((.55, YR, T_), (.60, YB, .98), .07 if MUS else .045); pillar((.72, -.22 if SAL else -.52, .9), (.56, -.20 if SAL else -.45, T_ + .02), .022, trim); pillar((.545, YF, T_), (.55, YR, T_), .024)
# lights, bumpers, aero
for s in (-1, 1):
    for nm, x, w, h, m, o in (('hl', .53, .36, .105, trim, 0), ('hlg', .615, .145, .075, lamp, .012), ('hlg2', .45, .145, .075, lamp, .012)):
        p = on_front(x, HZ); a = (on_front(x + .05, HZ).y - on_front(x - .05, HZ).y) / .1; body.append(box(nm, (w, .07, h), (s * x, p.y - .018 + o, HZ), m, (.25, 0, s * math.atan(a)), .018, 3))
    body.append(box('ind', (.12, .04, .04), (s * .60, on_front(.6, .435).y - .008, .435), amber, (0, 0, -s * .2), .008)); body.append(box('tl', (.36, .05, .115), (s * .50, -2.195, TZ), trim, (0, 0, s * .06), .015)); body.append(box('tl1', (.20, .03, .085), (s * .555, -2.22, TZ), tail, (0, 0, s * .06), .012)); body.append(box('tl2', (.09, .03, .085), (s * .385, -2.226, TZ), amber, (0, 0, s * .06), .012))
    body.append(box('skirt', (.05, 1.92, .09), (s * .895, 0, .185), trim, bev=.015)); body.append(box('mir', (.17, .085, .10), (s * .93, .56, .955), paint, (0, 0, s * .15), .025, 3)); body.append(box('mirg', (.135, .01, .075), (s * .93, .515, .955), steel, (0, 0, s * .15), .004)); body.append(box('mira', (.12, .04, .03), (s * .82, .56, .92), trim, (0, s * -.25, 0), .008))
    body.append(box('canard', (.13, .2, .012), (s * .84, 2.0, .36), trim, (.25, 0, s * .25), .003)); 
    if not (SAL or MUS): body.append(box('wst', (.025, .20, .34), (s * .5, -1.98, 1.10), trim, (-.15, 0, 0), .005)); body.append(box('wend', (.016, .34, .16), (s * .82, -2.03, 1.27), trim, bev=.006))
    for y in (-1.4, 1.4): # bolt-on arches
        V = []; F = []; n = 20
        for i in range(n + 1):
            a = math.radians(-8 + 196 * i / n); c, z = math.cos(a), math.sin(a)
            for r, x in ((.402, .84), (.402, .955), (.425, .965), (.475, .935), (.50, .865)): V.append((s * x, y + c * r, .34 + z * r))
        for i in range(n):
            for j in range(4): F.append((i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j))
        o = obj('arch', V, F, paint); d = o.modifiers.new('d', 'SOLIDIFY'); d.thickness = .01; d.offset = 0; e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = .7; body.append(apply(o)); body.append(cyl('well', .40, .36, (s * .72, y, .345), line, (0, math.pi / 2, 0), 28))
        for i in range(5): a = math.radians(20 + 35 * i); body.append(cyl('bolt', .009, .012, (s * .952, y + math.cos(a) * .448, .34 + math.sin(a) * .448), steel, (0, math.pi / 2, 0), 8))
body.append(box('split', (1.62, .34, .018), (0, 2.0, .205), trim, bev=.005)); body.append(box('diff', (1.2, .34, .02), (0, -2.02, .315), trim, (-.28, 0, 0), .005)); [body.append(box('fin', (.012, .32, .11), (x, -2.03, .275), trim, (-.2, 0, 0), .003)) for x in (-.45, -.15, .15, .45)]
body.append(box('grille', (.60, .02, .13), (0, on_front(.0, .45).y - .09, .335), line, bev=.003)); [body.append(box('slat', (.6, .012, .008), (0, on_front(0, .45).y - .07, .285 + i * .025), steel, bev=0)) for i in range(5)]
body.append(box('ic', (.5, .05, .09), (0, on_front(0, .45).y - .10, .335), steel, bev=.01)); body.append(tube('tow', [(.36 + .035 * math.cos(a), 2.13, .235 + .035 * math.sin(a)) for a in [i * math.tau / 14 for i in range(14)]], .008, tail, 6, True))
V = []; nx = 12 # rear wing with a real aerofoil shape
foil = [(.17, 0), (.13, .022), (.03, .030), (-.09, .024), (-.17, .012), (-.17, .006), (-.05, -.004), (.08, -.012), (.15, -.010)]
for i in range(nx + 1): x = -.82 + 1.64 * i / nx; V += [(x, -2.03 + y, 1.27 + z - y * .16 + .02 * (1 - (x / .82) ** 2)) for y, z in foil]
k = len(foil); w = obj('wing', V, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(nx) for j in range(k)] + [tuple(range(k)), tuple(range(nx * k, nx * k + k))], trim)
if SAL or MUS: # a ducktail that follows the boot edge
    bpy.data.objects.remove(w); V = []; n = 16; L = .78 if SAL else .84
    for i in range(n + 1):
        x = -L + 2 * L * i / n; z0 = on_top(x, -1.95).z; h = (.10 if SAL else .13) * (1 - abs(x / L) ** 6 * .6); V += [(x, -1.84, z0 - .02), (x, -1.96, z0 + h * .35), (x, -2.17, z0 + h), (x, -2.185, z0 + h - .012), (x, -2.12, z0 - .03)]
    body.append(bevel(obj('duck', V, [(i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j) for i in range(n) for j in range(5)] + [tuple(range(5)), tuple(range(n * 5, n * 5 + 5))], trim if SAL else paint), .004, 1))
else: body.append(w)
if SAL or MUS: # a wide grille between the headlights
    y = on_front(0, HZ).y; w_ = .62 if SAL else .66; body.append(box('gr', (w_, .05, .10), (0, y - .012, HZ), line, bev=.012))
    [body.append(box('grs', (w_ - .04, .012, .008), (0, y + .012, HZ - .032 + i * .021), steel, bev=0)) for i in range(4)]; body.append(cyl('badge', .032, .012, (0, y + .02, HZ), steel, (math.pi / 2, 0, 0), 20))
if MUS:
    body.append(box('tbar', (.62, .03, .05), (0, -2.225, TZ), tail, bev=.01))
    V = []; F = [] # raised bonnet scoop and twin stripes laid over the bodywork
    body.append(box('scoop', (.44, .52, .07), (0, 1.22, on_top(0, 1.22).z + .012), paint, (-.075, 0, 0), .03, 3)); body.append(box('scoopm', (.36, .02, .04), (0, 1.485, on_top(0, 1.48).z + .022), line, bev=.004))
    for s in (-1, 1):
        for a, b in ((.86, 2.05), (-2.02, -1.99)):
            n = 14; V = []; [V.extend([tuple(on_top(s * x, a + (b - a) * i / n) + Vector((0, 0, .004))) for x in (.25, .42)]) for i in range(n + 1)]; body.append(obj('stripe', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], white))
for x in (.42, .52): body.append(lathe('ex', [(.034, -2.30), (.040, -2.30), (.040, -2.02), (.034, -2.02), (.034, -2.30)], steel, 20, 'X')); body[-1].rotation_euler = (0, 0, math.pi / 2); body[-1].location = (x, .06, .335)
body.append(box('plate', (.33, .012, .11), (0, -2.232, .60), white, bev=.004)); SAL or MUS or [body.append(box('vent', (.34, .10, .012), (0, y, on_top(0, y).z + .004), trim, (-.16, 0, 0), .004)) for y in (1.18, 1.32)]
body.append(box('wip', (.5, .012, .012), (.12, .80, .925), trim, (0, -.03, .12), 0)); SAL or MUS or body.append(tube('ant', [(.45, -1.30, 1.0), (.45, -1.45, 1.35)], .003, trim, 5))
# one wheel, centred on its hub, outer face towards +X
wh = [lathe('tyre', [(.235, -.125), (.30, -.135), (.332, -.118), (.34, -.09), (.34, -.055), (.333, -.053), (.333, -.045), (.34, -.043), (.34, .043), (.333, .045), (.333, .053), (.34, .055), (.34, .09), (.332, .118), (.30, .135), (.235, .125)], rubber, 40),
      lathe('barrel', [(.238, -.125), (.245, -.12), (.225, -.10), (.205, -.02), (.205, .06), (.235, .10), (.247, .126), (.238, .132), (.226, .118), (.19, .05), (.19, -.10), (.238, -.125)], rim, 40),
      lathe('disc', [(.05, -.012), (.165, -.012), (.165, .012), (.05, .012)], steel, 28), lathe('hub', [(0, .098), (.03, .098), (.038, .09), (.07, .075), (.07, -.02), (0, -.02)], rim, 20)]
for i in range(6):
    a = i * math.tau / 6
    for d in (-.10, .10):
        r0, r1 = .05, .222; p0 = Vector((.078, math.cos(a) * r0, math.sin(a) * r0)); p1 = Vector((.088, math.cos(a + d * 1.1) * r1, math.sin(a + d * 1.1) * r1)); mid = (p0 + p1) / 2; L = (p1 - p0).length; o = box('sp', (.026, .026, L), mid, rim, bev=.006); o.rotation_euler = (p1 - p0).to_track_quat('Z', 'X').to_euler(); wh.append(o)
for i in range(5): a = i * math.tau / 5; wh.append(cyl('nut', .008, .02, (.085, math.cos(a) * .045, math.sin(a) * .045), steel, (0, math.pi / 2, 0), 6))
wh.append(box('cal', (.05, .06, .13), (.01, -.13, .06), tail, (.4, 0, 0), .012))
export(A[0], KEY, {'body': (body, (0, 0, 0)), 'wheel': (wh, (0, 0, 0))} if KEY == 'car' else {'body': (body, (0, 0, 0))}); print('wheel', sum(map(tris, wh)))
if len(A) > 1:
    for x in (-.88, .88):
        for y in (-1.4, 1.4):
            if x > 0 and y > 0: continue
            for o in wh: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.matrix_world = Matrix.Translation((x, y, .34)) @ (Matrix.Rotation(math.pi, 4, 'Z') if x < 0 else Matrix()) @ o.matrix_basis
    for o in wh: o.matrix_world = Matrix.Translation((.88, 1.4, .34)) @ o.matrix_basis
    gp = mat('ground', '#4a4849', .9); obj('g', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], gp)
    render(A[1] + f'/{KEY}1.png', (3.6, 4.6, 1.7), (0, .1, .55)); render(A[1] + f'/{KEY}2.png', (-3.4, -4.8, 2.0), (0, -.1, .55))
