"""Shared helpers: build meshes in Blender, then save them as small script files the game can load without a server.
Blender axes here: X right, Y forward, Z up, in metres. The game uses X right, Y up, -Z forward."""
import bpy, bmesh, base64, json, math, struct, sys
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

MATS = {}
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
def mat(name, color, rough=.5, metal=0., glow=0., alpha=1., tint=False):
    """tint=True marks paint that takes the player's colour."""
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    c = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]; l = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    p.inputs['Base Color'].default_value = (*l, 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Emission Color'].default_value = (*l, 1); p.inputs['Emission Strength'].default_value = glow
    MATS[name] = dict(c=color, r=rough, m=metal, g=glow, a=alpha, t=tint); return m
def obj(name, verts, faces, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = smooth
    return o
def apply(o):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def bevel(o, w=.01, seg=2, ang=35):
    b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(ang); b.harden_normals = False
    for f in o.data.polygons: f.use_smooth = True
    n = o.modifiers.new('n', 'WEIGHTED_NORMAL'); n.keep_sharp = True; return apply(o)
def box(name, size, loc, m, rot=(0, 0, 0), bev=.008, seg=2):
    x, y, z = (s / 2 for s in size); v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = obj(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)
    if bev: bevel(o, bev, seg)
    o.location = loc; o.rotation_euler = rot; return o
def cyl(name, r, h, loc, m, rot=(0, 0, 0), n=24, r2=None, bev=0):
    r2 = r if r2 is None else r2; v = [(math.cos(i * math.tau / n) * R, math.sin(i * math.tau / n) * R, z) for R, z in ((r, -h / 2), (r2, h / 2)) for i in range(n)]
    o = obj(name, v, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m, False)
    bevel(o, bev or .0015, 1 if not bev else 2, 50); o.location = loc; o.rotation_euler = rot; return o
def lathe(name, prof, m, n=32, axis='X'):
    """Spin [(radius, along)] round an axis."""
    v = []; k = len(prof)
    for i in range(n):
        a = i * math.tau / n
        for r, x in prof: v.append((x, math.cos(a) * r, math.sin(a) * r) if axis == 'X' else (math.cos(a) * r, math.sin(a) * r, x))
    o = obj(name, v, [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n) for j in range(k - 1)], m)
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38); return apply(o)
def tube(name, pts, r, m, n=6, closed=False):
    pts = [Vector(p) for p in pts]; v = []; f = []; c = len(pts); up = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        a = pts[(i - 1) % c] if closed or i else p; b = pts[(i + 1) % c] if closed or i < c - 1 else p; t = (b - a).normalized(); s = t.cross(up if abs(t.z) < .95 else Vector((1, 0, 0))).normalized(); q = s.cross(t)
        rr = r(i / (c - 1)) if callable(r) else r
        v += [tuple(p + (s * math.cos(j * math.tau / n) + q * math.sin(j * math.tau / n)) * rr) for j in range(n)]
    for i in range(c if closed else c - 1):
        for j in range(n): f.append((i * n + j, i * n + (j + 1) % n, ((i + 1) % c) * n + (j + 1) % n, ((i + 1) % c) * n + j))
    if not closed: f += [tuple(range(n))[::-1], tuple(range((c - 1) * n, c * n))]
    return obj(name, v, f, m)
def cut(o, cutter):
    b = o.modifiers.new('c', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = cutter; b.solver = 'EXACT'; apply(o); bpy.data.objects.remove(cutter); return o
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)

def export(path, key, groups):
    """groups: {part name: [objects]}. Joined by material, 16-bit positions, 8-bit normals."""
    out = {}; total = 0; bpy.context.view_layer.update()
    for g, (objs, origin) in groups.items():
        by = {}
        for o in objs:
            me = o.data; me.calc_loop_triangles(); M = Matrix.Translation(-Vector(origin)) @ o.matrix_world; R = M.to_3x3().inverted().transposed(); cn = me.corner_normals; uv = me.uv_layers.active
            for t in me.loop_triangles:
                b = by.setdefault(me.materials[t.material_index].name, ({}, []))
                for l in t.loops:
                    p = M @ me.vertices[me.loops[l].vertex_index].co; n = (R @ cn[l].vector).normalized(); q = uv.data[l].uv if uv else (0, 0)
                    k = (round(p.x, 4), round(p.z, 4), round(-p.y, 4), round(n.x * 127), round(n.z * 127), round(-n.y * 127), round(q[0], 3), round(q[1], 3)); b[1].append(b[0].setdefault(k, len(b[0])))
        parts = []
        for m, (vs, ix) in by.items():
            V = list(vs); assert len(V) < 65536, (key, g, m, len(V)); S = max(abs(c) for v in V for c in v[:3]) / 32767 or 1; e = lambda b: base64.b64encode(b).decode(); total += len(ix) // 3
            d = dict(m=m, s=S, p=e(b''.join(struct.pack('<3h', *(round(c / S) for c in v[:3])) for v in V)), n=e(b''.join(struct.pack('<3b', *v[3:6]) for v in V)), i=e(struct.pack('<%dH' % len(ix), *ix)))
            if any(v[6] or v[7] for v in V): d['u'] = e(b''.join(struct.pack('<2H', *(max(0, min(65535, round(c * 65535))) for c in v[6:8])) for v in V))
            parts.append(d)
        out[g] = parts
    s = f"// Made in Blender by tools/blender. Rebuild it instead of editing this file.\n(window.HEADLAND_MODELS=window.HEADLAND_MODELS||{{}}).{key}=" + json.dumps(dict(mats={k: v for k, v in MATS.items()}, parts=out), separators=(',', ':')) + ';\n'
    open(path, 'w').write(s); print(f'{key}: {total} triangles, {len(s) // 1024} KB')

def render(path, eye, target, lens=50, size=(960, 600)):
    sc = bpy.context.scene
    if not sc.camera:
        for e, r in ((3.5, (.75, .1, .7)), (1.2, (1.0, -.3, -2.2))):
            l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.angle = .1; o = bpy.data.objects.new('s', l); o.rotation_euler = r; sc.collection.objects.link(o)
        w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
        c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; sc.render.engine = 'BLENDER_EEVEE'
    c = sc.camera; c.data.lens = lens; c.data.clip_start = .01; c.location = eye; c.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
