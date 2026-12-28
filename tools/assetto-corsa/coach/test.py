"""Runs the Assetto Corsa app without Assetto Corsa: a strict stand-in for the game that fails on any call it does not know,
drives two cars round a made-up track, and draws every screen to a picture. Needs: pip install lupa pillow
Usage: python test.py <folder for pictures> [any word: test a map without a racing line]"""
import bisect, math, os, sys
import lupa.lua51 as lupa
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.join(HERE, 'HeadlandTandem'); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
L = lupa.LuaRuntime(unpack_returned_tuples=True)
F = {}
def font(bold, size):
    k = (bold, max(6, round(size)))
    if k not in F:
        for name in (['Arial Bold.ttf', 'arialbd.ttf', 'DejaVuSans-Bold.ttf'] if bold else ['Arial.ttf', 'arial.ttf', 'DejaVuSans.ttf']):
            for d in ('/System/Library/Fonts/Supplemental/', 'C:/Windows/Fonts/', '/usr/share/fonts/truetype/dejavu/', ''):
                try: F[k] = ImageFont.truetype(d + name, k[1]); break
                except OSError: pass
            if k in F: break
        else: F[k] = ImageFont.load_default()
    return F[k]
class Screen:
    def start(s, w, h, bg): s.img = Image.new('RGBA', (w, h), bg); s.clip = (0, 0, w, h); s.fonts = []; s.path = []; s.cut = []
    def lay(s, fn):
        top = Image.new('RGBA', s.img.size, (0, 0, 0, 0)); fn(ImageDraw.Draw(top)); c = tuple(int(v) for v in s.clip)
        if c[2] > c[0] and c[3] > c[1]: s.img.alpha_composite(top.crop(c), (max(0, c[0]), max(0, c[1])))
S = Screen()
rgba = lambda c: tuple(int(max(0, min(1, v)) * 255) for v in (c.r, c.g, c.b, c.mult))
P = lambda p: (p.x, p.y)
def rect(a, b, c): S.lay(lambda d: d.rectangle([P(a), P(b)], fill=rgba(c))) if b.x > a.x and b.y > a.y else None
def line(a, b, c, t): S.lay(lambda d: d.line([P(a), P(b)], fill=rgba(c), width=max(1, round(t))))
def circ(p, r, c, fill, t=1): S.lay(lambda d: d.ellipse([p.x - r, p.y - r, p.x + r, p.y + r], fill=rgba(c) if fill else None, outline=None if fill else rgba(c), width=round(t)))
def stroke(c, closed, t):
    q = S.path + (S.path[:1] if closed else []); S.path = []
    if len(q) > 1: S.lay(lambda d: d.line(q, fill=rgba(c), width=max(1, round(t)), joint='curve'))
def fill(c):
    q = S.path; S.path = []
    if len(q) > 2: S.lay(lambda d: d.polygon(q, fill=rgba(c)))
clipped = set()
def text(s, size, a, b, ha, va, wrap, c):
    f = font('Bold' in S.fonts[-1], size * .95); w = b.x - a.x; lines = [s]
    if wrap:
        lines, cur = [], ''
        for word in s.split(' '):
            if f.getlength((cur + ' ' + word).strip()) > w and cur: lines.append(cur); cur = word
            else: cur = (cur + ' ' + word).strip()
        lines.append(cur)
    lh = size * 1.3; tall = lh * len(lines)
    if max(f.getlength(q) for q in lines) > w + 1 or tall > b.y - a.y + size * .4: clipped.add(s)
    y = a.y if va == 0 else (a.y + b.y - tall) / 2
    for q in lines:
        x = a.x if ha == 0 else (a.x + b.x - f.getlength(q)) / 2 if ha == 1 else b.x - f.getlength(q)
        S.lay(lambda d: d.text((x, y + size * .1), q, font=f, fill=rgba(c))); y += lh
# a made-up track, stretched out so equal steps are equal distances
raw = [(110 * math.cos(a) + 40 * math.cos(2 * a), 90 * math.sin(a)) for a in (i / 4000 * 2 * math.pi for i in range(4001))]
run = [0]
for a, b in zip(raw, raw[1:]): run.append(run[-1] + math.dist(a, b))
LEN = run[-1]
def path(t):
    d = t % 1 * LEN; i = min(3999, bisect.bisect_right(run, d) - 1); f = (d - run[i]) / (run[i + 1] - run[i]); return tuple(raw[i][k] + (raw[i + 1][k] - raw[i][k]) * f for k in (0, 1))
