-- Writes how many ticks the game makes in a second, at 50 Hz and at 60 Hz (V_60=1).
local m = manager.machine
local mem, io_ = m.devices[":maincpu"].spaces["program"], m.devices[":maincpu"].spaces["io"]
local at
for l in io.lines(os.getenv("V_MAP")) do
    at = at or tonumber(l:match("^outside_c__clock%s+= %$(%x+)") or "", 16)
end
at = at & 0xffff
local t0, c0
v_frame = emu.add_machine_frame_notifier(function()
    local t = emu.time()
    if os.getenv("V_60") and t > 14 and not v_done then
        v_done = true
        io_:write_u8(0x243b, 5)
        io_:write_u8(0x253b, io_:read_u8(0x253b) | 4)
    end
    if t > 16 then
        -- shuffle() adds 0x0100, so the low byte alone counts ticks
        local c = mem:read_u8(at)
        if not t0 then t0, c0, v_n = t, c, 0 end
        v_n = v_n + ((c - c0) & 255)
        c0 = c
        if t > 26 and not v_said then
            v_said = true
            print(string.format("harness: expect pace %.1f ticks a second %s", v_n / (t - t0), math.abs(v_n / (t - t0) - 50) < 2 and "MATCH" or "DIFFERENT"))
        end
    end
end)
