-- Tandem drift coaching: plain maths on recorded car positions. This is tandem.js from the browser game, in Lua.
-- A sample is { time, me, them, gap, leading }. A car is { x, z, heading, slip, speed, offset, corner, offRoad }:
-- slip is the angle between where a car points and where it is going, offset is metres towards the outside of the bend,
-- and corner is below zero on a straight. Angles are in radians, speeds in metres per second.
local T = {}
local abs, min, max, sin, cos, floor = math.abs, math.min, math.max, math.sin, math.cos, math.floor
local SIDE = 0.2 -- sideways enough to call it a drift

local function clamp(v, a, b) return max(a, min(b, v)) end
local function round(v) return floor(v + 0.5) end
local function sign(v) return v > 0 and 1 or v < 0 and -1 or 0 end
function T.deg(r) return round(abs(r) * 57.3) end
function T.kmh(v) return round(v * 3.6) end
local deg, kmh = T.deg, T.kmh
local function fmt(...) return string.format(...) end

-- distance between two car bodies, each treated as three circles along its length
function T.gap(a, b)
  local m = 1e9
  for i = -1.25, 1.25, 1.25 do
    for j = -1.25, 1.25, 1.25 do
      local x = a[1] - sin(a[3]) * i - b[1] + sin(b[3]) * j
      local z = a[2] - cos(a[3]) * i - b[2] + cos(b[3]) * j
      m = min(m, math.sqrt(x * x + z * z))
    end
  end
  return max(0, m - 1.9)
end

