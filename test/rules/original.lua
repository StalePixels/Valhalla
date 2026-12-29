-- The original on a 48K Spectrum in MAME, with a pinned random seed. start() puts
-- the bytes of the tape into memory as the loader does and starts the game. With
-- V_LIST it plays that list and writes the text, the figure commands and the state
-- to V_LOG, as ours.c does. With V_WORDS it types the lines of that file and writes
-- the words that the game finds.
local HERE = tonumber(os.getenv("H") or "")
m=manager.machine; mem=m.devices[":maincpu"].spaces["program"]
K={}
local rows={[0]={"CAPS","Z","X","C","V"},{"A","S","D","F","G"},{"Q","W","E","R","T"},{"1","2","3","4","5"},{"0","9","8","7","6"},{"P","O","I","U","Y"},{"ENTER","L","K","J","H"},{" ","SYM","M","N","B"}}
for r=0,7 do for b=0,4 do K[rows[r][b+1]]=m.ioport.ports[":LINE"..r]:field(1<<b) end end
LOG=io.open(os.getenv("V_LOG"),"w"); LOG:setvbuf("line")
function log(...) LOG:write(table.concat({...}," ").."\n") end
function wait(n) for _=1,n do coroutine.yield() end end
function press(n,...) local t={...}; for _,k in ipairs(t) do K[k]:set_value(1) end; wait(n); for _,k in ipairs(t) do K[k]:clear_value() end; wait(n) end
function typ(s,n) for c in s:gmatch(".") do if c==";" then press(n or 4,"SYM","O") else press(n or 4,c=="\n" and "ENTER" or c) end end end
function ppc() return mem:read_u16(23621) end
function start()
 wait(110); press(6,"ENTER"); typ("X53349\n",5); wait(20)
 local f=io.open(os.getenv("V_TAPE"),"rb"); local d=f:read("a"); f:close()
 for i=0,12184 do mem:write_u8(0xd066+i,d:byte(7248+i)) end
 local P=23755
 for i=0,28479 do mem:write_u8(P+i,d:byte(19464+i)) end
 local e=P+28481; mem:write_u8(e-1,0x80)
 mem:write_u16(23627,P+0x5021); mem:write_u16(23641,e); mem:write_u8(e,0x0d); mem:write_u8(e+1,0x80)
 for _,a in ipairs{23643,23645,23649,23651,23653} do mem:write_u16(a,e+2) end   -- K_CUR,CH_ADD.. WORKSP,STKBOT,STKEND
 mem:write_u16(23643,e); mem:write_u8(23693,0); mem:write_u8(23695,0); mem:write_u8(23624,0)
 if HERE then mem:write_u8(P+0x5021+3785+8+12,HERE) end
 typ("G9800\n",5)
end
function run(f)
 co=coroutine.create(function() f(); log("DONE"); LOG:close(); m:exit() end)
 sub=emu.add_machine_frame_notifier(function() if coroutine.status(co)=="dead" then return end local ok,e=coroutine.resume(co); if not ok then log("ERR",e); m:exit() end end)
end

