-- A drone that films the two closest cars by itself. In a replay it films whichever car you have selected.
local sim = ac.getSim()
local D = { on = false, wide = 1 }
local cam, heading, shot, since, side, seenSide, index
local pos, off, mid = vec3(), vec3(), vec3()
local down = vec3(0, -1, 0)

local function stop() if cam then cam:dispose() end cam = nil; D.on = false end
function D.toggle()
  if D.on then return stop() end
  local problem
  cam, problem = ac.grabCamera('Headland Tandem Coach drone')
  if not cam then ac.setMessage('Drone camera', 'Another app is using the camera. ' .. tostring(problem or '')) return end
  D.on, heading, shot, since, side, seenSide, index = true, nil, nil, 0, 1, nil, 0
end

local function subject()
  local A = ac.getCar(math.max(0, sim.focusedCar)) or ac.getCar(0)
  local B, best = nil, 26
  for i = 0, sim.carsCount - 1 do
    local c = ac.getCar(i)
    if c and c.index ~= A.index and (c.index == 0 or c.isConnected) then
      local x, y, z = c.position.x - A.position.x, c.position.y - A.position.y, c.position.z - A.position.z
      local d = math.sqrt(x * x + y * y + z * z)
      if d < best then B, best = c, d end
    end
  end
  return A, B or A, B and best or 0
end

local ORDER = { 2, 1, 3, 4 }
function D.update(dt)
  if not D.on then return end
  if not cam or not cam:active() then return stop() end
  dt = math.min(dt, 0.1)
  local A, B, gap = subject()
  local vx, vz = A.velocity.x + B.velocity.x, A.velocity.z + B.velocity.z
  local target = vx * vx + vz * vz > 4 and math.atan2(-vx, -vz) or math.atan2(-A.look.x, -A.look.z)
  heading = heading and heading + ((target - heading + math.pi) % (2 * math.pi) - math.pi) * (1 - math.exp(-dt * 3.5)) or target
  local fx, fz, rx, rz = -math.sin(heading), -math.cos(heading), math.cos(heading), -math.sin(heading)

  -- which way the car is sideways, so the drone films from the open side and cuts when they switch
  local across = A.look.x * rx + A.look.z * rz
  local now = math.abs(across) > .25 and (across > 0 and 1 or -1) or nil
  local switched = now and seenSide and now ~= seenSide
  seenSide, since = now or seenSide, since + dt
  local cut = false
  if not shot or since > 7 or switched and since > 2.6 then
    index = index % 4 + 1
    shot, since, side, cut = gap > 16 and 4 or ORDER[index], 0, seenSide or 1, true
  end
  local z = math.max(.8, math.min(2.4, gap / 8)) * D.wide
  local a, b, y
  if shot == 1 then a, b, y = -7.5 * z - 1, 3.4 * side, 3.1     -- chasing
  elseif shot == 2 then a, b, y = 1.5, 7.5 * z * side, 1.5 + z * .5 -- alongside
  elseif shot == 3 then a, b, y = 6.5 * z + 4, 3.2 * side, 1.7  -- flying backwards in front
  else a, b, y = -5 * z, 2 * side, 11 * z end                   -- high above
  local ox, oz = fx * a + rx * b, fz * a + rz * b
  if cut then off:set(ox, y, oz) else
    local k = 1 - math.exp(-dt * 3)
    off:set(off.x + (ox - off.x) * k, off.y + (y - off.y) * k, off.z + (oz - off.z) * k)
  end
  mid:set((A.position.x + B.position.x) / 2, (A.position.y + B.position.y) / 2, (A.position.z + B.position.z) / 2)
  pos:set(mid.x + off.x, mid.y + off.y, mid.z + off.z)
  -- stay above the ground: look for it from a little above the drone
  local hit = physics.raycastTrack(vec3(pos.x, pos.y + 8, pos.z), down, 12)
  if hit and hit > 0 then pos.y = math.max(pos.y, pos.y + 8 - hit + .8) end
  cam.transform.position = pos
  cam.transform.look = vec3(mid.x - pos.x, mid.y + .5 - pos.y, mid.z - pos.z)
  cam.transform.up = vec3(0, 1, 0)
  cam.fov = shot == 4 and 52 or 58
  cam.ownShare = 1
end

D.stop = stop
return D