g = L.globals()
g.py = L.table_from(dict(path=path, rect=rect, line=line, circ=circ, stroke=stroke, fill=fill, text=text, point=lambda p: S.path.append(P(p)), push=lambda n: S.fonts.append(n), pop=lambda: S.fonts.pop(),
    clip=lambda a, b: (S.cut.append(S.clip), setattr(S, 'clip', (max(S.clip[0], a.x), max(S.clip[1], a.y), min(S.clip[2], b.x), min(S.clip[3], b.y)))), unclip=lambda: setattr(S, 'clip', S.cut.pop())))
g.APP = APP
L.execute(r'''
local function strict(name, t) return setmetatable(t, { __index = function(_, k) error(name .. '.' .. tostring(k) .. ' is not a call this test knows', 2) end }) end
local V2 = {}; V2.__index = V2
function vec2(x, y) return setmetatable({ x = x or 0, y = y or 0 }, V2) end
local V3 = {}; V3.__index = V3
function V3:set(x, y, z) assert(type(x) == 'number' and type(y) == 'number' and type(z) == 'number'); self.x, self.y, self.z = x, y, z return self end
function vec3(x, y, z) return setmetatable({ x = x or 0, y = y or 0, z = z or 0 }, V3) end
function rgbm(r, g, b, m) return { r = r, g = g, b = b, mult = m } end
G = { cars = {}, keys = {}, hud = nil, messages = {}, click = nil, mouse = vec2(), size = vec2(420, 620), cursor = vec2(), track = true, cam = nil }
G.sim = strict('sim', { carsCount = 0, trackLengthM = 800, isReplayActive = false, isPaused = false, focusedCar = 0, cameraPosition = vec3(), cameraLook = vec3(0, 0, 1) })
local active = false
local function n(v) assert(type(v) == 'number' and v == v, 'expected a number') return v end
local function c(v) assert(type(v) == 'table' and v.mult, 'expected a colour') return v end
ui = strict('ui', {
  KeyIndex = strict('KeyIndex', { D = 68, P = 80 }), Alignment = strict('Alignment', { Start = 0, Center = 1, End = 2 }),
  drawRectFilled = function(a, b, col) n(a.x); n(b.y); py.rect(a, b, c(col)) end, drawLine = function(a, b, col, t) py.line(a, b, c(col), n(t)) end,
  drawCircle = function(p, r, col, seg, t) n(seg); py.circ(p, n(r), c(col), false, t) end, drawCircleFilled = function(p, r, col, seg) n(seg); py.circ(p, n(r), c(col), true) end,
  pathLineTo = function(p) n(p.x); n(p.y); py.point(p) end, pathStroke = function(col, closed, t) py.stroke(c(col), closed, n(t)) end, pathFillConvex = function(col) py.fill(c(col)) end,
  pushDWriteFont = function(f) py.push(f) end, popDWriteFont = function() py.pop() end,
  dwriteDrawTextClipped = function(s, size, a, b, h, v, wrap, col) assert(type(s) == 'string'); py.text(s, n(size), a, b, n(h), n(v), wrap, c(col)) end,
  pushClipRect = function(a, b) py.clip(a, b) end, popClipRect = function() py.unclip() end,
  setCursor = function(p) G.cursor = p end, itemHovered = function() return false end, itemActive = function() return active end, mouseLocalPos = function() return G.mouse end,
  invisibleButton = function(id, s) active = G.drag == id; if G.click == id then G.click = nil; G.clicked = true return true end return false end,
  setNextItemWidth = function(w) n(w) end, slider = function(id, v, lo, hi, f) assert(v >= lo and v <= hi); string.format(f, v); py.rect(G.cursor, vec2(G.cursor.x + 380, G.cursor.y + 22), rgbm(.2, .3, .3, 1)) return v end,
  windowSize = function() return G.size end, onExclusiveHUD = function(f) G.hud = f return function() end end,
  projectPoint = function(p) local s, l = G.sim, G.sim.cameraLook; local dx, dy, dz = p.x - s.cameraPosition.x, p.y - s.cameraPosition.y, p.z - s.cameraPosition.z
    local f = dx * l.x + dy * l.y + dz * l.z; local r = dx * -l.z + dz * l.x; return vec2(960 + r / f * 1000, 540 - dy / f * 1000) end
})
ac = strict('ac', {
  getSim = function() return G.sim end, getCar = function(i) return G.cars[i] end, getDriverName = function(i) return G.cars[i] and G.cars[i].test_name end,
  trackProgressToWorldCoordinate = function(t) if not G.track then return vec3() end local x, z = py.path(t); return vec3(x, 0, z) end,
  storage = function(t) return strict('storage', t) end, setMessage = function(a, b) assert(type(a) == 'string' and type(b) == 'string'); G.messages[#G.messages + 1] = a .. ' | ' .. b end,
  ControlButton = function(id) return strict('button', { onPressed = function(_, f) G.keys[id] = f end, control = function(_, s) n(s.x); py.rect(G.cursor, vec2(G.cursor.x + s.x, G.cursor.y + s.y), rgbm(.3, .4, .4, 1)) end }) end,
  grabCamera = function(why) assert(why); if G.busy then return nil, 'busy' end local cam = { alive = true, transform = {}, active = function(s) return s.alive end, dispose = function(s) s.alive = false end }; G.cam = cam return cam end
})
physics = strict('physics', { raycastTrack = function(p, d, len) return p.y <= len and p.y or -1 end })
script = {}
local loaded = {}
function require(name) if loaded[name] == nil then loaded[name] = assert(loadfile(APP .. '/' .. name .. '.lua'))() end return loaded[name] end
function G.put(i, name, x, z, h, slip, v)
  local t = h; local look = h - slip -- slip is travel minus heading
  G.cars[i] = strict('car', { index = i, test_name = name, isConnected = i > 0, position = vec3(x, .4, z), velocity = vec3(-math.sin(t) * v, 0, -math.cos(t) * v), look = vec3(-math.sin(look), 0, -math.cos(look)), splinePosition = G.sp or 0, wheelsOutside = 0 })
  G.sim.carsCount = math.max(G.sim.carsCount, i + 1)
end
function G.window(dt) script.windowMain(dt) end
assert(loadfile(APP .. '/HeadlandTandem.lua'))()
''')
G = g.G; fails = 0; G.sim.trackLengthM = LEN
def ok(name, cond, note=''):
    global fails; print(('pass ' if cond else 'FAIL ') + name, note); fails += not cond
