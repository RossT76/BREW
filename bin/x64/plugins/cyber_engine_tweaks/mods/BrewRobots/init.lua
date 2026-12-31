-- BrewRobots: Spawns two custom BREW Orange Communication Robots and four BREW Orange
-- retractable ceiling turrets inside BREW - Japantown Cafe.
-- When either BREW robot is attacked, all 4 ceiling turrets lower/deploy as a warning
-- and follow V WITHOUT opening fire, then retract back into the ceiling after 20s of calm.
-- The robots walk all over the cafe, around the tables and chairs, and stop here and there for a while.
-- They give way to V and to each other.

local TAG_NAME = "BrewRobots"
local ROBOT_RECORD_ID = "Character.BREW_Robot"
local ROBOT_APPEARANCE = "brew_robot"
local TURRET_TEMPLATE = "brew\\turrets\\brew_ceiling_turret.ent"
local TURRET_APPEARANCE = "brew_orange"
local DEPLOY_HOLD_SECONDS = 20.0

local ROBOTS = {
    {
        name = "BREW_Robot_1_Greeter",
        pos = { x = -563.02, y = 936.74, z = 19.96 },
        yaw = 55.0, -- facing the front entrance doors
    },
    {
        name = "BREW_Robot_2_Vending",
        pos = { x = -557.29, y = 926.13, z = 19.96 },
        yaw = -35.0, -- facing the vending machines so back & side are visible on entry
    },
}

-- 4 ceiling corners matching FleshAndChrome_v47.blend (recessed at Z=25.60, upside-down, aimed inward)
local TURRETS = {
    { name = "BREW_Turret_BL", pos = { x = -551.13, y = 933.88, z = 25.60 }, roll = 180.0, pitch = 0.0, yaw =   77.0 },
    { name = "BREW_Turret_BR", pos = { x = -561.73, y = 918.74, z = 25.60 }, roll = 180.0, pitch = 0.0, yaw =  -32.2 },
    { name = "BREW_Turret_FL", pos = { x = -561.87, y = 941.41, z = 25.60 }, roll = 180.0, pitch = 0.0, yaw =  147.8 },
    { name = "BREW_Turret_FR", pos = { x = -572.47, y = 926.27, z = 25.60 }, roll = 180.0, pitch = 0.0, yaw = -103.0 },
}

