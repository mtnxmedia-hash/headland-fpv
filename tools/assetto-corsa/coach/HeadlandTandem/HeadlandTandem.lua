-- Headland Tandem Coach for Assetto Corsa with Custom Shaders Patch. MIT licence.
local T = require('src/tandem')
local K = require('src/tracker')
local D = require('src/drone')
local sim = ac.getSim()

local cfg = ac.storage{ panel = true, size = 1, wide = 1, style = '' }
if cfg.style ~= '' then K.style = T.load(cfg.style) end
D.wide = cfg.wide
local droneKey = ac.ControlButton('headland.tandem/Drone camera', { keyboard = { key = ui.KeyIndex.D, alt = true } })
local panelKey = ac.ControlButton('headland.tandem/Door panel', { keyboard = { key = ui.KeyIndex.P, alt = true } })

local DEEP, DEEP2, INK, DIM, HOT = rgbm(.047, .192, .204, 1), rgbm(.082, .271, .282, 1), rgbm(.969, .945, .902, 1), rgbm(.706, .796, .78, 1), rgbm(1, .34, .42, 1)
local GOOD, WARN, DARK, GLASS, ROAD = rgbm(.373, .839, .651, 1), rgbm(.969, .788, .282, 1), rgbm(.02, .1, .11, 1), rgbm(.047, .192, .204, .88), rgbm(.18, .36, .37, 1)
local CUE = { Touching = HOT, Brake = HOT, Gas = WARN, ['Good gap'] = GOOD, Closer = INK }
local START, MID, END = ui.Alignment.Start, ui.Alignment.Center, ui.Alignment.End
local REG, BOLD = 'Segoe UI', 'Segoe UI;Weight=Bold'

local function box(x, y, w, h, col) ui.drawRectFilled(vec2(x, y), vec2(x + w, y + h), col) end
local function text(s, size, x, y, w, h, col, align, font, wrap)
  ui.pushDWriteFont(font or REG)
  ui.dwriteDrawTextClipped(tostring(s), size, vec2(x, y), vec2(x + w, y + h), align or START, wrap and START or MID, wrap == true, col or INK)
  ui.popDWriteFont()
end
local function hit(id, x, y, w, h) ui.setCursor(vec2(x, y)) return ui.invisibleButton(id, vec2(w, h)) end
local function button(label, x, y, w, h, on)
  local clicked = hit('##' .. label, x, y, w, h)
  box(x, y, w, h, on and HOT or ui.itemHovered() and ROAD or DEEP2)
  text(label, 15, x, y, w, h, on and DARK or INK, MID, BOLD)
  return clicked
end
local function hue(m) return m >= 70 and GOOD or m >= 45 and WARN or HOT end