def place(i, name, dist, lag, k, side, v=15.0):
    t = dist / LEN % 1; x, z = path(t); x2, z2 = path(t + .001); h = math.atan2(-(x2 - x), -(z2 - z))
    slip = k * max(-1, min(1, 2.5 * math.sin((dist - lag * v) * .045))); G.sp = t
    G.put(i, name, x + math.cos(h) * side, z - math.sin(h) * side, h, slip, v)
def window(name, w=420, h=620):
    G.size = g.vec2(w, h); S.start(w, h, (0, 0, 0, 255)); G.window(1 / 60); S.img.convert('RGB').save(os.path.join(OUT, name + '.png'))
def step(t, gap=6.5, lag=.45, names=('You', 'Kenji', 'Mara'), me=.55, them=.72, dt=1 / 60):
    d = t * 15
    place(0, names[0], d, lag, me, 1.0); place(1, names[1], d + gap, 0, them, 0); place(2, names[2], d + 300, .1, .45, 0, 11)
    s = G.sim; x, z = G.cars[0].position.x, G.cars[0].position.z; v = G.cars[0].velocity; l = math.hypot(v.x, v.z); fx, fz = v.x / l, v.z / l
    s.cameraPosition = g.vec3(x - fx * 7, 2.6, z - fz * 7); s.cameraLook = g.vec3(fx, -.08, fz); g.script.update(dt)
