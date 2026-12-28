"""A 5 inch racing quad. blender -b --factory-startup -P tools/blender/quad.py -- models/quad.js [preview folder]"""
import os, sys; sys.path.insert(0, os.path.dirname(__file__)); from kit import *
reset(); A = sys.argv[sys.argv.index('--') + 1:]
cf = mat('carbon', '#1b1d1f', .38, .2); alu = mat('alu', '#ff3d6e', .3, .7, tint=True); steel = mat('steel', '#a9adb0', .3, .9); blk = mat('black', '#0d0e0f', .6); prop = mat('prop', '#ff3d6e', .25, 0, .15, .85, tint=True); board = mat('board', '#17372b', .6); bat = mat('battery', '#22262b', .5); lab = mat('label', '#f7c948', .5); lens = mat('lens', '#0a1420', .05, .5); gold = mat('gold', '#c9a24a', .35, .9); led = mat('led', '#39ffd0', .4, 0, 2.5); wire = mat('wire', '#c62828', .6); tpu = mat('tpu', '#ff3d6e', .85, tint=True)
B = []; M = .110 # motor offset each way: about 220 mm corner to corner x 0.7
def plate(name, pts, z, h, m, bev=.0008):
    n = len(pts); o = obj(name, [(x, y, z) for x, y in pts] + [(x, y, z + h) for x, y in pts], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, False); return bevel(o, bev, 1)
out = [(.018, .085), (.021, .05), (.024, .03), (.018, .0), (.024, -.03), (.021, -.05), (.018, -.085)]
B.append(plate('bottom', out + [(-x, y) for x, y in out[::-1]], .0, .003, cf)); top = [(.016, .088), (.019, .055), (.013, .02), (.013, -.03), (.019, -.055), (.016, -.09)]; B.append(plate('top', top + [(-x, y) for x, y in top[::-1]], .030, .0022, cf))
for sx in (-1, 1):
    for sy in (-1, 1):
        d = Vector((sx, sy, 0)).normalized(); p = Vector((-d.y, d.x, 0)); L = M * math.sqrt(2); a = [(.012, .011), (.05, .0075), (L - .025, .0065), (L - .014, .013), (L + .006, .0135), (L + .013, .007)]; q = [d * r + p * w for r, w in a] + [d * r - p * w for r, w in a[::-1]]; B.append(plate('arm', [(v.x, v.y) for v in q], .0032, .005, cf)); c = (sx * M, sy * M)
        B.append(cyl('mbase', .0125, .004, (*c, .0105), blk, n=24, bev=.0008)); B.append(cyl('stator', .0098, .009, (*c, .017), gold, n=18)); B.append(lathe('bell', [(.0128, .0145), (.0140, .0145), (.0140, .0245), (.0125, .0275), (.005, .029), (0, .029)], alu, 28, 'Z')); B[-1].location = (*c, 0); B.append(cyl('shaft', .0026, .014, (*c, .034), steel, n=10)); B.append(cyl('nut', .0045, .005, (*c, .0385), alu, n=6, bev=.0006))
        for i in range(6): t = i * math.tau / 6; B.append(box('slot', (.0022, .0065, .005), (c[0] + math.cos(t) * .0139, c[1] + math.sin(t) * .0139, .0195), blk, (0, 0, t), 0))
        B.append(tube('wires', [tuple(d * r + p * .001 + Vector((0, 0, z))) for r, z in ((L - .012, .0105), (L - .03, .0098), (.05, .0098), (.026, .013))], .0022, blk, 6)); B.append(box('ledbar', (.010, .003, .002), tuple(d * .075 + Vector((0, 0, .0093))), led, (0, 0, math.atan2(p.y, p.x)), 0))
        B.append(cyl('foot', .006, .006, (*c, .0005), tpu, n=12, bev=.0015)); B.append(cyl('stand', .0025, .027, (sx * .0145, sy * .075, .0165), alu, n=12)); B.append(cyl('stand2', .0025, .027, (sx * .0165, sy * .045, .0165), alu, n=12)); [B.append(cyl('bolt', .0026, .0018, (sx * .0145, sy * .075, z), steel, n=6)) for z in (.0330, -.0005)]
