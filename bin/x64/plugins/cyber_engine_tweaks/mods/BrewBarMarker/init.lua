-- BrewBarMarker: Registers a persistent Bar minimap & world map marker at BREW
-- and ensures the BREW Fast Travel point (FastTravelPoints.BrewBar) is available once registered.

local BAR_POS = { x = -566.2972, y = 936.9171, z = 21.20 }
local FT_RECORD = "FastTravelPoints.BrewBar"

local barPinID = nil
local pendingSetup = false
local settleFrames = 0

local function unregisterBarPin()
    if barPinID ~= nil then
        pcall(function()
            local ms = Game.GetMappinSystem()
            if ms then
                ms:UnregisterMappin(barPinID)
            end
        end)
        barPinID = nil
    end
end

local function registerBarPin()
    if barPinID ~= nil then return end
    local ok, err = pcall(function()
        local ms = Game.GetMappinSystem()
        if not ms then return end

        local data = MappinData.new()
        data.mappinType = TweakDBID.new("Mappins.DefaultStaticMappin")
        data.variant = gamedataMappinVariant.ServicePointBarVariant
        data.visibleThroughWalls = false

        local pos = Vector4.new(BAR_POS.x, BAR_POS.y, BAR_POS.z, 1.0)
        barPinID = ms:RegisterMappin(data, pos)
    end)
    if not ok then
        print("[BrewBarMarker] RegisterMappin error: " .. tostring(err))
    end
end

local function ensureFastTravelEnabled()
    pcall(function()
        local fts = Game.GetScriptableSystemsContainer():Get("FastTravelSystem")
        if not fts then return end
        local pts = fts:GetFastTravelPoints()
        if not pts then return end
        local targetId = TweakDBID.new(FT_RECORD)
        for _, pt in ipairs(pts) do
            if pt and pt:GetPointRecord() == targetId then
                if not pt:IsValid() then return end
                local req = RegisterFastTravelPointRequest.new()
                req.pointData = pt
                req.requesterID = GetPlayer():GetEntityID()
                fts:QueueRequest(req)
                break
            end
        end
    end)
end

local function scheduleSetup(frames)
    pendingSetup = true
    settleFrames = frames or 45
end

registerForEvent("onInit", function()
    Observe("PlayerPuppet", "OnGameAttached", function()
        barPinID = nil
        scheduleSetup(45)
    end)

    Observe("PlayerPuppet", "OnDetach", function()
        unregisterBarPin()
        pendingSetup = false
    end)

    -- Handle CET "Reload All Mods" while already in-game
    local ok, player = pcall(Game.GetPlayer)
    if ok and player ~= nil then
        scheduleSetup(15)
    end
end)

registerForEvent("onUpdate", function()
    if not pendingSetup then return end
    if settleFrames > 0 then
        settleFrames = settleFrames - 1
        return
    end
    local ok, player = pcall(Game.GetPlayer)
    if not ok or player == nil then return end

    pendingSetup = false
    registerBarPin()
    ensureFastTravelEnabled()
end)

registerForEvent("onShutdown", function()
    unregisterBarPin()
end)
