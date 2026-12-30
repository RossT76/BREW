-- BrewStaff: the people of BREW - Japantown Cafe.
-- Two members of staff behind the food counter and six guests.
-- Each person has an invisible helper ("spot") that plays one of the game's own animations,
-- for example wiping the counter, eating or checking a phone.

local TAG_PEOPLE = "BrewStaff"
local TAG_SPOTS = "BrewStaffSpots"
local FLOOR = 19.96

-- yaw = the direction the person looks in
local PEOPLE = {
    { name = "barista", record = "Character.BREW_Barista", look = "brew_barista", spot = "rag", x = -556.290, y = 936.884, yaw = 145.0 },
    { name = "server", record = "Character.BREW_Server", look = "brew_server", spot = "glass", x = -557.723, y = 937.975, yaw = 145.0 },
    { name = "queue", record = "Character.BREW_Guest_Man", look = "service__vendor_ma__wat_kab_clothingshop_01", spot = "wait", x = -558.739, y = 936.611, yaw = -35.0 },
    { name = "pickup", record = "Character.BREW_Guest_Woman", look = "service__vendor_wa__cct_cpz_food_01", spot = "phone_stand", x = -555.915, y = 934.631, yaw = -35.0 },
    { name = "eat", record = "Character.BREW_Guest_Man", look = "service__vendor_ma__mq023__street_vendor_karim", spot = "burger", x = -565.432, y = 930.723, yaw = 145.0 },
    { name = "chat", record = "Character.BREW_Guest_Woman", look = "service__vendor_wa__std_rcr_clothingshop_01", spot = "lean", x = -566.326, y = 929.444, yaw = -35.0 },
    { name = "phone", record = "Character.BREW_Guest_Woman", look = "service__vendor_wa__wat_nid_clothingshop_01", spot = "phone_sit", x = -563.041, y = 926.655, yaw = -5.0 },
    { name = "tablet", record = "Character.BREW_Guest_Woman", look = "service__vendor_wa__cct_cpz_medic_01", spot = "tablet", x = -568.688, y = 927.768, yaw = -155.0 },
}

local TICK = 0.5
local SETTLE = 1.0       -- both the person and the spot must have been there this long
local START_WAIT = 6.0   -- give an animation this long to start before trying again
local GIVE_UP_AFTER = 5  -- tries in a row, then a long pause
local LONG_WAIT = 60.0
local MAX_DRIFT = 0.35   -- metres from the right place before somebody is put back

local state = {}
local tickTimer = 0.0
local pendingSpawn = false
local settleFrames = 0

local function setUpPerson(entity)
    return pcall(function()
        local player = Game.GetPlayer()
        entity:GetAttitudeAgent():SetAttitudeGroup(CName.new("friendly"))
        entity:GetAttitudeAgent():SetAttitudeTowards(player:GetAttitudeAgent(), EAIAttitude.AIA_Friendly)
        StatusEffectHelper.ApplyStatusEffect(entity, TweakDBID.new("BaseStatusEffect.Invulnerable"))
    end)
end

-- Loaded, alive and with a working AI: playing an animation on anything less can crash the game.
local function ready(entity)
    local ok, result = pcall(function()
        return entity:IsAttached() and not entity:IsDead() and entity:GetAIControllerComponent() ~= nil
    end)
    return ok and result == true
end

local function inAnimation(entity)
    local ok, result = pcall(function() return Game.GetWorkspotSystem():IsActorInWorkspot(entity) end)
    return ok and result == true
end

local function putBack(entity, p)
    pcall(function()
        local pos = entity:GetWorldPosition()
        if math.sqrt((pos.x - p.x) ^ 2 + (pos.y - p.y) ^ 2) > MAX_DRIFT or math.abs(pos.z - FLOOR) > MAX_DRIFT then
            Game.GetTeleportationFacility():Teleport(entity, Vector4.new(p.x, p.y, FLOOR, 1.0), EulerAngles.new(0.0, 0.0, p.yaw))
        end
    end)
end

local function play(entity, spot)
    return pcall(function()
        Game.GetWorkspotSystem():PlayInDeviceSimple(spot, entity, false, "workspot", "", "", 0, gameWorkspotSlidingBehaviour.PlayAtResourcePosition)
    end)
end

