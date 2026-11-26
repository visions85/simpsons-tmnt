-- nes_moves.lua (mod/tools/nes_turtles.py capture): the NES game TMNT II played in FCEUX as a turtle to its first
-- stage's start, a save state there, and from it each move of a list played alone, each frame logged to
-- moves_<name>.bin: the frame, PPUCTRL, the sprite palettes, the sprite table (the $0200 page), the 2 KB of RAM, and
-- the MMC3's bank switches with their cycle in the frame (the banks each sprite line is drawn with). The turtle's
-- health is kept up meanwhile ($0568, as the MiSTer set's "Infinite Health P1").
-- env: NES_OUT (folder), NES_TURTLE (0 Leo, 1 Mike, 2 Don, 3 Raph), NES_AT (the frame the moves start from),
-- NES_MOVES (file: "name frames" then "from to buttons" lines for it, until the next name; buttons A B up down left
-- right start select, joined by +)
-- With NES_SOUNDS set: the sound chip's writes ($4000-$4017) and the sound engine's requests (its entry 803B, the
-- sound's number in A) logged instead, to apu_<name>.txt ("frame cycle register value", "frame request number"); the
-- first hurt sound's request (3B) in a move NES_SWAP_<name> names changed to that sound; a move named safe... with
-- the turtle invincible ($0093, as the MiSTer set's "Invincible P1"), so that it makes no hurt sound
local dir = os.getenv("NES_OUT")
local turtle = tonumber(os.getenv("NES_TURTLE") or "0")
local at = tonumber(os.getenv("NES_AT") or "1640")
local ctrl, frame_start, writes = 0, 0, {}
local sounds = os.getenv("NES_SOUNDS")
local apu, frame_no, sound_move, swapped = nil, 0, "", false
if sounds then
  memory.registerwrite(0x4000, 0x18, function(a, s, v)
    if apu and a ~= 0x4014 and a ~= 0x4016 then
      apu:write(string.format("%d %d %02x %02x\n", frame_no, debugger.getcyclescount() - frame_start, a - 0x4000, v))
    end
  end)
  memory.registerexec(0x803b, 1, function()
    if not apu then return end
    local swap = tonumber(os.getenv("NES_SWAP_" .. sound_move) or "", 16)
    if swap and not swapped and memory.getregister("a") == 0x3b then
      memory.setregister("a", swap)
      swapped = true
    end
    apu:write(string.format("%d request %02x\n", frame_no, memory.getregister("a")))
  end)
end
memory.registerwrite(0x2000, 1, function(a, s, v) ctrl = v end)
memory.registerwrite(0x8000, 2, function(a, s, v)
  if #writes < 250 then table.insert(writes, {debugger.getcyclescount() - frame_start, a, v}) end
end)
local holds = { {200,206,"start"}, {300,306,"start"}, {420,426,"A"} }
if turtle == 1 or turtle == 3 then table.insert(holds, {480,484,"right"}) end
if turtle == 2 or turtle == 3 then table.insert(holds, {500,504,"down"}) end
table.insert(holds, {560,566,"start"})
table.insert(holds, {640,646,"A"})

local function step(t, log, f)
  joypad.set(1, t)
  writes = {}
  frame_start = debugger.getcyclescount()
  emu.frameadvance()
  if log then
    log:write(string.char(math.floor(f / 256) % 256, f % 256, ctrl, 0))
    log:write(ppu.readbyterange(0x3F10, 16))
    log:write(memory.readbyterange(0x0200, 256))
    log:write(memory.readbyterange(0x0000, 0x800))
    log:write(string.char(#writes))
    for _, w in ipairs(writes) do
      local c = math.max(0, math.min(65535, w[1]))
      log:write(string.char(math.floor(c / 256), c % 256, w[2] % 2, w[3]))
    end
  end
end

for f = 1, at do
  local t = {}
  for _, h in ipairs(holds) do if f >= h[1] and f <= h[2] then t[h[3]] = true end end
  step(t, nil, f)
end
local state = savestate.object()
savestate.save(state)

local moves, current = {}, nil
for line in io.lines(os.getenv("NES_MOVES")) do
  local name, n = line:match("^(%a[%w_]*)%s+(%d+)")
  if name then current = { name = name, frames = tonumber(n), holds = {} }; table.insert(moves, current)
  else
    local a, b, buttons = line:match("^(%d+)%s+(%d+)%s+(%S+)")
    if a and current then table.insert(current.holds, {tonumber(a), tonumber(b), buttons}) end
  end
end
for _, m in ipairs(moves) do
  savestate.load(state)
  sound_move, swapped = m.name, false
  local log = nil
  if sounds then apu = io.open(dir .. "/apu_" .. m.name .. ".txt", "w")
  else log = io.open(dir .. "/moves_" .. m.name .. ".bin", "wb") end
  for f = 0, m.frames do
    local t = {}
    for _, h in ipairs(m.holds) do
      if f >= h[1] and f <= h[2] then for b in h[3]:gmatch("[^+]+") do t[b] = true end end
    end
    memory.writebyte(0x0568, 0x55)
    if m.name:find("^safe") then memory.writebyte(0x0093, 0x2b) end
    frame_no = f
    step(t, log, f)
  end
  if log then log:close() end
  if apu then apu:close(); apu = nil end
end
emu.exit()
