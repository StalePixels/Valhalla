-- Plays a list of test/rules on the Next with a pinned seed, and writes the state
-- at each order as test/rules/ours.c does. The harness runs it as its probe.
local pinesy = ...
local m = manager.machine
local mem = m.devices[":maincpu"].spaces["program"]
local out = assert(io.open(os.getenv("V_LOG"), "w"))
out:setvbuf("line")
local at = {}
for l in io.lines(os.getenv("V_MAP")) do
    local n, a = l:match("^_([%w_]+)%s+= %$(%x+) ; addr")
    if n then at[n] = tonumber(a, 16) & 0xffff end
end
local list = {}
for l in io.lines(os.getenv("V_LIST")) do list[#list + 1] = l end
local tape = io.open(os.getenv("V_TAPE"), "rb"):read("a")
local count, next_order, done = tonumber(os.getenv("V_SALT")) * 1000, 1, false
local W, O = at.w, at.o
local PERSON, WORD, PLACE = W + 8, W + 8 + 800, W + 8 + 800 + 303
local TAIL = PLACE + 82 * 18 + 40 + 160         -- here, before, food_out

local function hex(tag, a, n)
    local t = {}
    for i = 0, n - 1 do t[#t + 1] = string.format("%02x", mem:read_u8(a + i)) end
    out:write(tag, " ", table.concat(t), "\n")
end
local function state()
    hex("P", PERSON + 20, 780)
    hex("M", PLACE + 18, 1458)
    hex("W", WORD + 3, 300)
    hex("S", at.standing, 32)
    hex("L", at.lying, 32)
    local n = mem:read_u8(at.people)
    hex("A", at.present + 1, n > 0 and n - 1 or 0)
    out:write("H ", mem:read_u8(TAIL), " fo ", mem:read_u8(TAIL + 2), " n ", count, "\n")
end

local started = false
-- shuffle() writes seed twice, low byte first; step() writes it too, from its own code
local cpu = m.devices[":maincpu"].state
local function inside(name, size)
    local pc = cpu["PC"].value
    return pc >= at[name] and pc < at[name] + size
end
local pinned
v_seed = mem:install_write_tap(at.seed, at.seed + 1, "seed", function(a, d)
    if not started or not inside("shuffle", 80) then return end
    if a == at.seed then
        count = count + 1
        pinned = (count * 40503 + 12345) & 0xffff
        return pinned & 255
    end
    return pinned >> 8
end)
v_ready = mem:install_write_tap(at.line_ready, at.line_ready, "ready", function()
    if started then return 1 end
end)
v_row = mem:install_write_tap(at.request, at.request, "row", function(_, d)
    if not started or d ~= 1 then return end
    local p = mem:read_u16(at.request + 7)
    local s = ""
    for i = 0, 31 do
        local c = mem:read_u8(p + i)
        if c == 0 then break end
        s = s .. string.char(c)
    end
    out:write(string.format("T %-32s\n", s))
end)
local function order()
    out:write("ORDER\n")
    state()
    local l
    while true do
        l = list[next_order]
        next_order = next_order + 1
        if not l then
            done = true
            out:write("DONE\n")
            out:close()
            m:exit()
            return
        end
        local k, a, b, c = l:match("^(%u) (%d+) ?(%d*) ?(%d*)")
        a, b, c = tonumber(a), tonumber(b), tonumber(c)
        if k == "P" then mem:write_u8(PERSON + a * 20 + b - 1, c)
        elseif k == "M" then mem:write_u8(PLACE + a * 18 + b - 1, c)
        elseif k == "W" then mem:write_u8(WORD + a * 3 + 1, b)
        elseif k == "F" then mem:write_u8(TAIL + 2, a)
        else break end
    end
    out:write("CMD ", l, "\n")
    local p = at.tokens
    local function put(kind, word, number)
        mem:write_u8(p, kind)
        mem:write_u8(p + 1, word)
        mem:write_u16(p + 2, number)
        p = p + 4
    end
    for t in l:gmatch("%S+") do
        if t:sub(1, 1) == "+" then break end
        if t:sub(1, 1) == "#" then
            local v = tonumber(t:sub(2)) & 0xffff
            put(255, v >> 8, v)
        else
            put(tape:byte(40630 + 11 * (tonumber(t) - 1) + 11), tonumber(t), 0)
        end
    end
    put(0, 0, 0)
end
-- parse() clears the order first
v_order = mem:install_write_tap(O, O, "order", function(_, d)
    if started and not done and d == 0 and inside_parse() then order() end
end)
function inside_parse()                         -- from parse, or from a memset that it calls
    if inside("parse", 60) then return true end
    local sp = cpu["SP"].value
    for i = 0, 12, 2 do
        local r = mem:read_u16(sp + i)
        if r >= at.parse and r < at.parse + 60 then return true end
    end
    return false
end
-- another start: the first write of your place
local place = tonumber(os.getenv("H") or "")
v_place = mem:install_write_tap(PERSON + 32, PERSON + 32, "place", function(_, d)
    if started and place and d == 71 then
        local h = place
        place = nil
        return h
    end
end)
-- the game starts when rules_start writes its mark
v_mark = mem:install_write_tap(W, W, "mark", function(_, d)
    if d == 0x56 then
        started = true
    end
end)