B += [box('esc', (.036, .040, .0022), (0, 0, .0085), board, bev=0), box('fc', (.034, .034, .0018), (0, 0, .0185), board, bev=0), box('cap', (.009, .016, .009), (0, -.052, .012), blk, bev=.003), box('vtx', (.026, .024, .005), (0, -.055, .021), blk, bev=.001)] + [box('chip', (.007, .007, .0013), (x, y, .0202), blk, bev=0) for x, y in ((.006, .007), (-.007, -.004), (.008, -.009))] + [box('fet', (.005, .004, .0012), (x * .0065, y * .0145, .0102), blk, bev=0) for x in (-2, -1, 1, 2) for y in (-1, 1)]
for s in (-1, 1): B.append(box('camplate', (.0022, .030, .026), (s * .0125, .088, .0165), cf, bev=.0006))
import mathutils; R = math.radians(28) # camera, tilted up like a racer's
B += [box('cam', (.021, .017, .021), (0, .086, .018), blk, (R, 0, 0), .002), cyl('lensb', .0085, .010, (0, .086 + math.cos(R) * .0125, .018 + math.sin(R) * .0125), blk, (R - math.pi / 2, 0, 0), 24, bev=.0008), cyl('lens', .0066, .0022, (0, .086 + math.cos(R) * .0182, .018 + math.sin(R) * .0182), lens, (R - math.pi / 2, 0, 0), 24, .0045)]
B += [box('pack', (.036, .076, .032), (0, -.006, .0495), bat, bev=.004, seg=3), box('lab', (.0364, .040, .018), (0, -.006, .0500), lab, bev=.0004), box('labt', (.022, .045, .0325), (0, -.006, .0496), lab, bev=.0004), box('strap', (.0385, .014, .0365), (0, .014, .0482), blk, bev=.003), box('strap2', (.0385, .014, .0365), (0, -.028, .0482), blk, bev=.003), box('pad', (.030, .070, .0016), (0, -.006, .0328), tpu, bev=.0004), box('xt', (.016, .018, .009), (.004, -.070, .040), lab, bev=.0015)]
B += [tube('r', [(.003 + x, -.044, .052), (.004 + x, -.062, .054), (.004 + x, -.074, .046), (.003 + x, -.066, .034), (x, -.050, .014)], .0021, m, 8) for x, m in ((-.004, wire), (.004, blk))]
B += [tube('ant', [(0, -.082, .026), (0, -.100, .034), (0, -.120, .058)], .0016, blk, 8), lathe('antcap', [(0, .0), (.007, .001), (.0085, .006), (.0085, .014), (.006, .019), (0, .020)], tpu, 20, 'Z'), box('antm', (.022, .012, .014), (0, -.086, .024), tpu, bev=.003)]; B[-2].location = (0, -.120, .055); B[-2].rotation_euler = (.6, 0, 0)
for s in (-1, 1): B.append(tube('rx', [(s * .010, -.084, .026), (s * .035, -.105, .044), (s * .050, -.118, .058)], .0011, blk, 6))
def blades(ccw): # three twisted blades, spinning about the hub
    P = [lathe('hub', [(.0032, -.003), (.0065, -.003), (.0068, .0025), (.0055, .004), (.0032, .004)], prop, 18, 'Z')]
    for b in range(3):
        V = []; F = []; n = 14; k = 8
        for i in range(n + 1):
            t = i / n; r = .0055 + t * .0585; ch = .0075 + .0085 * math.sin(math.pi * min(1, t * 1.05) ** .8) * (1 - .25 * t) - max(0, t - .85) * .03; pi_ = math.radians(38 - 24 * t) * (1 if ccw else -1); sw = .003 * math.sin(t * math.pi)
            for u, h in ((-.5, 0), (-.25, .0009), (.05, .0012), (.3, .0008), (.5, 0), (.3, -.0002), (0, .0001), (-.25, -.0001)): x = u * ch + sw * (1 if ccw else -1); V.append((r, x * math.cos(pi_) - h * math.sin(pi_), x * math.sin(pi_) + h * math.cos(pi_)))
        F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)] + [tuple(range(k)), tuple(range(n * k, n * k + k))]
        a = b * math.tau / 3; c, s = math.cos(a), math.sin(a); P.append(obj('blade', [(x * c - y * s, x * s + y * c, z) for x, y, z in V], F, prop))
    return P
pa, pb = blades(True), blades(False)
export(A[0], 'quad', {'body': (B, (0, 0, 0)), 'propA': (pa, (0, 0, 0)), 'propB': (pb, (0, 0, 0))})
if len(A) > 1:
    for i, (x, y) in enumerate(((M, M), (-M, M), (-M, -M), (M, -M))):
        for o in (pa, pb)[i % 2]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location = (x, y, .0325); c.rotation_euler = (0, 0, i)
    for o in pa + pb: bpy.data.objects.remove(o)
    render(A[1] + '/quad1.png', (.26, .40, .22), (0, 0, .02), 50); render(A[1] + '/quad2.png', (-.30, -.38, .16), (0, 0, .025), 50)