-- Walking points, in metres from the back right corner of the room:
-- "a" runs along the back wall, "b" runs from the back wall towards the street.
-- "to" lists the points that can be reached in a straight line. The room has no navigation mesh
-- (ignoreNavigation), so every point and line is checked against the furniture when the mod is built
-- (source/counter/net.py). Together they cover the whole floor, around the tables and chairs.
local ROOM = { x = -561.73, y = 918.74, z = 19.96, ax = 0.57353, ay = 0.81917, bx = -0.81880, by = 0.57408 }
-- NET START
local POINTS = {
    { a = -0.40, b = 0.00, to = { 2 } },
    { a = 0.70, b = -0.10, to = { 3, 4, 1, 5 } },
    { a = 1.30, b = 0.10, to = { 4, 2, 5 } },
    { a = 2.40, b = 0.00, to = { 3, 2, 5, 6 } },
    { a = 3.00, b = -0.20, to = { 3, 4, 2 } },
    { a = 2.50, b = 1.10, to = { 4, 25 } },
    { a = 5.60, b = 0.60, to = { 19, 8 } },
    { a = 6.10, b = 1.40, to = { 19, 27, 7 } },
    { a = 8.60, b = 0.60, to = { 10 } },
    { a = 10.20, b = 1.50, to = { 21, 20, 12, 11, 22, 9 } },
    { a = 11.70, b = 2.20, to = { 10, 23, 21, 20, 24, 12, 13, 22 } },
    { a = 12.30, b = 1.60, to = { 10, 23, 21, 24, 11, 13, 22 } },
    { a = 14.20, b = 1.50, to = { 23, 24, 12, 28, 11, 14, 15, 22 } },
    { a = 15.60, b = 1.50, to = { 23, 24, 28, 13, 15 } },
    { a = 16.40, b = 2.20, to = { 23, 24, 28, 13, 14 } },
    { a = 1.27, b = 3.40, to = { 29 } },
    { a = 3.40, b = 3.10, to = { 19, 27, 18, 25 } },
    { a = 5.50, b = 2.60, to = { 19, 30, 20, 27, 17, 26 } },
    { a = 6.59, b = 3.20, to = { 32, 8, 20, 27, 17, 26, 31, 7, 18 } },
    { a = 8.60, b = 2.70, to = { 19, 10, 21, 27, 11, 18 } },
    { a = 10.00, b = 3.10, to = { 10, 20, 12, 11, 22 } },
    { a = 12.30, b = 3.20, to = { 10, 23, 21, 24, 12, 11, 13 } },
    { a = 13.60, b = 3.20, to = { 37, 33, 24, 12, 38, 28, 11, 13, 14, 15, 22 } },
    { a = 14.30, b = 3.00, to = { 37, 23, 33, 12, 38, 28, 11, 13, 14, 15, 22 } },
    { a = 2.80, b = 3.70, to = { 17, 6 } },
    { a = 4.40, b = 4.20, to = { 19, 30, 27, 18 } },
    { a = 5.90, b = 3.50, to = { 19, 8, 20, 17, 26, 18 } },
    { a = 15.40, b = 4.00, to = { 37, 23, 33, 24, 38, 39, 13, 14, 15 } },
    { a = 1.27, b = 4.80, to = { 40, 16, 41 } },
    { a = 4.00, b = 4.80, to = { 26, 18 } },
    { a = 7.30, b = 4.80, to = { 32, 19 } },
    { a = 7.80, b = 5.47, to = { 35, 19, 31 } },
    { a = 14.20, b = 5.30, to = { 37, 50, 23, 24, 38, 28, 39, 46 } },
    { a = 4.26, b = 6.49, to = { 40, 43, 42 } },
    { a = 7.82, b = 6.20, to = { 44, 32 } },
    { a = 11.10, b = 5.90, to = { 45, 48 } },
    { a = 13.50, b = 5.50, to = { 50, 23, 33, 24, 38, 28, 39 } },
    { a = 14.00, b = 6.00, to = { 37, 50, 23, 55, 33, 24, 28, 39, 46 } },
    { a = 15.70, b = 6.10, to = { 37, 50, 51, 55, 56, 33, 38, 28, 46 } },
    { a = 1.30, b = 6.71, to = { 34, 57, 29, 41, 42 } },
    { a = 1.40, b = 7.40, to = { 40, 57, 29, 42 } },
    { a = 2.00, b = 6.80, to = { 40, 34, 41 } },
    { a = 4.44, b = 7.25, to = { 34, 44, 47 } },
    { a = 6.47, b = 6.99, to = { 43, 35, 47 } },
    { a = 10.30, b = 6.70, to = { 48, 36 } },
    { a = 13.50, b = 7.40, to = { 50, 51, 55, 56, 33, 38, 39 } },
    { a = 6.70, b = 7.60, to = { 43, 44, 61 } },
    { a = 10.00, b = 7.90, to = { 49, 45, 54, 36 } },
    { a = 10.98, b = 8.42, to = { 53, 63, 54, 48 } },
    { a = 15.20, b = 8.10, to = { 63, 37, 51, 55, 56, 33, 38, 39, 69, 46 } },
    { a = 16.30, b = 8.30, to = { 50, 55, 56, 39, 46 } },
    { a = 4.30, b = 8.80, to = { 59 } },
    { a = 9.60, b = 9.34, to = { 61, 49 } },
    { a = 12.00, b = 9.00, to = { 49, 63, 48 } },
    { a = 14.70, b = 8.60, to = { 63, 67, 50, 51, 56, 68, 38, 39, 69, 46 } },
    { a = 15.40, b = 9.20, to = { 63, 67, 50, 51, 55, 68, 39, 75, 69, 46 } },
    { a = 1.30, b = 9.63, to = { 40, 58, 41, 70 } },
    { a = 3.19, b = 10.30, to = { 57, 65 } },
    { a = 4.40, b = 9.80, to = { 52, 64 } },
    { a = 7.10, b = 9.50, to = { 61, 66, 62 } },
    { a = 7.77, b = 10.31, to = { 53, 65, 60, 47, 66 } },
    { a = 9.10, b = 10.30, to = { 60 } },
    { a = 13.23, b = 9.89, to = { 49, 67, 50, 54, 74, 55, 56, 68, 69 } },
    { a = 4.40, b = 11.20, to = { 65, 76, 59 } },
    { a = 5.21, b = 11.04, to = { 61, 58, 64 } },
    { a = 7.10, b = 11.40, to = { 61, 60 } },
    { a = 14.00, b = 11.38, to = { 63, 80, 74, 55, 78, 56, 68, 75, 79, 69, 73 } },
    { a = 14.70, b = 11.30, to = { 63, 67, 80, 74, 55, 78, 56, 75, 79, 69 } },
    { a = 15.50, b = 11.10, to = { 63, 67, 50, 80, 74, 55, 78, 56, 68, 75, 79 } },
    { a = 1.40, b = 12.10, to = { 57 } },
    { a = 9.80, b = 12.00, to = { 72 } },
    { a = 10.70, b = 12.30, to = { 71, 74, 78, 77, 73 } },
    { a = 11.20, b = 11.70, to = { 67, 74, 78, 77, 72 } },
    { a = 12.60, b = 12.00, to = { 63, 67, 78, 68, 77, 75, 79, 69, 72, 73 } },
    { a = 15.50, b = 12.30, to = { 67, 80, 74, 78, 56, 68, 79, 69 } },
    { a = 4.10, b = 13.30, to = { 64 } },
    { a = 11.40, b = 13.30, to = { 74, 78, 79, 72, 73 } },
    { a = 13.20, b = 13.10, to = { 67, 74, 68, 77, 75, 79, 69, 72, 73 } },
    { a = 14.60, b = 13.30, to = { 67, 80, 74, 78, 68, 77, 75, 69 } },
    { a = 16.40, b = 13.30, to = { 67, 68, 75, 79, 69 } },
}
-- NET END
local PAUSE_MIN, PAUSE_MAX = 8.0, 18.0
local PASS_DISTANCE = 0.40  -- close enough to a point on a gentle bend: carry on without stopping
local STOP_DISTANCE = 0.20  -- at a sharp corner or the last point: stop there, then turn
local GIVE_WAY = 0.95      -- metres kept clear of V and the other robot
local MIN_TRIP = 4.0       -- a new stop is at least this far away
local PATROL_TICK = 0.15
local TURRET_AIM_DELAY = 1.0 -- let the turrets come down before they start turning

