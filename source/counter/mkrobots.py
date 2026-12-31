import json,re,sys,subprocess; sys.path.insert(0,'/tmp/c'); import layout as Y
q='/home/claude/brew/bin/x64/plugins/cyber_engine_tweaks/mods/BrewRobots/init.lua'; s=subprocess.run(['git','-C','/home/claude/brew','show','b8a5f20:'+q[len('/home/claude/brew/'):]],capture_output=True,text=True,check=True).stdout; n=json.load(open('/tmp/c/net.json')); P,A=n['pts'],n['adj']
near=lambda a,b:min(range(len(P)),key=lambda i:(P[i][0]-a)**2+(P[i][1]-b)**2)
st=[(near(14.0,11.4),55.0),(near(9.1,1.4),-35.0)]
rows='\n'.join('    { a = %.2f, b = %.2f, to = { %s } },'%(p[0],p[1],', '.join(map(str,a))) for p,a in zip(P,A))
a=s.index('-- Patrol points, in metres'); b=s.index('local PAUSE_MIN')
s=s[:a]+'''-- Walking points, in metres from the back right corner of the room:
-- "a" runs along the back wall, "b" runs from the back wall towards the street.
-- "to" lists the points that can be reached in a straight line. The room has no navigation mesh
-- (ignoreNavigation), so every point and line is checked against the furniture when the mod is built
-- (source/counter/net.py). Together they cover the whole floor, around the tables and chairs.
local ROOM = { x = -561.73, y = 918.74, z = 19.96, ax = 0.57353, ay = 0.81917, bx = -0.81880, by = 0.57408 }
-- NET START
local POINTS = {
'''+rows+'\n}\n-- NET END\n'+s[b:] if 'NET START' not in s else re.sub(r'local POINTS = \{\n.*?\n\}\n-- NET END',lambda m:'local POINTS = {\n'+rows+'\n}\n-- NET END',s,flags=re.S)
if 'local GIVE_WAY' not in s:
    s=re.sub(r'local ARRIVE_DISTANCE = .*\n','local PASS_DISTANCE = 0.40  -- close enough to a point on a gentle bend: carry on without stopping\nlocal STOP_DISTANCE = 0.20  -- at a sharp corner or the last point: stop there, then turn\nlocal GIVE_WAY = 0.95      -- metres kept clear of V and the other robot\nlocal MIN_TRIP = 4.0       -- a new stop is at least this far away\n',s); s=re.sub(r'local WALK_TIMEOUT = .*\n','',s); s=s.replace('local PATROL_TICK = 0.5','local PATROL_TICK = 0.15')
    a=s.index('local function newWalker()'); b=s.index('local function walkTo('); s=s[:a]+'''-- the walking point nearest to a place in the world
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

'''+s[b:]
    s=s.replace('local function walkTo(entity, x, y)','local function walkTo(entity, x, y, last)').replace('cmd.desiredDistanceFromTarget = 0.3','cmd.desiredDistanceFromTarget = 0.1').replace('cmd.useStop = true','cmd.useStop = last')
    a=s.index('local function stopAllWalking()'); b=s.index('local function onBrewRobotAttacked'); s=s[:a]+'''-- end this trip; the robot carries on from the nearer end of the line it was on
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

'''+s[b:]
    s=s.replace('-- The robots stroll between fixed points on the open floor and stop at each one for a while.','-- The robots walk all over the cafe, around the tables and chairs, and stop here and there for a while.\n-- They give way to V and to each other.')
for (i,yaw),nm in zip(st,('BREW_Robot_1_Greeter','BREW_Robot_2_Vending')):
    x,y,_=Y.world(*P[i]); s,k=re.subn(r'(name = "'+nm+r'",\n\s*pos = \{ )x = [-\d.]+, y = [-\d.]+',lambda m:m.group(1)+f'x = {x:.2f}, y = {y:.2f}',s); assert k==1
    s,k=re.subn(r'(name = "'+nm+r'",[^}]*\},\n\s*yaw = )[-\d.]+',lambda m:m.group(1)+f'{yaw}',s); assert k==1
open(q,'w',newline='\n').write(s); print('written',len(P),'points; robots start at',[P[i] for i,_ in st])
