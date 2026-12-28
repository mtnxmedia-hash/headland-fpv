-- Watches every car: who they are, how they drift, and any tandem you are part of.
local T = require('src/tandem')
local sim = ac.getSim()
local K = { cars = {}, me = nil, run = nil, last = nil, runs = 0, t = 0 }
local STEP = 0.05
local sin, cos, abs, sqrt = math.sin, math.cos, math.abs, math.sqrt
local function atan2(y, x) return math.atan2(y, x) end
local function wrap(a) return (a + math.pi) % (2 * math.pi) - math.pi end
K.wrap = wrap

-- The racing line gives us corners. Many drift maps have none, so everything except the corner list works without it.
local road
local function buildRoad()
  road = false
  local len = sim.trackLengthM
  if not len or len < 100 or not ac.trackProgressToWorldCoordinate then return end
  local n = math.min(1500, math.floor(len / 4))
  local P, total = {}, 0
  for i = 1, n do
    local p = ac.trackProgressToWorldCoordinate((i - 1) / n)
    P[i] = { p.x, p.z }
    if i > 1 then total = total + sqrt((P[i][1] - P[i - 1][1]) ^ 2 + (P[i][2] - P[i - 1][2]) ^ 2) end
  end
  if total < len * 0.5 then return end
  local ds, k = len / n, {}
  local function at(i) return P[(i - 1) % n + 1] end
  local function yaw(i) local a, b = at(i - 2), at(i + 2) return atan2(-(b[1] - a[1]), -(b[2] - a[2])) end
  for i = 1, n do k[i] = wrap(yaw(i + 2) - yaw(i - 2)) / (4 * ds) end
  -- a corner is at least 15 m of bend tighter than 120 m
  local corner, count, i = {}, 0, 1
  while i <= n do
    local s = k[i] > 1 / 120 and 1 or k[i] < -1 / 120 and -1 or 0
    local j = i
    while j < n and s ~= 0 and k[j + 1] * s > 1 / 120 do j = j + 1 end
    if s ~= 0 and (j - i) * ds >= 15 then count = count + 1; for q = i, j do corner[q] = count end end
    i = j + 1
  end
  local Y = {}
  for q = 1, n do Y[q] = yaw(q) end
  road = { n = n, P = P, yaw = Y, k = k, corner = corner, count = count }
end
function K.corners() return road and road.count or 0 end

local function onRoad(c, x, z)
  if not road then return 0, -1 end
  local i = math.floor(c.splinePosition * road.n) % road.n + 1
  local h, side = road.yaw[i], 0
  side = (x - road.P[i][1]) * cos(h) - (z - road.P[i][2]) * sin(h)
  if abs(side) > 15 then return 0, -1 end -- drifting somewhere off the racing line
  local s = road.k[i] > 0 and 1 or -1
  return road.corner[i] and side * s or 0, road.corner[i] or -1
end