window('empty')
G.track = len(sys.argv) < 3
t = 0
while t < 55: step(t); t += 1 / 60
K = L.eval("require('src/tracker')")
ok('a chase starts by itself', K.run is not None and not K.run.lead, f'gap {K.run.gap:.1f}'); ok('gap is right', abs(K.run.gap - 2.1) < .7)
ok('corners found from the racing line', K.corners() >= 2 or not G.track, K.corners())
def panel(name, w=1920, h=1080, frames=40):
    G.size = g.vec2(w, h); S.start(w, h, (96, 128, 150, 255))
    for i in range(frames - 1): G.hud('game')
    S.start(w, h, (96, 128, 150, 255)); a, b = G.cars[1].position, G.cars[0].position
    q = L.eval('ui.projectPoint')
    for c, col in ((a, (240, 240, 240, 255)), (b, (255, 90, 110, 255))): z = q(c); S.lay(lambda d: d.rectangle([z.x - 60, z.y - 45, z.x + 60, z.y + 25], fill=col))
    G.hud('game'); S.img.convert('RGB').save(os.path.join(OUT, name + '.png')); return len(S.img.getcolors(1 << 24))
ok('panel is drawn', panel('panel') > 20)
ok('late switch shown live', K.run.sw is not None and abs(K.run.sw.start - (.45 + 6.5 / 15)) < .12, K.run.sw and round(K.run.sw.start, 2))
window('drivers'); G.click = '##car1'; window('drivers'); window('corners')
# drone: films both, keeps above ground, never jumps except on a cut
G['keys']['headland.tandem/Drone camera'](); last = None; cuts = jumps = low = 0; worst = 0
for i in range(60 * 30):
    step(t); t += 1 / 60; c = G.cam.transform; p = (c.position.x, c.position.y, c.position.z); low += p[1] < .7
    a, b = G.cars[0].position, G.cars[1].position; m = ((a.x + b.x) / 2, (a.z + b.z) / 2); q = math.hypot(c.look.x, c.look.y, c.look.z)
    d = math.hypot(m[0] - p[0], m[1] - p[2]); worst = max(worst, d); e = (m[0] - p[0], .9 - p[1], m[1] - p[2]); jumps += (c.look.x * e[0] + c.look.y * e[1] + c.look.z * e[2]) / q / math.hypot(*e) < .98
    cuts += last is not None and math.dist(p, last) > 3; last = p
ok('drone cuts now and then', 3 <= cuts <= 12, cuts); ok('drone always looks at the cars', jumps == 0, jumps); ok('drone stays near and above ground', worst < 45 and low == 0, round(worst, 1))
G['keys']['headland.tandem/Drone camera'](); ok('camera handed back', not G.cam.alive)
G.busy = True; G['keys']['headland.tandem/Drone camera'](); ok('camera busy is explained', 'Another app' in list(G.messages.values())[-1]); G.busy = False
# drop back so the run ends
for i in range(60 * 5): step(t, gap=60); t += 1 / 60
r = K.last; ok('run scored', r is not None and r.role == 'chase' and 40 < r.A.score < 100, r and r.A.score); ok('late switches in the notes', any(m.k == 'late' for m in r.A.marks.values()), list(r.A.tips.values()))
ok('no contact invented', not any(m.k == 'hit' for m in r.A.marks.values()))
window('review-start'); G.click = '##Next note'; window('review'); [window('review') for _ in range(90)]
G.drag = '##time'; G.mouse = g.vec2(210, 560); window('review-drag'); G.drag = None
window('review-tall', 520, 900); window('review-small', 380, 480)
while t < 175: step(t, gap=-7, lag=0); t += 1 / 60
for i in range(60 * 4): step(t, gap=-60); t += 1 / 60
ok('leading is scored as leading', K.last.role == 'lead', K.last.A.score); window('lead')
G.click = '##Setup'; window('setup'); window('setup'); G.click = '##Drivers'; window('x'); window('x')
G.sim.isReplayActive = True; S.start(1920, 1080, (0, 0, 0, 255)); G['keys']['headland.tandem/Drone camera']()
for i in range(120): step(t); t += 1 / 60
ok('drone works in a replay, coach stays quiet', G.cam.alive and K.run is None); G['keys']['headland.tandem/Drone camera'](); G.sim.isReplayActive = False
G.cars[1] = None; G.cars[2] = None; G.sim.carsCount = 1; g.script.update(.06); window('alone'); ok('others can leave', K.me is not None)
ok('style is remembered', len(L.eval("(function() local T=require('src/tandem') return T.save(require('src/tracker').me.st) end)()").split()) == 6)
if len(sys.argv) > 2: # a second pass on a map without a racing line
    ok('no racing line, no corners', K.corners() == 0)
ok('all text fits', not clipped, sorted(clipped)[:6]); sys.exit(1 if fails else 0)