local function updatePerson(i, dt)
    local s, p = state[i], PEOPLE[i]
    if not s then return end
    local entity = s.person and Game.FindEntityByID(s.person) or nil
    local spot = s.spot and Game.FindEntityByID(s.spot) or nil
    if entity == nil or spot == nil or not ready(entity) then
        s.here, s.wait, s.tries, s.setUp, s.missed = 0.0, 0.0, 0, false, false -- not loaded: start again next time
        return
    end
    s.here = s.here + dt
    if not s.setUp then s.setUp = setUpPerson(entity) end
    if s.here < SETTLE then return end
    if inAnimation(entity) then
        s.tries, s.missed = 0, false
        return
    end
    s.wait = s.wait - dt
    if s.wait > 0.0 then return end
    -- The game can say "no" for a moment between two moves, so look twice before starting again.
    if s.tries == 0 and s.started and not s.missed then
        s.missed = true
        return
    end
    putBack(entity, p)
    local ok, err = play(entity, spot)
    if not ok and not s.reported then
        s.reported = true
        print("[BrewStaff] Animation error (" .. p.name .. "): " .. tostring(err))
    end
    s.started, s.missed = true, false
    s.tries = s.tries + 1
    s.wait = START_WAIT
    if s.tries >= GIVE_UP_AFTER then
        s.tries, s.wait = 0, LONG_WAIT
    end
end

local function deleteTagged(tag)
    pcall(function() Game.GetDynamicEntitySystem():DeleteTagged(CName.new(tag)) end)
end

-- The spots are only deleted at the next start: removing one while somebody still uses it is not safe.
local function removePeople()
    for _, s in pairs(state) do
        pcall(function() Game.GetDynamicEntitySystem():DeleteEntity(s.person) end)
    end
    deleteTagged(TAG_PEOPLE)
    state = {}
end

local function create(p, isPerson)
    local id
    local ok, err = pcall(function()
        local spec = DynamicEntitySpec.new()
        if isPerson then
            spec.recordID = TweakDBID.new(p.record)
            spec.appearanceName = CName.new(p.look)
        else
            spec.templatePath = "brew\\npc\\ws_" .. p.spot .. ".ent"
        end
        spec.position = Vector4.new(p.x, p.y, FLOOR, 1.0)
        spec.orientation = EulerAngles.new(0.0, 0.0, p.yaw):ToQuat()
        spec.alwaysSpawned = false
        spec.persistState = false
        spec.persistSpawn = false
        spec.tags = { CName.new(isPerson and TAG_PEOPLE or TAG_SPOTS) }
        id = Game.GetDynamicEntitySystem():CreateEntity(spec)
    end)
    if not ok then print("[BrewStaff] Could not add " .. p.name .. ": " .. tostring(err)) end
    return id
end

local function spawnAll()
    removePeople()
    deleteTagged(TAG_SPOTS)
    local count = 0
    for i, p in ipairs(PEOPLE) do
        local hasRecord = false
        pcall(function() hasRecord = TweakDB:GetRecord(p.record) ~= nil end)
        if hasRecord then
            local spot = create(p, false)
            local person = create(p, true)
            state[i] = { person = person, spot = spot, here = 0.0, wait = 0.0, tries = 0, setUp = false }
            if person then count = count + 1 end
        else
            print("[BrewStaff] " .. p.record .. " is missing. Is zz_BREW_Staff.yaml installed?")
        end
    end
    print("[BrewStaff] Added " .. tostring(count) .. " of " .. tostring(#PEOPLE) .. " people.")
end

local function scheduleSpawn(frames)
    pendingSpawn = true
    settleFrames = frames
end

registerForEvent("onInit", function()
    Observe("PlayerPuppet", "OnGameAttached", function() scheduleSpawn(90) end)
    Observe("PlayerPuppet", "OnDetach", function()
        removePeople()
        pendingSpawn = false
    end)
    -- Support CET "Reload All Mods" while already in-game
    local ok, player = pcall(Game.GetPlayer)
    if ok and player ~= nil then scheduleSpawn(60) end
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
    tickTimer = tickTimer + (dt or 0.016)
    if tickTimer < TICK then return end
    local elapsed = tickTimer
    tickTimer = 0.0
    for i = 1, #PEOPLE do updatePerson(i, elapsed) end
end)

registerForEvent("onShutdown", removePeople)