local robotIDs = {}
local robotKeys = {} -- tostring(EntityID.hash) -> true
local robotFriendlyApplied = {}

local turretIDs = {}
local turretInitApplied = {}

local turretsDeployed = false
local deployTimeLeft = 0.0
local refreshTimer = 0.0
local walkers = {}
local patrolTimer = 0.0
local aimEvents = {}
local aimDelay = 0.0
local REFRESH_SECONDS = 0.5

local pendingSpawn = false
local settleFrames = 0

-- EntityID.hash is a 64-bit LuaJIT value. Two equal values are different table keys,
-- so it must be turned into text before it is used to look anything up.
local function entityKey(id)
    local ok, key = pcall(function() return tostring(id.hash) end)
    return ok and key or nil
end

local function setEntityAttitude(entity, groupName, attitudeEnum, invulnerable)
    if not entity then return false end
    local ok = pcall(function()
        local player = Game.GetPlayer()
        if player and entity:GetAttitudeAgent() and player:GetAttitudeAgent() then
            entity:GetAttitudeAgent():SetAttitudeGroup(CName.new(groupName))
            entity:GetAttitudeAgent():SetAttitudeTowards(player:GetAttitudeAgent(), attitudeEnum)
        end
        if invulnerable and StatusEffectHelper then
            StatusEffectHelper.ApplyStatusEffect(entity, TweakDBID.new("BaseStatusEffect.Invulnerable"))
        end
    end)
    return ok
end