-- every swing from one side to the other: when it left the old side and when it settled on the new one
function T.switches(S, who)
  local out, side, left = {}, 0, 0
  for _, s in ipairs(S) do
    local a = s[who][4]
    if abs(a) >= SIDE then
      local n = sign(a)
      if side ~= 0 and n ~= side and s[1] - left < 2.5 then out[#out + 1] = { dir = n, t0 = left, t1 = s[1] } end
      side, left = n, s[1]
    end
  end
  return out
end

-- pair my swings with theirs. Positive means I was late
function T.pairs(S)
  local a, out = T.switches(S, 2), {}
  for _, t in ipairs(T.switches(S, 3)) do
    local m
    for _, x in ipairs(a) do
      if x.dir == t.dir and abs(x.t0 - t.t0) < 2.2 and (not m or abs(x.t0 - t.t0) < abs(m.t0 - t.t0)) then m = x end
    end
    if m then out[#out + 1] = { t = max(m.t0, t.t0), start = m.t0 - t.t0, stop = m.t1 - t.t1 } end
  end
  return out
end

-- running totals that describe how somebody drifts
local KEYS = { 'n', 'an', 'ln', 'sp', 'tn', 'tr' }
function T.stat() return { n = 0, an = 0, ln = 0, sp = 0, tn = 0, tr = 0 } end
function T.feed(st, c, t)
  local a = abs(c[4])
  if a > SIDE then
    local s = sign(c[4])
    if st.side and s ~= st.side and t - st.left < 2.5 then st.tn = st.tn + 1; st.tr = st.tr + t - st.left end
    st.side, st.left = s, t
  end
  if a < 0.15 or c[5] < 6 then return end
  if st.n > 2400 then for _, k in ipairs(KEYS) do st[k] = st[k] * 0.5 end end
  st.n, st.an, st.ln, st.sp = st.n + 1, st.an + a, st.ln + c[6], st.sp + c[5]
end
function T.ready(st) return st ~= nil and st.n > 80 end
function T.save(st) local o = {}; for i, k in ipairs(KEYS) do o[i] = fmt('%.4f', st[k]) end return table.concat(o, ' ') end
function T.load(text)
  local st, i = T.stat(), 0
  for v in tostring(text or ''):gmatch('%S+') do i = i + 1; if KEYS[i] then st[KEYS[i]] = tonumber(v) or 0 end end
  return st
end

T.AX = { 'line', 'angle', 'commit', 'flow' }
function T.shape(st)
  return {
    angle = clamp(st.an / st.n / 1.05, 0.04, 1),
    line = clamp(0.5 + st.ln / st.n / 9, 0.04, 1),
    commit = clamp((st.sp / st.n - 7) / 12, 0.04, 1),
    flow = st.tn > 0 and clamp((1.9 - st.tr / st.tn) / 1.6, 0.04, 1) or 0.3
  }
end
function T.match(a, b)
  local s = 0
  for _, k in ipairs(T.AX) do s = s + (a[k] - b[k]) ^ 2 end
  return round(100 * math.exp(-(s / 4) / 0.045))
end
function T.words(me, th)
  local a, v, l = round((th.an / th.n - me.an / me.n) * 57.3), kmh(th.sp / th.n - me.sp / me.n), th.ln / th.n - me.ln / me.n
  local o = { abs(a) < 4 and 'same angle' or fmt('%d° %s', abs(a), a > 0 and 'more angle' or 'less angle'),
    abs(v) < 4 and 'same pace' or fmt('%d km/h %s', abs(v), v > 0 and 'faster' or 'slower') }
  return table.concat(o, ', ')
end

-- spans where test(sample) holds for at least `least` seconds
local function spans(S, test, least)
  local o, a, b = {}, nil, nil
  for _, s in ipairs(S) do
    if test(s) then a = a or s; b = s
    else
      if a and b[1] - a[1] >= least then o[#o + 1] = { a[1], b[1] } end
      a = nil
    end
  end
  if a and b[1] - a[1] >= least then o[#o + 1] = { a[1], b[1] } end
  return o
end
local function at(S, t) for i = 1, #S do if S[i][1] >= t then return S[i] end end return S[#S] end
local function atOrFirst(S, t) return S[#S][1] >= t and at(S, t) or S[1] end -- same edge case as the browser version
local function mean(L, f) if #L == 0 then return 0 end local s = 0; for _, x in ipairs(L) do s = s + f(x) end return s / #L end
local function filter(L, f) local o = {}; for _, x in ipairs(L) do if f(x) then o[#o + 1] = x end end return o end
local function plural(n, a, b) return n > 1 and b or a end
local function times(n) return fmt('%d time%s', n, plural(n, '', 's')) end

local WT = { Closeness = .4, ['Same angle'] = .25, Switches = .2, ['Same line'] = .15, Angle = .4, ['Steady pace'] = .2, ['On the road'] = .15 }
T.CHASE = { 'Closeness', 'Same angle', 'Switches', 'Same line' }
T.LEAD = { 'Angle', 'Steady pace', 'Switches', 'On the road' }

function T.analyse(S, role)
  local M, chase = {}, role == 'chase'
  local function add(t, k, title, text, good)
    if not good then for _, m in ipairs(M) do if m.k == k and abs(m.t - t) < 3.5 then return end end end
    M[#M + 1] = { t = t, k = k, title = title, text = text, good = good == true, i = #M }
  end
  local function has(f) for _, m in ipairs(M) do if f(m) then return true end end return false end
  local function count(k) return #filter(M, function(m) return m.k == k end) end
  local sw, dr, near = T.pairs(S), filter(S, function(s) return abs(s[3][4]) > SIDE end), S[1]
  for _, s in ipairs(S) do if s[4] < near[4] then near = s end end

  for _, p in ipairs(spans(S, function(s) return s[4] < .05 end, 0)) do
    if not has(function(m) return m.k == 'hit' and p[1] - m.t < 2 end) then add(p[1], 'hit', 'Contact', 'You touched. Leave a door of space.') end
  end
  for _, p in ipairs(spans(S, function(s) return abs(s[2][8]) > .5 end, .3)) do add(p[1], 'off', 'Off the road', 'You ran out of road here.') end

  local parts = {}
  if chase then
    for _, p in ipairs(sw) do
      local d, late = abs(p.start), p.start > 0
      if d > .25 then
        local e = atOrFirst(S, p.t + .8)
        local dv = kmh(e[2][5] - e[3][5])
        add(p.t, late and 'late' or 'early', late and 'Late switch' or 'Early switch', fmt('They swung %.1f s %s you%s. %s', d, late and 'before' or 'after',
          abs(dv) > 6 and fmt(', so you came in %d km/h %s than them', abs(dv), dv > 0 and 'faster' or 'slower') or '',
          late and 'Start your swing when their car starts to straighten.' or 'Hold the angle a touch longer.'))
      else add(p.t, 'sync', 'Switch on time', 'You swung together.', true) end
    end
    for _, p in ipairs(spans(filter(S, function(s) return s[1] > 3 end), function(s) return s[4] > 9 end, 1.5)) do
      add(p[1], 'far', 'Dropped back', fmt('%.0f m behind for %.1f s. Get back on the gas sooner.', at(S, (p[1] + p[2]) / 2)[4], p[2] - p[1]))
    end
    for _, p in ipairs(spans(S, function(s) return abs(s[3][4]) > .35 and abs(s[2][4]) < .14 and s[2][5] > 5 end, .6)) do
      add(p[1], 'straight', 'You straightened up', fmt('They were at %d°, you were gripping. Flick or pull the handbrake sooner.', deg(at(S, (p[1] + p[2]) / 2)[3][4])))
    end
    for _, p in ipairs(spans(S, function(s) return abs(s[3][4]) > SIDE and abs(s[2][4]) >= .14 and abs(s[3][4]) - abs(s[2][4]) > .26 end, 1)) do
      local m = at(S, (p[1] + p[2]) / 2)
      add(p[1], 'shallow', 'Not enough angle', fmt('%d° against their %d°. Steer into the slide and stay on the gas.', deg(m[2][4]), deg(m[3][4])))
    end
    for _, p in ipairs(spans(S, function(s) return abs(s[3][4]) > SIDE and s[2][7] >= 0 and s[2][6] - s[3][6] > 2.6 end, .8)) do
      add(p[1], 'wide', 'Wide of their line', fmt('%.1f m outside them. Slow down before the corner, not in it.',
        mean(filter(S, function(s) return s[1] >= p[1] and s[1] <= p[2] end), function(s) return s[2][6] - s[3][6] end)))
    end
    if near[4] < 3 and count('hit') == 0 then add(near[1], 'tight', 'Closest moment', fmt('%.1f m between you.', near[4]), true) end
    parts.Closeness = mean(S, function(s) local g = s[4] return g <= 2 and 1 or g <= 4 and .88 or g <= 7 and .62 or g <= 12 and .3 or 0 end)
    parts['Same angle'] = mean(dr, function(s) return clamp(1 - max(0, abs(abs(s[2][4]) - abs(s[3][4])) - .08) / .55, 0, 1) end)
    parts['Same line'] = mean(dr, function(s) return clamp(1 - max(0, abs(s[2][6] - s[3][6]) - .6) / 4, 0, 1) end)
    local missed = #T.switches(S, 3) - #sw
    local v = mean(sw, function(p) return clamp(1 - (abs(p.start) - .1) / .8, 0, 1) end)
    if missed > 0 then parts.Switches = v * #sw / (#sw + missed) elseif #sw > 0 then parts.Switches = v end -- left out when there was nothing to switch on
  else
    local mine = filter(S, function(s) return s[2][7] >= 0 end)
    for _, p in ipairs(spans(S, function(s) return s[2][7] >= 0 and abs(s[2][4]) < .14 end, .8)) do
      add(p[1], 'straight', 'You straightened up', fmt('Gripping for %.1f s mid-corner. The car behind has nothing to match.', p[2] - p[1]))
    end
    for i = 17, #S do
      local lost, s = S[i - 16][2][5] - S[i][2][5], S[i]
      if lost > 6 and s[4] < 6 and not has(function(m) return m.k == 'check' and s[1] - m.t < 3 end) then
        add(s[1], 'check', 'You checked up', fmt('You lost %d km/h with them %.1f m behind. Brake earlier and smoother.', kmh(lost), s[4]))
      end
    end
    local my = T.switches(S, 2)
    for _, p in ipairs(my) do
      local d = p.t1 - p.t0
      if d > 1.4 then add(p.t0, 'slow', 'Slow switch', fmt('%.1f s from side to side. Lift, flick, then back on the gas.', d))
      elseif d < .7 then add(p.t0, 'sync', 'Quick switch', fmt('%.1f s from side to side.', d), true) end
    end
    parts.Angle = mean(mine, function(s) return clamp(abs(s[2][4]) / .7, 0, 1) end)
    parts['Steady pace'] = clamp(1 - count('check') * .25, 0, 1)
    if #my > 0 then parts.Switches = mean(my, function(p) return clamp((1.9 - (p.t1 - p.t0)) / 1.3, 0, 1) end) end
    parts['On the road'] = clamp(1 - count('off') * .3, 0, 1)
  end

  -- the most common problems, most frequent first; ties keep the order they happened to be found in
  local by, order = {}, {}
  table.sort(M, function(a, b) if a.t ~= b.t then return a.t < b.t end return a.i < b.i end)
  for _, m in ipairs(M) do if not m.good then if not by[m.k] then by[m.k] = 0; order[#order + 1] = { k = m.k, i = #order } end by[m.k] = by[m.k] + 1 end end
  table.sort(order, function(a, b) if by[a.k] ~= by[b.k] then return by[a.k] > by[b.k] end return a.i < b.i end)
  local TIP = {
    late = function(n) return fmt('You were late on %d switch%s. Go when they go.', n, plural(n, '', 'es')) end,
    early = function(n) return fmt('You were early on %d switch%s. Wait for their car to move first.', n, plural(n, '', 'es')) end,
    far = function(n) return fmt('You dropped back %s. Stay on the gas through the exit.', times(n)) end,
    shallow = function() return fmt('They carried about %d° more angle than you.', max(1, round(mean(filter(dr, function(s) return abs(s[2][4]) > .1 end), function(s) return abs(s[3][4]) - abs(s[2][4]) end) * 57.3))) end,
    straight = function(n) return fmt('You straightened up %s. Keep the car sideways.', times(n)) end,
    wide = function(n) return fmt('You ran wide of %s line %s. Set your speed earlier.', chase and 'their' or 'the', times(n)) end,
    off = function(n) return fmt('You left the road %s.', times(n)) end,
    hit = function(n) return fmt('You made contact %s.', times(n)) end,
    check = function(n) return fmt('You braked hard in front of them %s.', times(n)) end,
    slow = function(n) return fmt('%d switch%s slow. Commit to the flick.', n, plural(n, ' was', 'es were')) end
  }
  local tips = {}
  for i = 1, min(2, #order) do tips[i] = TIP[order[i].k](by[order[i].k]) end
  if #tips == 0 then tips[1] = 'Clean run. Try it closer.' end
  local raw, w = 0, 0
  for k, v in pairs(parts) do raw, w = raw + v * WT[k], w + WT[k] end
  return { role = role, score = round(clamp(raw / w - count('hit') * .06, 0, 1) * 100), parts = parts, marks = M, tips = tips, closest = near[4], time = S[#S][1] - S[1][1] }
end

return T
