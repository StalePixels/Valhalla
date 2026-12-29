-- Sets up a scene for play.sh: V_SET has steps with ; between them, done when the
-- game shows its first place. "P person byte value", "M place byte value",
-- "W word weight", as in the lists of test/rules, and "H place" for the start.
local mem = manager.machine.devices[":maincpu"].spaces["program"]
local at = {}
for l in io.lines(os.getenv("V_MAP")) do
    local n, a = l:match("^_([%w_]+)%s+= %$(%x+) ; addr")
    if n then at[n] = tonumber(a, 16) & 0xffff end
end
local PERSON, WORD, PLACE = at.w + 8, at.w + 808, at.w + 1111
local set = os.getenv("V_SET") or ""
local place, on = tonumber(set:match("H (%d+)") or ""), false
v_mark = mem:install_write_tap(at.w, at.w, "mark", function(_, d) if d == 0x56 then on = true end end)
v_place = mem:install_write_tap(PERSON + 32, PERSON + 32, "place", function(_, d)
    if on and place and d == 71 then
        local h = place
        place = nil
        return h
    end
end)
v_show = mem:install_write_tap(at.request, at.request, "show", function(_, d)
    if not on or d ~= 5 then return end
    on = false
    for k, a, b, c in set:gmatch("(%u) (%d+) (%d+) ?(%d*)") do
        a, b, c = tonumber(a), tonumber(b), tonumber(c)
        if k == "P" then mem:write_u8(PERSON + a * 20 + b - 1, c)
        elseif k == "M" then mem:write_u8(PLACE + a * 18 + b - 1, c)
        elseif k == "W" then mem:write_u8(WORD + a * 3 + 1, b) end
    end
end)