-- Robots must be NEUTRAL (not Friendly) so the game allows V to aim/shoot/melee them;
-- Invulnerable keeps them unharmed while OnHit triggers the ceiling turret warning.
local function configureRobot(entity)
    return setEntityAttitude(entity, "neutral", EAIAttitude.AIA_Neutral, true)
end

-- Make a robot forget whoever hit it, so it never fights back.
local function calmRobot(entity)
    setEntityAttitude(entity, "neutral", EAIAttitude.AIA_Neutral, false)
    pcall(function()
        local tracker = entity:GetTargetTrackerComponent()
        if tracker then tracker:ClearThreats() end
    end)
end

-- Turrets stay FRIENDLY so they never open fire on V even when lowered.
local function makeEntityFriendly(entity, invulnerable)
    return setEntityAttitude(entity, "friendly", EAIAttitude.AIA_Friendly, invulnerable)
end

-- The turret's animation graph plays 'open' when SensorDeviceData.isTurnedOn is true and
-- 'close' when it is false. The device itself stays switched OFF, so it cannot detect or shoot.
local function setTurretState(entity, deployed)
    if not entity then return false end
    local ok, err = pcall(function()
        local sensor = AnimFeature_SensorDevice.new()
        sensor.isInitialized = true
        sensor.isCeiling = true
        sensor.isTurnedOn = deployed
        sensor.isDestroyed = false
        sensor.isControlled = false
        sensor.state = 0
        AnimationControllerComponent.ApplyFeature(entity, CName.new("SensorDeviceData"), sensor)
    end)
    if not ok then print("[BrewRobots] Turret state error: " .. tostring(err)) end
    return ok
end

-- Turning towards V uses the game's own turret aiming (the two look-at parts that every
-- security turret has). It only moves the model. Nothing here can make it shoot.
local AIM_PARTS = { "TurretHorizontal", "TurretVertical" }