if os.getenv("V_WORDS") then
local L={} for l in io.lines(os.getenv("V_WORDS")) do L[#L+1]=l end
local cpu=m.devices[":maincpu"].state
fadtap=mem:install_read_tap(0xd2b3,0xd2b3,"fad",function(o,d) if cpu["PC"].value<0x4000 then return 0 end end)
run(function() start(); while ppc()~=4010 do wait(1) end
 for _,l in ipairs(L) do
  mem:write_u8(0xd2b3,0); for i=0,63 do mem:write_u8(0xd2dd+i,i<#l and l:byte(i+1) or 0) end
  mem:write_u8(0xd2b5,#l); mem:write_u8(0xd2b6,#l)
  for _=1,3 do K["ENTER"]:set_value(1); local n=0; repeat wait(1); n=n+1 until mem:read_u8(0xd2b5)==0 or n>12; wait(2); K["ENTER"]:clear_value(); wait(6); if mem:read_u8(0xd2b5)==0 then break end end
  local s=l.." ="
  if mem:read_u8(0xd2b5)~=0 then s=s.." ?"..mem:read_u8(0xd2b5) else local a=0xd361
   while mem:read_u8(a+2)~=0 and a<0xd450 do local c,k=mem:read_u8(a+2),mem:read_u8(a+4); if c==255 then s=s.." #"..mem:read_u16(a+3) elseif k~=255 then s=s.." "..k end a=a+5 end end
  log(s) end end)

else
local V=23755+0x5021
local LINES={[5021]=1,[4070]=1,[4105]=1,[5142]=1,[5312]=1,[8100]=1}
local count=tonumber(os.getenv("V_SALT") or "0")*1000
local cmds={} for l in io.lines(os.getenv("V_LIST")) do cmds[#cmds+1]=l end
local ci,waiting,passes=1,true,0
local cpu=m.devices[":maincpu"].state
local function item(ch) local a=mem:read_u16(23627)
 while mem:read_u8(a)~=0x80 do local c=mem:read_u8(a); local k=c>>5
  if c==ch then return a end
  if k==3 then a=a+6 elseif k==7 then a=a+19 elseif k==5 then local b=a+1; while mem:read_u8(b)<128 do b=b+1 end; a=b+6 else a=a+3+mem:read_u16(a+1) end end end
local function hx(a,n) local t={} for i=0,n-1 do t[#t+1]=string.format("%02x",mem:read_u8(a+i)) end return table.concat(t) end
local FO
local function state()
 log("P",hx(V+3785+8,780)); log("M",hx(V+4573+8,1458)); log("W",hx(V+3477+8,300))
 local s,l={},{} for i=0,31 do s[#s+1]=string.format("%02x",mem:read_u8(V+6240+10+i*2)); l[#l+1]=string.format("%02x",mem:read_u8(V+6240+10+64+i*2)) end
 log("S",table.concat(s)); log("L",table.concat(l))
 local a=item(0x41); log("A",a and hx(a+3,mem:read_u16(a+1)) or ""); local h=item(0x68)
 log("H",mem:read_u16(h+3),"fo",mem:read_u16(FO+2),"n",count) end
local on,finished=false,false
local function line(p)
 if p==15 then local a=item(0x58); local n=mem:read_u16(a+1); local t={}; for i=0,n-1 do t[#t+1]=mem:read_u8(a+3+i) end
   local c=t[1]; if c~=1 and c~=18 and c~=19 then if c==3 then t[6]=nil end; log("g "..table.concat(t," ")) end return end
 if p==100 then log("ORDER"); state()
  local c; while true do c=cmds[ci]; ci=ci+1; if not c then break end
   local wa,wb=c:match("^W (%d+) (%d+)"); if wa then mem:write_u8(V+3477+8+(tonumber(wa)-1)*3+1,tonumber(wb)); goto more end
   local f=c:match("^F (%d+)"); if f then mem:write_u8(FO,0); mem:write_u8(FO+1,0); mem:write_u8(FO+2,tonumber(f)); mem:write_u8(FO+3,0); goto more end
   local k,a,b,v=c:match("^([PM]) (%d+) (%d+) (%d+)"); if not k then break end
   mem:write_u8(V+(k=="P" and 3785 or 4573)+8+(tonumber(a)-1)*(k=="P" and 20 or 18)+tonumber(b)-1,tonumber(v)) ::more:: end
  if not c then finished=true; return end
  log("CMD "..c); local a=0xd361; local np
  for w in c:gmatch("%S+") do
   local k,cl=0,0
   if w:sub(1,1)=="+" then np=tonumber(w:sub(2)); break
   elseif w:sub(1,1)=="#" then local v=tonumber(w:sub(2)); mem:write_u8(a+2,255); mem:write_u8(a+3,v&255); mem:write_u8(a+4,v>>8)
   else k=tonumber(w); mem:write_u8(a+2,mem:read_u8(V+646+8+(k-1)*11+10)); mem:write_u8(a+3,0); mem:write_u8(a+4,k) end
   a=a+5 end
  mem:write_u8(a+2,0); mem:write_u8(a+4,0)
  if np then waiting=false; passes=np end end end
local lo
ppctap=mem:install_write_tap(23621,23622,"ppc",function(o,d) if not on then return end if o==23621 then lo=d else line(lo+256*d) end end)
local S
seedtap=mem:install_write_tap(23670,23671,"seed",function(o,d) local pc=cpu["PC"].value
 if on and pc>=0x1e4f and pc<=0x1e62 and LINES[ppc()] then
  if o==23670 and ppc()==8100 then log("PASS"); state(); if not waiting then if passes==0 then waiting=true end; passes=passes-1 end end
  if o==23670 then count=count+1; S=(count*40503+12345)%65536; return S&255 else return S>>8 end end end)
fadtap=mem:install_read_tap(0xd2b3,0xd2b3,"fad",function(o,d) local pc=cpu["PC"].value; if on and pc<0x4000 then return waiting and 1 or 0 end end)
rowtap=mem:install_write_tap(0xd2bd,0xd2bd,"row",function() if on and (ppc()==5020 or ppc()==5010 or ppc()==5016) then
  local t={} for i=0,31 do local c=mem:read_u8(V+6+608+i); t[#t+1]=string.char(c) end log("T",table.concat(t)) end end)
run(function() -- the game starts when BASIC reaches line 9800
 start(); 
 local a=V while true do local c=mem:read_u8(a); local k=c>>5
  if k==5 and mem:read_u8(a)==0xa6 and mem:read_u8(a+1)==0xef then FO=a+2; break end
  if k==3 then a=a+6 elseif k==7 then a=a+19 elseif k==5 then local b=a+1; while mem:read_u8(b)<128 do b=b+1 end; a=b+6 else a=a+3+mem:read_u16(a+1) end end
 on=true
 local n,last=0,0
 while not finished do wait(1); n=n+1; if ppc()==last then n=n+0 else last=ppc() end
  if mem:read_u8(23610)~=255 then log("ERROR",mem:read_u8(23610),"line",ppc()); return end
  if n>25000 then log("SLOW",ppc()); return end end end)

end
