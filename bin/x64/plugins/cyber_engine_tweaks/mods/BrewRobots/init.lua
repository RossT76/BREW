-- BrewRobots: Spawns two custom BREW Orange Communication Robots and four BREW Orange
-- retractable ceiling turrets inside BREW - Japantown Cafe.
-- When either BREW robot is attacked, all 4 ceiling turrets lower/deploy as a warning
-- and follow V WITHOUT opening fire, then retract back into the ceiling after 20s of calm.
-- The robots stroll between fixed points on the open floor and stop at each one for a while.

local TAG_NAME = "BrewRobots"
local ROBOT_RECORD_ID = "Character.BREW_Robot"
local ROBOT_APPEARANCE = "brew_robot"
local TURRET_TEMPLATE = "brew\\turrets\\brew_ceiling_turret.ent"
local TURRET_APPEARANCE = "brew_orange"
local DEPLOY_HOLD_SECONDS = 20.0

local ROBOTS = {
    {
        name = "BREW_Robot_1_Greeter",
        pos = { x = -560.50, y = 932.20, z = 19.96 },
        yaw = 145.0, -- facing the front entrance doors
    },
    {
        name = "BREW_Robot_2_Vending",
        pos = { x = -556.80, y = 929.50, z = 19.96 },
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

-- Patrol points, in metres from the back right corner of the room:
-- "a" runs along the back wall, "b" runs from the back wall towards the street.
-- Each robot has its own lane, so they never cross. The room has no navigation mesh, so they walk in
-- straight lines (ignoreNavigation) and every point and line must be clear of walls and furniture.
local ROOM = { x = -561.73, y = 918.74, z = 19.96, ax = 0.57353, ay = 0.81917, bx = -0.81880, by = 0.57408 }
local PATROLS = {
    { { a = 11.7, b = 6.7 }, { a = 14.2, b = 6.6 }, { a = 14.2, b = 9.8 }, { a = 10.6, b = 9.8 }, { a = 10.4, b = 6.4 } },
    { { a = 11.6, b = 2.6 }, { a = 15.0, b = 2.6 }, { a = 8.0, b = 3.0 }, { a = 4.0, b = 2.6 } },
}
local PAUSE_MIN, PAUSE_MAX = 8.0, 18.0
local ARRIVE_DISTANCE = 0.7
local WALK_TIMEOUT = 25.0 -- blocked for this long: give up and pick another point
local PATROL_TICK = 0.5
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

local function newWalker()
    return { point = 1, wait = 3.0 + math.random() * 6.0 }
end

local function walkTo(entity, x, y)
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
        cmd.desiredDistanceFromTarget = 0.3
        cmd.movementType = "Walk"
        cmd.useStart = true
        cmd.useStop = true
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

local function stopAllWalking()
    for i, w in pairs(walkers) do
        stopWalking(w, robotIDs[i] and Game.FindEntityByID(robotIDs[i]) or nil)
        w.wait = randomPause()
    end
end

local function updateWalker(i, dt)
    local entity = robotIDs[i] and Game.FindEntityByID(robotIDs[i]) or nil
    if entity == nil or not robotFriendlyApplied[i] then
        walkers[i] = nil -- not loaded: start again from its own spot
        return
    end
    local w = walkers[i]
    if not w then
        w = newWalker()
        walkers[i] = w
    end
    if w.cmd then
        w.time = w.time + dt
        local pos = entity:GetWorldPosition()
        local x, y = roomPoint(PATROLS[i][w.point])
        local arrived = math.sqrt((pos.x - x) ^ 2 + (pos.y - y) ^ 2) < ARRIVE_DISTANCE
        if arrived or w.time > WALK_TIMEOUT then
            if not arrived then stopWalking(w, entity) end
            w.cmd = nil
            w.wait = randomPause()
        end
        return
    end
    w.wait = w.wait - dt
    if w.wait > 0.0 then return end
    -- Next stop: one step along the lane in either direction. The points form a loop.
    local points = PATROLS[i]
    local step = math.random() < 0.7 and 1 or -1
    w.point = (w.point - 1 + step) % #points + 1
    w.time = 0.0
    w.cmd = walkTo(entity, roomPoint(points[w.point]))
    if not w.cmd then w.wait = 60.0 end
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