local function aimTurretAtPlayer(index, entity)
    if aimEvents[index] then return end
    local events = {}
    local ok, err = pcall(function()
        local player = Game.GetPlayer()
        for _, part in ipairs(AIM_PARTS) do
            local evt = LookAtAddEvent.new()
            evt:SetEntityTarget(player, "Chest", Vector4.new(0.0, 0.0, 0.0, 0.0))
            evt:SetStyle(animLookAtStyle.Normal)
            evt.bodyPart = part
            evt.request.transitionSpeed = 60.0
            evt.request.hasOutTransition = true
            evt.request.outTransitionSpeed = 60.0
            evt.request.limits.softLimitDegrees = 360.0
            evt.request.limits.hardLimitDegrees = 360.0
            evt.request.limits.hardLimitDistance = 1000000.0
            evt.request.limits.backLimitDegrees = 360.0
            evt.request.calculatePositionInParentSpace = true
            entity:QueueEvent(evt)
            events[#events + 1] = evt
        end
    end)
    aimEvents[index] = events -- kept even after an error, so it is tried and reported only once
    if not ok then print("[BrewRobots] Turret aim error: " .. tostring(err)) end
end

local function stopAiming()
    for index, events in pairs(aimEvents) do
        local id = turretIDs[index]
        local entity = id and Game.FindEntityByID(id) or nil
        if entity ~= nil then
            for _, evt in ipairs(events) do
                pcall(function() LookAtRemoveEvent.QueueRemoveLookatEvent(entity, evt) end)
            end
        end
    end
    aimEvents = {}
end

local function aimAllTurrets()
    local count = 0
    for index, id in pairs(turretIDs) do
        local entity = Game.FindEntityByID(id)
        if entity ~= nil then
            aimTurretAtPlayer(index, entity)
            count = count + 1
        end
    end
    return count
end

local function setAllTurretsDeployed(deployed)
    turretsDeployed = deployed
    local moved = 0
    for _, id in pairs(turretIDs) do
        local ent = Game.FindEntityByID(id)
        if ent ~= nil and setTurretState(ent, deployed) then
            moved = moved + 1
        end
    end
    return moved
end

local function roomPoint(p)
    return ROOM.x + p.a * ROOM.ax + p.b * ROOM.bx, ROOM.y + p.a * ROOM.ay + p.b * ROOM.by
end

local function randomPause()
    return PAUSE_MIN + math.random() * (PAUSE_MAX - PAUSE_MIN)
end

-- the walking point nearest to a place in the world
local function nearestPoint(pos)
    local best, bestDistance = 1, math.huge
    for i, p in ipairs(POINTS) do
        local x, y = roomPoint(p)
        local d = (pos.x - x) ^ 2 + (pos.y - y) ^ 2
        if d < bestDistance then best, bestDistance = i, d end
    end
    return best
end

local function newWalker(pos)
    return { at = nearestPoint(pos), wait = 3.0 + math.random() * 6.0, visits = {}, blocked = 0 }
end

-- distance from q to the line between two walking points
local function distanceToLeg(q, from, to)
    local ax, ay = roomPoint(POINTS[from])
    local bx, by = roomPoint(POINTS[to])
    local dx, dy = bx - ax, by - ay
    local length = dx * dx + dy * dy
    local t = length > 0.0 and ((q.x - ax) * dx + (q.y - ay) * dy) / length or 0.0
    t = math.max(0.0, math.min(1.0, t))
    return math.sqrt((q.x - ax - t * dx) ^ 2 + (q.y - ay - t * dy) ^ 2)
end

-- shortest way from one point to another, keeping away from the places in "avoid"
local function findPath(from, to, avoid)
    local cost, previous, done = { [from] = 0.0 }, {}, {}
    while true do
        local current
        for i, c in pairs(cost) do
            if not done[i] and (current == nil or c < cost[current]) then current = i end
        end
        if current == nil then return nil end
        if current == to then break end
        done[current] = true
        for _, n in ipairs(POINTS[current].to) do
            local p, q = POINTS[current], POINTS[n]
            local c = cost[current] + math.sqrt((p.a - q.a) ^ 2 + (p.b - q.b) ^ 2) + 0.3
            for _, place in ipairs(avoid) do
                if distanceToLeg(place, current, n) < GIVE_WAY then c = c + 30.0 end
            end
            if cost[n] == nil or c < cost[n] then cost[n], previous[n] = c, current end
        end
    end
    local path = {}
    while to ~= from do
        table.insert(path, 1, to)
        to = previous[to]
    end
    return path
end

-- The next stop: somewhere further away that this robot has visited least, so in time it goes everywhere.
local function chooseStop(w, avoid)
    local best, bestScore
    local here = POINTS[w.at]
    for i, p in ipairs(POINTS) do
        local far = math.sqrt((p.a - here.a) ^ 2 + (p.b - here.b) ^ 2)
        if far >= MIN_TRIP then
            local score = (w.visits[i] or 0) + math.random() * 0.9
            local x, y = roomPoint(p)
            for _, place in ipairs(avoid) do
                if math.sqrt((place.x - x) ^ 2 + (place.y - y) ^ 2) < 2.0 then score = score + 5.0 end
            end
            if best == nil or score < bestScore then best, bestScore = i, score end
        end
    end
    return best
end

local function walkTo(entity, x, y, last)
    local cmd
    local ok, err = pcall(function()
        local dest = NewObject("WorldPosition")
        dest:SetVector4(dest, Vector4.new(x, y, ROOM.z, 1.0))
        local spec = NewObject("AIPositionSpec")
        spec:SetWorldPosition(spec, dest)
        cmd = NewObject("handle:AIMoveToCommand")
        cmd.movementTarget = spec
        cmd.rotateEntityTowardsFacingTarget = false
        cmd.ignoreNavigation = true
        cmd.desiredDistanceFromTarget = 0.1
        cmd.movementType = "Walk"
        cmd.useStart = true
        cmd.useStop = last
        cmd.finishWhenDestinationReached = true
        cmd.alwaysUseStealth = false
        entity:GetAIControllerComponent():SendCommand(cmd)
    end)
    if not ok then
        print("[BrewRobots] Walk error: " .. tostring(err))
        return nil
    end
    return cmd
end

local function stopWalking(w, entity)
    if w.cmd and entity ~= nil then
        pcall(function() entity:GetAIControllerComponent():CancelCommand(w.cmd) end)
    end
    w.cmd = nil
end

-- end this trip; the robot carries on from the nearer end of the line it was on
local function endTrip(w, entity, wait)
    stopWalking(w, entity)
    if w.next and entity ~= nil then
        local pos = entity:GetWorldPosition()
        local ax, ay = roomPoint(POINTS[w.at])
        local bx, by = roomPoint(POINTS[w.next])
        if (pos.x - bx) ^ 2 + (pos.y - by) ^ 2 < (pos.x - ax) ^ 2 + (pos.y - ay) ^ 2 then w.at = w.next end
    end
    w.next, w.path, w.wait, w.blocked = nil, nil, wait, 0
end

local function stopAllWalking()
    for i, w in pairs(walkers) do
        endTrip(w, robotIDs[i] and Game.FindEntityByID(robotIDs[i]) or nil, randomPause())
    end
end

-- where V and the other robot are now, and where the other robot is heading
local function placesToAvoid(me)
    local places = {}
    local ok, player = pcall(Game.GetPlayer)
    if ok and player ~= nil then
        local p = player:GetWorldPosition()
        places[1] = { x = p.x, y = p.y }
    end
    for i, w in pairs(walkers) do
        if i ~= me then
            if w.x then places[#places + 1] = { x = w.x, y = w.y } end
            if w.next then
                local x, y = roomPoint(POINTS[w.next])
                places[#places + 1] = { x = x, y = y }
            end
        end
    end
    return places
end

local function legIsClear(from, to, places)
    for _, place in ipairs(places) do
        if distanceToLeg(place, from, to) < GIVE_WAY then return false end
    end
    return true
end

local function updateWalker(i, dt)
    local entity = robotIDs[i] and Game.FindEntityByID(robotIDs[i]) or nil
    if entity == nil or not robotFriendlyApplied[i] then
        walkers[i] = nil -- not loaded: start again from where it appears
        return
    end
    local pos = entity:GetWorldPosition()
    local w = walkers[i]
    if not w then
        w = newWalker(pos)
        walkers[i] = w
    end
    w.x, w.y = pos.x, pos.y
    if w.cmd then
        w.time = w.time + dt
        local x, y = roomPoint(POINTS[w.next])
        if math.sqrt((pos.x - x) ^ 2 + (pos.y - y) ^ 2) < w.reach then
            w.at, w.next, w.cmd, w.wait = w.next, nil, nil, w.reach == STOP_DISTANCE and 0.4 or 0.0
            w.visits[w.at] = (w.visits[w.at] or 0) + 0.2
            if #w.path == 0 then
                w.visits[w.at] = w.visits[w.at] + 0.8
                w.path, w.wait = nil, randomPause()
            end
        elseif w.time > w.limit then
            endTrip(w, entity, 2.0) -- something is in the way
            return
        end
    end
    if w.cmd or w.wait > 0.0 then
        w.wait = w.wait - dt
        return
    end
    local places = placesToAvoid(i)
    if not w.path then
        local stop = chooseStop(w, places)
        w.path = stop and findPath(w.at, stop, places) or nil
        if not w.path or #w.path == 0 then
            w.path, w.wait = nil, 5.0
            return
        end
    end
    local target = w.path[1]
    local hx, hy = roomPoint(POINTS[w.at])
    local astray = math.sqrt((pos.x - hx) ^ 2 + (pos.y - hy) ^ 2)
    if astray > 0.6 then target = w.at end -- stopped halfway along a line: back to its end first
    if not legIsClear(w.at, target, places) then
        -- give way, then look for another way round
        w.wait = 1.5 + math.random()
        w.blocked = w.blocked + 1
        if w.blocked >= 2 then w.path, w.blocked = nil, 0 end
        return
    end
    if target ~= w.at then table.remove(w.path, 1) end
    local p, q = POINTS[w.at], POINTS[target]
    w.blocked, w.next, w.time = 0, target, 0.0
    w.limit = math.sqrt((p.a - q.a) ^ 2 + (p.b - q.b) ^ 2) / 0.4 + astray / 0.4 + 5.0
    local stopHere = #w.path == 0 or target == w.at
    if not stopHere then
        -- the angle between this line and the next one
        local r = POINTS[w.path[1]]
        local turn = math.abs(math.atan2(r.b - q.b, r.a - q.a) - math.atan2(q.b - p.b, q.a - p.a)) % (2 * math.pi)
        stopHere = math.min(turn, 2 * math.pi - turn) > math.rad(35)
    end
    w.reach = stopHere and STOP_DISTANCE or PASS_DISTANCE
    local x, y = roomPoint(q)
    w.cmd = walkTo(entity, x, y, stopHere)
    if not w.cmd then w.next, w.path, w.wait = nil, nil, 60.0 end
end

local function onBrewRobotAttacked(robotEntity)
    calmRobot(robotEntity)
    deployTimeLeft = DEPLOY_HOLD_SECONDS
    if not turretsDeployed then
        refreshTimer = 0.0
        aimDelay = TURRET_AIM_DELAY
        stopAllWalking()
        local moved = setAllTurretsDeployed(true)
        print("[BrewRobots] BREW robot attacked! Lowering " .. tostring(moved) .. " of " .. tostring(#TURRETS) .. " ceiling turrets (non-firing warning).")
    end
end

local function isOurRobot(entity)
    if not entity then return false end
    local ok, key = pcall(function() return entityKey(entity:GetEntityID()) end)
    return ok and key ~= nil and robotKeys[key] == true
end

local function despawnAll()
    pcall(function()
        local des = Game.GetDynamicEntitySystem()
        if not des then return end
        for _, id in ipairs(robotIDs) do
            if id then des:DeleteEntity(id) end
        end
        for _, id in ipairs(turretIDs) do
            if id then des:DeleteEntity(id) end
        end
        des:DeleteTagged(CName.new(TAG_NAME))
    end)
    stopAiming()
    walkers = {}
    robotIDs = {}
    robotKeys = {}
    robotFriendlyApplied = {}
    turretIDs = {}
    turretInitApplied = {}
    turretsDeployed = false
    deployTimeLeft = 0.0
end

local function spawnAll()
    local des = Game.GetDynamicEntitySystem()
    if not des then
        print("[BrewRobots] DynamicEntitySystem not available.")
        return
    end

    despawnAll()

    local tag = CName.new(TAG_NAME)
    local hasRecord = false
    pcall(function()
        hasRecord = (TweakDB:GetRecord(ROBOT_RECORD_ID) ~= nil)
    end)

    -- 1. Spawn the 2 BREW Orange robots
    for i, cfg in ipairs(ROBOTS) do
        local ok, err = pcall(function()
            local spec = DynamicEntitySpec.new()
            if hasRecord then
                spec.recordID = TweakDBID.new(ROBOT_RECORD_ID)
            else
                spec.templatePath = "brew\\robots\\brew_robot.ent"
            end
            spec.appearanceName = CName.new(ROBOT_APPEARANCE)
            spec.position = Vector4.new(cfg.pos.x, cfg.pos.y, cfg.pos.z, 1.0)
            spec.orientation = EulerAngles.new(0.0, 0.0, cfg.yaw):ToQuat()
            spec.alwaysSpawned = false
            spec.persistState = false
            spec.persistSpawn = false
            spec.tags = { tag }

            local entityID = des:CreateEntity(spec)
            robotIDs[i] = entityID
            robotKeys[entityKey(entityID)] = true
            robotFriendlyApplied[i] = false
        end)
        if not ok then
            print("[BrewRobots] Robot spawn error (" .. cfg.name .. "): " .. tostring(err))
        end
    end

    -- 2. Spawn the 4 BREW Orange retractable ceiling turrets (start hidden/retracted)
    for i, cfg in ipairs(TURRETS) do
        local ok, err = pcall(function()
            local spec = DynamicEntitySpec.new()
            spec.templatePath = TURRET_TEMPLATE
            spec.appearanceName = CName.new(TURRET_APPEARANCE)
            spec.position = Vector4.new(cfg.pos.x, cfg.pos.y, cfg.pos.z, 1.0)
            spec.orientation = EulerAngles.new(cfg.roll, cfg.pitch, cfg.yaw):ToQuat()
            spec.alwaysSpawned = false
            spec.persistState = false
            spec.persistSpawn = false
            spec.tags = { tag }

            local entityID = des:CreateEntity(spec)
            turretIDs[i] = entityID
            turretInitApplied[i] = false
        end)
        if not ok then
            print("[BrewRobots] Turret spawn error (" .. cfg.name .. "): " .. tostring(err))
        end
    end

    print("[BrewRobots] Spawned " .. tostring(#robotIDs) .. " BREW robots + " .. tostring(#turretIDs) .. " ceiling turrets.")
end

local function scheduleSpawn(frames)
    pendingSpawn = true
    settleFrames = frames or 60
end

registerForEvent("onInit", function()
    Observe("PlayerPuppet", "OnGameAttached", function()
        scheduleSpawn(60)
    end)

    Observe("PlayerPuppet", "OnDetach", function()
        despawnAll()
        pendingSpawn = false
        -- Let go of every robot and turret now, before the next save loads. Leftover references that
        -- were cleaned up later, during play, are thought to have crashed the game.
        pcall(function()
            collectgarbage("collect")
            collectgarbage("collect")
        end)
    end)

    -- Trigger ceiling turrets to lower (without firing) whenever either BREW robot is attacked
    Observe("NPCPuppet", "OnHit", function(self, evt)
        if isOurRobot(self) then
            onBrewRobotAttacked(self)
        end
    end)

    -- Support CET "Reload All Mods" while already in-game
    local ok, player = pcall(Game.GetPlayer)
    if ok and player ~= nil then
        scheduleSpawn(15)
    end
end)

registerForEvent("onUpdate", function(dt)
    if pendingSpawn then
        if settleFrames > 0 then
            settleFrames = settleFrames - 1
            return
        end
        local ok, player = pcall(Game.GetPlayer)
        if not ok or player == nil then return end

        pendingSpawn = false
        spawnAll()
        return
    end

    -- Apply neutral attitude & invulnerability to robots once streamed in (allows hits to register)
    for i, id in ipairs(robotIDs) do
        if id and not robotFriendlyApplied[i] then
            local ent = Game.FindEntityByID(id)
            if ent ~= nil then
                if configureRobot(ent) then
                    robotFriendlyApplied[i] = true
                end
            end
        end
    end

    -- Initialize turrets in retracted, friendly, non-firing state once streamed in
    for i, id in ipairs(turretIDs) do
        if id and not turretInitApplied[i] then
            local ent = Game.FindEntityByID(id)
            if ent ~= nil then
                if makeEntityFriendly(ent, true) and setTurretState(ent, turretsDeployed) then
                    turretInitApplied[i] = true
                end
            end
        end
    end

    -- Stroll around the room, except while the turrets are out
    patrolTimer = patrolTimer + (dt or 0.016)
    if patrolTimer >= PATROL_TICK then
        if not turretsDeployed then
            for i = 1, #ROBOTS do updateWalker(i, patrolTimer) end
        end
        patrolTimer = 0.0
    end

    -- Auto-retract turrets after cooldown if no further attacks occur
    if turretsDeployed and deployTimeLeft > 0.0 then
        if aimDelay > 0.0 then
            aimDelay = aimDelay - (dt or 0.016)
            if aimDelay <= 0.0 then
                print("[BrewRobots] Turning " .. tostring(aimAllTurrets()) .. " turrets towards V.")
            end
        end
        -- Hold the turrets down and keep the robots calm while the warning lasts
        refreshTimer = refreshTimer + (dt or 0.016)
        if refreshTimer >= REFRESH_SECONDS then
            refreshTimer = 0.0
            setAllTurretsDeployed(true)
            if aimDelay <= 0.0 then aimAllTurrets() end
            for _, id in pairs(robotIDs) do
                local ent = Game.FindEntityByID(id)
                if ent ~= nil then calmRobot(ent) end
            end
        end
        deployTimeLeft = deployTimeLeft - (dt or 0.016)
        if deployTimeLeft <= 0.0 then
            print("[BrewRobots] Area calm — retracting ceiling turrets.")
            stopAiming()
            setAllTurretsDeployed(false)
        end
    end
end)

registerForEvent("onShutdown", function()
    despawnAll()
end)