-- where (x, z) is compared with the path another car just took: metres to the outside of the bend, and whether it is a bend
local function besidePath(trail, x, z)
  local best, bi = 1e9, nil
  for i = 1, #trail do
    local p = trail[i]
    local d = (p[1] - x) ^ 2 + (p[2] - z) ^ 2
    if d < best then best, bi = d, i end
  end
  if not bi or best > 400 then return 0, -1 end
  local a, b, p = trail[math.max(1, bi - 6)], trail[math.min(#trail, bi + 6)], trail[bi]
  local d = sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2)
  if d < 2 then return 0, -1 end
  local k = wrap(b[3] - a[3]) / d
  local side = (x - p[1]) * cos(p[3]) - (z - p[2]) * sin(p[3])
  if abs(k) < 1 / 150 then return 0, -1 end
  return side * (k > 0 and 1 or -1), 1
end

local function newCar(i)
  return { index = i, st = T.stat(), trail = {}, cor = {}, in_ = -1 }
end

local function sample(o)
  local c = o.car
  local p, v, l = c.position, c.velocity, c.look
  local x, y, z, vx, vz = p.x, p.y, p.z, v.x, v.z
  local speed, h = sqrt(vx * vx + vz * vz), atan2(-l.x, -l.z)
  local travel = speed > 2 and atan2(-vx, -vz) or h
  local slip = speed > 2 and wrap(travel - h) or 0
  if abs(slip) > 2.2 then slip = 0 end -- rolling backwards or spun
  local jumped = o.x and (x - o.x) ^ 2 + (z - o.z) ^ 2 > 225
  if jumped then o.trail = {} end
  o.x, o.y, o.z, o.vx, o.vz, o.travel, o.jumped = x, y, z, vx, vz, travel, jumped
  if speed > 1 then
    o.trail[#o.trail + 1] = { x, z, travel }
    if #o.trail > 160 then table.remove(o.trail, 1) end
  end
  local out, corner = onRoad(c, x, z)
  o.s = { x, z, h, slip, speed, out, corner, 0 }
  T.feed(o.st, o.s, K.t)
  -- how each corner was driven, kept once the car leaves it
  if corner ~= o.in_ then
    if o.in_ > 0 and o.cn and o.cn > 6 then o.cor[o.in_] = { a = o.ca / o.cn, v = o.cv / o.cn } end
    o.in_, o.cn, o.ca, o.cv = corner, 0, 0, 0
  end
  if corner > 0 then o.cn, o.ca, o.cv = o.cn + 1, o.ca + abs(slip), o.cv + speed end
end

function K.finish()
  local r = K.run
  K.run = nil
  if not r then return end
  while #r.S > 200 and r.S[#r.S][4] > 18 do table.remove(r.S) end
  if #r.S < 200 then return end -- shorter than ten seconds
  local lead, t0 = 0, r.S[1][1]
  for _, s in ipairs(r.S) do s[1] = s[1] - t0; if s[5] then lead = lead + 1 end end
  r.role = lead > #r.S / 2 and 'lead' or 'chase'
  r.A = T.analyse(r.S, r.role)
  K.last, K.runs = r, K.runs + 1
  if K.onRun then K.onRun(r) end
end

local pair, pairSince
local function tandem()
  local me, near, d = K.me, nil, 1e9
  if me.jumped then K.finish(); pair = nil return end
  for _, o in pairs(K.cars) do
    if o ~= me and o.s then
      local q = sqrt((o.x - me.x) ^ 2 + (o.z - me.z) ^ 2)
      o.d = q
      if q < d and abs(o.y - me.y) < 6 then near, d = o, q end
    end
  end
  local r = K.run
  if not r then
    if near and d < 20 and me.s[5] > 5 and near.s[5] > 5 then
      if pair ~= near.index then pair, pairSince = near.index, K.t
      elseif K.t - pairSince > 1.2 then
        r = { o = near, name = near.name, S = {}, t0 = K.t, apart = 0, still = 0, best = 99 }
        K.run, pair = r, nil
      end
    else pair = nil end
    if not r then return end
  end
  local o = r.o
  if K.cars[o.index] ~= o or o.jumped then return K.finish() end
  local a, b = me.s, o.s
  local gap = T.gap(a, b)
  local lx, lz = me.vx + o.vx, me.vz + o.vz
  local lead = (me.x - o.x) * lx + (me.z - o.z) * lz > 0
  local mine, theirs = { unpack(a) }, { unpack(b) }
  mine[8] = (me.car.wheelsOutside or 0) >= 3 and 1 or 0
  if lead then
    local out, corner = besidePath(me.trail, o.x, o.z)
    mine[6], theirs[6], mine[7], theirs[7] = 0, out, corner, corner
  else
    local out, corner = besidePath(o.trail, me.x, me.z)
    mine[6], theirs[6], mine[7], theirs[7] = out, 0, corner, corner
  end
  r.close = (r.close or 0) + (((r.gap or gap) - gap) / STEP - (r.close or 0)) * 0.25 -- metres per second you are closing at
  r.gap, r.lead, r.best = gap, lead, math.min(r.best, gap)
  r.S[#r.S + 1] = { K.t, mine, theirs, gap, lead }
  if #r.S > 6000 then table.remove(r.S, 1) end -- keep the last five minutes
  -- fresh switch timing for the panel
  if #r.S % 5 == 0 and not lead then
    local W = {}
    for i = math.max(1, #r.S - 80), #r.S do W[#W + 1] = r.S[i] end
    local sw = T.pairs(W)
    local p = sw[#sw]
    if p and (not r.sw or p.t - r.sw.t > 1) then r.sw = { t = p.t, start = p.start, seen = K.t } end
  end
  r.apart = d > 35 and r.apart + STEP or gap > 30 and r.apart + STEP or 0
  r.still = (a[5] < 3 or b[5] < 3) and r.still + STEP or 0
  if r.apart > 2 or r.still > 2 then K.finish() end
end

-- what the driver should do right now
function K.cue(r)
  if r.gap < .6 then return 'Touching' end
  if r.close > 1.2 and r.gap / r.close < .95 then return 'Brake' end
  if r.gap > 8 and r.close < 1.5 then return 'Gas' end
  return r.gap < 4 and 'Good gap' or 'Closer'
end

local acc = 0
function K.update(dt)
  if sim.isReplayActive then if K.run then K.finish() end end
  if road == nil then buildRoad() end
  acc = acc + math.min(dt, 0.25)
  if acc < STEP then return end
  acc = acc % STEP
  K.t = K.t + STEP
  local seen = {}
  for i = 0, sim.carsCount - 1 do
    local c = ac.getCar(i)
    if c and (i == 0 or c.isConnected) then
      local name = ac.getDriverName(i) or ('Car ' .. i)
      local o = K.cars[i]
      if not o or o.name ~= name then o = newCar(i); o.name = name; K.cars[i] = o; if i == 0 and K.style then o.st = K.style end end
      o.car, seen[i] = c, true
      if sim.isReplayActive then o.x, o.y, o.z, o.vx, o.vz = c.position.x, c.position.y, c.position.z, c.velocity.x, c.velocity.z else sample(o) end
    end
  end
  for i in pairs(K.cars) do if not seen[i] then K.cars[i] = nil end end
  K.me = K.cars[0]
  if not sim.isReplayActive and K.me and K.me.s then tandem() end
end

return K