---------------------------------------------------------------- panel on the lead car's door
local px, py
local function doorPanel(mode)
  if mode ~= 'game' or not cfg.panel or sim.isReplayActive then return end
  local r = K.run
  if not r or r.lead or not r.gap or r.gap > 30 or #r.S < 2 then px = nil return end
  local c = r.o.car
  local p, cp, cl = c.position, sim.cameraPosition, sim.cameraLook
  if (p.x - cp.x) * cl.x + (p.y - cp.y) * cl.y + (p.z - cp.z) * cl.z < 1 then px = nil return end -- behind the camera
  local at, win = ui.projectPoint(vec3(p.x, p.y + 1.1, p.z)), ui.windowSize()
  if at.x ~= at.x or at.x < -200 or at.x > win.x + 200 then px = nil return end
  local k = cfg.size * math.max(.8, win.y / 1080)
  local w, h = 210 * k, 204 * k
  local left = at.x > win.x * .3
  local tx = math.max(8, math.min(win.x - w - 8, left and at.x - w - 90 * k or at.x + 90 * k))
  local ty = math.max(8, math.min(win.y - h - 8, at.y - h - 20 * k))
  px, py = px and px + (tx - px) * .18 or tx, py and py + (ty - py) * .18 or ty
  local x, y = px, py
  ui.drawLine(vec2(left and x + w or x, y + h * .6), at, INK, 1.5 * k)
  box(x, y, w, h, GLASS)
  local cue = K.cue(r)
  box(x + 8 * k, y + 8 * k, w - 16 * k, 34 * k, CUE[cue])
  text(cue, 21 * k, x, y + 8 * k, w, 34 * k, DARK, MID, BOLD)
  text(string.format('%.1f m', r.gap), 38 * k, x + 14 * k, y + 44 * k, w - 28 * k, 48 * k, INK, START, BOLD)
  local s = r.S[#r.S]
  local a, da, v, dv = T.deg(s[2][4]), T.deg(s[2][4]) - T.deg(s[3][4]), T.kmh(s[2][5]), T.kmh(s[2][5]) - T.kmh(s[3][5])
  local function line(i, label, value, diff, ok)
    local ly = y + (92 + i * 26) * k
    text(label, 15 * k, x + 14 * k, ly, w, 26 * k, DIM)
    text(value, 17 * k, x + 14 * k, ly, w - 78 * k, 26 * k, INK, END, BOLD)
    text(string.format('%+d', diff), 17 * k, x + 14 * k, ly, w - 28 * k, 26 * k, ok and GOOD or WARN, END, BOLD)
  end
  line(0, 'Angle', a .. '°', da, math.abs(da) <= 8)
  line(1, 'Speed', v .. ' km/h', dv, math.abs(dv) <= 6)
  local sw = r.sw and K.t - r.sw.seen < 3 and r.sw
  if sw then
    local on = math.abs(sw.start) <= .25
    text(on and 'Switch on time' or string.format('Switched %.1f s %s', math.abs(sw.start), sw.start > 0 and 'late' or 'early'), 17 * k, x + 14 * k, y + 148 * k, w, 46 * k, on and GOOD or WARN, START, BOLD)
  else text('Closest ' .. string.format('%.1f m', r.best), 15 * k, x + 14 * k, y + 148 * k, w, 46 * k, DIM) end
end

---------------------------------------------------------------- drivers
local picked
local function diamond(cx, cy, r, s, me)
  local function shape(q, fill, col)
    ui.pathLineTo(vec2(cx, cy - r * q.line)); ui.pathLineTo(vec2(cx + r * q.angle, cy))
    ui.pathLineTo(vec2(cx, cy + r * q.commit)); ui.pathLineTo(vec2(cx - r * q.flow, cy))
    if fill then ui.pathFillConvex(col) else ui.pathStroke(col, true, 1.5) end
  end
  shape({ line = 1, angle = 1, commit = 1, flow = 1 }, false, ROAD)
  if s then shape(s, true, me and hue(T.match(me, s)) or HOT) end
  if me then shape(me, false, INK) end
end

local function drivers(w, h)
  local me = K.me
  local mine = me and T.ready(me.st) and T.shape(me.st) or nil
  local y = 60
  diamond(58, y + 46, 34, mine, nil)
  text('Your drift style', 19, 112, y + 6, w - 126, 26, INK, START, BOLD)
  text(mine and string.format('%d° average angle at %d km/h', T.deg(me.st.an / me.st.n), T.kmh(me.st.sp / me.st.n)) or 'Drift for a few corners and your shape shows up here.', 14, 112, y + 32, w - 126, 42, DIM, START, REG, true)
  text('Up: line   Right: angle   Down: commit   Left: flow', 12, 112, y + 74, w - 122, 18, DIM)
  y = y + 104
  text('Who to run with', 19, 14, y, w, 28, INK, START, BOLD)
  y = y + 32
  local L = {}
  for _, o in pairs(K.cars) do if o ~= me then
    local s = T.ready(o.st) and T.shape(o.st) or nil
    L[#L + 1] = { o = o, s = s, m = s and mine and T.match(mine, s) or -1 }
  end end
  table.sort(L, function(a, b) if a.m ~= b.m then return a.m > b.m end return a.o.index < b.o.index end)
  if #L == 0 then text('No other cars yet. Join a drift server, or add AI cars to a practice session.', 15, 14, y, w - 28, 48, DIM, START, REG, true) return end
  local corners, chosen = K.corners(), nil
  for _, e in ipairs(L) do if e.o.index == picked then chosen = e end end
  local room = h - y - 8 - (chosen and corners > 0 and 190 or 0)
  for i = 1, math.min(#L, math.floor(room / 54)) do
    local e = L[i]
    if hit('##car' .. e.o.index, 8, y, w - 16, 50) then picked = picked ~= e.o.index and e.o.index or nil end
    box(8, y, w - 16, 50, e.o.index == picked and ROAD or DEEP2)
    diamond(34, y + 25, 19, e.s, mine)
    text(e.o.name, 16, 64, y + 4, w - 136, 24, INK, START, BOLD)
    text(not e.s and 'Watching them drift' or mine and T.words(me.st, e.o.st) or string.format('%d° average angle, %d km/h', T.deg(e.o.st.an / e.o.st.n), T.kmh(e.o.st.sp / e.o.st.n)), 13, 64, y + 26, w - 136, 20, DIM)
    if e.m >= 0 then text(e.m .. '%', 21, w - 76, y, 58, 50, hue(e.m), END, BOLD) end
    y = y + 54
  end
  if not chosen or corners == 0 then return end
  y = h - 188
  text('Corner by corner', 16, 14, y, w, 24, INK, START, BOLD)
  text('You', 13, w - 232, y, 100, 24, DIM, END); text(chosen.o.name, 13, w - 124, y, 108, 24, DIM, END)
  local row = 0
  for i = 1, corners do
    local a, b = me.cor[i], chosen.o.cor[i]
    if (a or b) and row < 6 then
      local ly = y + 26 + row * 25
      local function show(q) return q and string.format('%d°  %d km/h', T.deg(q.a), T.kmh(q.v)) or 'not yet' end
      text('Corner ' .. i, 14, 14, ly, 100, 24, INK)
      text(show(a), 14, w - 252, ly, 120, 24, a and INK or DIM, END); text(show(b), 14, w - 136, ly, 120, 24, b and INK or DIM, END)
      row = row + 1
    end
  end
  if row == 0 then text('Drive a lap and the corners fill in here.', 14, 14, y + 28, w - 28, 24, DIM) end
end

---------------------------------------------------------------- run review
local V = { t = 0, play = false }
local function openRun(r) V.r, V.t, V.play, V.stop = r, 0, true, r.S[#r.S][1] end
local function sampleAt(S, t)
  local lo, hi = 1, #S
  while hi - lo > 1 do local m = math.floor((lo + hi) / 2); if S[m][1] <= t then lo = m else hi = m end end
  local a, b = S[lo], S[hi]
  local f = b[1] > a[1] and math.max(0, math.min(1, (t - a[1]) / (b[1] - a[1]))) or 0
  local function car(i)
    local p, q = a[i], b[i]
    return { p[1] + (q[1] - p[1]) * f, p[2] + (q[2] - p[2]) * f, p[3] + K.wrap(q[3] - p[3]) * f, p[4], p[5] }
  end
  return car(2), car(3), a[4] + (b[4] - a[4]) * f, lo
end

local function map(r, x, y, w, h)
  ui.pushClipRect(vec2(x, y), vec2(x + w, y + h), true)
  box(x, y, w, h, DARK)
  local a, b, _, now = sampleAt(r.S, V.t)
  local cx, cz = (a[1] + b[1]) / 2, (a[2] + b[2]) / 2
  local far = math.max(math.abs(a[1] - b[1]), math.abs(a[2] - b[2]))
  local k = math.min(w, h) / math.max(48, far * 1.7)
  local function P(px_, pz) return vec2(x + w / 2 + (px_ - cx) * k, y + h / 2 + (pz - cz) * k) end
  local function path(i, from, to, col, thick)
    for j = math.max(1, from), math.min(#r.S, to), 2 do ui.pathLineTo(P(r.S[j][i][1], r.S[j][i][2])) end
    ui.pathStroke(col, false, thick)
  end
  path(3, now - 160, now + 160, ROAD, 9 * k) -- where they drove, drawn as wide as a road
  path(3, now - 160, now, INK, 2.5); path(2, now - 160, now, HOT, 2.5)
  for _, m in ipairs(r.A.marks) do
    if math.abs(m.t - V.t) < 8 then
      local q = sampleAt(r.S, m.t)
      ui.drawCircle(P(q[1], q[2]), 12, m.good and GOOD or WARN, 24, 2)
    end
  end
  local function car(c, col)
    local s, q = math.sin(c[3]), math.cos(c[3])
    local function pt(f, l) return P(c[1] - s * f + q * l, c[2] - q * f - s * l) end
    for _, e in ipairs({ { 2.2, -2.2, .95, col }, { .7, -.1, .75, DARK }, { -1.1, -1.7, .7, DARK } }) do
      ui.pathLineTo(pt(e[1], -e[3])); ui.pathLineTo(pt(e[1], e[3])); ui.pathLineTo(pt(e[2], e[3])); ui.pathLineTo(pt(e[2], -e[3]))
      ui.pathFillConvex(e[4])
    end
  end
  car(b, INK); car(a, HOT)
  ui.popClipRect()
end

local function review(w, h, dt)
  local r = K.last
  if not r then text('Chase or lead someone for ten seconds or more. When the run ends, your score, notes and replay show up here.', 16, 14, 66, w - 28, 80, DIM, START, REG, true) return end
  if V.r ~= r then openRun(r) end
  local A = r.A
  text(A.score, 60, 14, 52, 110, 70, INK, START, BOLD)
  text((r.role == 'lead' and 'Leading ' or 'Chasing ') .. r.name, 17, 14, 118, 130, 24, INK, START, BOLD)
  local y = 62
  for _, name in ipairs(r.role == 'lead' and T.LEAD or T.CHASE) do
    local v = A.parts[name]
    if v then
      text(name, 14, 150, y, 90, 20, INK)
      box(244, y + 6, w - 244 - 54, 8, DEEP2); box(244, y + 6, (w - 244 - 54) * v, 8, HOT)
      text(math.floor(v * 100 + .5), 14, w - 48, y, 34, 20, INK, END)
      y = y + 21
    end
  end
  text(table.concat(A.tips, ' '), 14, 14, 150, w - 28, 44, INK, START, REG, true)

  if V.play then V.t = V.t + dt; if V.t >= V.stop then V.t, V.play = V.stop, false end end
  local top, foot = 200, h - 128
  map(r, 0, top, w, foot - top)
  local a, b, gap = sampleAt(r.S, V.t)
  box(0, foot - 26, w, 26, GLASS)
  text(string.format('Angle %d°, them %d°     Speed %d, them %d km/h     Gap %.1f m', T.deg(a[4]), T.deg(b[4]), T.kmh(a[5]), T.kmh(b[5]), gap), 13, 10, foot - 26, w - 20, 26, INK)

  local note
  for _, m in ipairs(A.marks) do if V.t >= m.t - .3 and V.t < m.t + 4 and (not note or not m.good or note.good) then note = m end end
  if note then
    text(note.title, 15, 14, foot + 4, w - 28, 22, note.good and GOOD or WARN, START, BOLD)
    text(note.text, 13, 14, foot + 24, w - 28, 36, INK, START, REG, true)
  end
  -- timeline: drag it, or click a dot to jump to that note
  local ly, x0, x1 = h - 58, 14, w - 14
  local function X(t) return x0 + (x1 - x0) * t / V.stop end
  hit('##time', x0 - 6, ly - 12, x1 - x0 + 12, 28)
  if ui.itemActive() then V.t, V.play = math.max(0, math.min(V.stop, (ui.mouseLocalPos().x - x0) / (x1 - x0) * V.stop)), false end
  box(x0, ly - 2, x1 - x0, 4, ROAD); box(x0, ly - 2, X(V.t) - x0, 4, HOT)
  for _, m in ipairs(A.marks) do ui.drawCircleFilled(vec2(X(m.t), ly), 5, m.good and GOOD or WARN, 16) end
  ui.drawCircleFilled(vec2(X(V.t), ly), 7, INK, 20)
  if button(V.play and 'Pause' or 'Play', 14, h - 40, 84, 32, true) then if V.t >= V.stop then V.t = 0 end V.play = not V.play end
  if button('Next note', 104, h - 40, 100, 32) then
    local to
    for _, m in ipairs(A.marks) do if m.t > V.t + 1.3 then to = m break end end
    to = to or A.marks[1]
    if to then V.t, V.play = math.max(0, to.t - 1), true end
  end
  text(string.format('%.1f / %.1f s', V.t, V.stop), 14, w - 130, h - 40, 116, 32, DIM, END)
end

---------------------------------------------------------------- setup
local function setup(w)
  text('Drone camera', 17, 14, 62, 200, 26, INK, START, BOLD)
  text('Films you and the closest car by itself. It also works in replays, where it films the car you select.', 14, 14, 88, w - 28, 42, DIM, START, REG, true)
  if button(D.on and 'Stop the drone' or 'Start the drone', 14, 134, 160, 34, D.on) then D.toggle() end
  text('Key', 14, 190, 134, 40, 34, DIM); ui.setCursor(vec2(226, 134)); droneKey:control(vec2(w - 240, 34))
  ui.setCursor(vec2(14, 178)); ui.setNextItemWidth(w - 28)
  cfg.wide = ui.slider('##wide', cfg.wide * 100, 60, 200, 'Distance: %.0f%%') / 100
  D.wide = cfg.wide
  text('Panel on the lead car', 17, 14, 222, 260, 26, INK, START, BOLD)
  if button(cfg.panel and 'Panel is on' or 'Panel is off', 14, 252, 160, 34, cfg.panel) then cfg.panel = not cfg.panel end
  text('Key', 14, 190, 252, 40, 34, DIM); ui.setCursor(vec2(226, 252)); panelKey:control(vec2(w - 240, 34))
  ui.setCursor(vec2(14, 296)); ui.setNextItemWidth(w - 28)
  cfg.size = ui.slider('##size', cfg.size * 100, 70, 160, 'Size: %.0f%%') / 100
  text('Your drift style', 17, 14, 340, 260, 26, INK, START, BOLD)
  text('Clear it if you change car or setup and want a fresh match.', 14, 14, 366, w - 28, 40, DIM, START, REG, true)
  if button('Start fresh', 14, 402, 160, 34) then cfg.style = ''; K.style = nil; if K.me then K.me.st, K.me.cor = T.stat(), {} end end
end

local tab, shown = 1, 0
local TABS = { 'Drivers', 'Last run', 'Setup' }
function script.windowMain(dt)
  local s = ui.windowSize()
  local w, h = s.x, s.y
  box(0, 0, w, h, DEEP)
  if K.runs ~= shown then shown, tab = K.runs, 2 end -- a run just ended
  local bw = (w - 16) / 3
  for i, name in ipairs(TABS) do if button(name, 8 + (i - 1) * bw, 8, bw - 4, 36, tab == i) then tab = i end end
  if tab == 1 then drivers(w, h) elseif tab == 2 then review(w, h, dt or 0) else setup(w) end
end

K.onRun = function(r)
  if K.me and T.ready(K.me.st) then cfg.style = T.save(K.me.st) end
  ac.setMessage(string.format('%d points %s %s', r.A.score, r.role == 'lead' and 'leading' or 'chasing', r.name), r.A.tips[1])
end
droneKey:onPressed(D.toggle)
panelKey:onPressed(function() cfg.panel = not cfg.panel end)
if ui.onExclusiveHUD then ui.onExclusiveHUD(doorPanel) else ac.setMessage('Headland Tandem Coach', 'Update Custom Shaders Patch to see the panel on the lead car.') end

function script.update(dt)
  if not sim.isPaused or sim.isReplayActive then K.update(dt) end
  D.update(dt)
end
