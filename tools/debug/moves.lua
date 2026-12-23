-- Every move of both fighters, to look for writing on their sprites. Runs next to warp.lua, once the fight has begun:
--   emu.py build/makendou2_en.sfc --out D --script tools/debug/warp.lua --script tools/debug/moves.lua
--          --var "SCENE='fight5'" --var HOLD=7000 --var LEVEL=3 --frames 12000
-- The computer plays both sides, energy and magic never run out, the clock stands still. Each time the game sends sprite
-- tiles it has not sent before, logs "TILES <source> <bytes>" and shoots the screen (m<frame>.png, at most one in 4 frames).
local wram, mem = emu.memType.snesWorkRam, emu.memType.snesMemory
local function r(a) return emu.read(a, wram) end
local function r16(a) return r(a) | r(a + 1) << 8 end
local function w16(a, v) emu.write(a, v & 0xFF, wram); emu.write(a + 1, v >> 8, wram) end
local magic, seen, due, last = {}, {}, nil, -4
L.on_exec(0x00AAFB, 0x00AAFB, function() -- one frame of the fight
  emu.write(0x0788, 0x80, wram)
  for side = 0, 0x60, 0x60 do
    emu.write(0x0D17 + side, 1, wram)
    w16(0x0804 + side, r(0x0D01 + side) << 10)
    magic[side] = math.max(magic[side] or 0, r16(0x0812 + side))
    w16(0x0812 + side, magic[side])
  end
end)
L.on_write(0x420B, 0x420B, function(_, value)
  for ch = 0, 7 do
    if value & (1 << ch) ~= 0 then
      local b = 0x4300 + ch * 16
      local to = emu.getState()["ppu.vramAddress"]
      if emu.read(b + 1, mem) == 0x18 and to >= 0x4000 and to < 0x6000 then
        local src = emu.read(b + 4, mem) << 16 | emu.read(b + 3, mem) << 8 | emu.read(b + 2, mem)
        local n = emu.read(b + 6, mem) << 8 | emu.read(b + 5, mem)
        local key = string.format("%06X %04X", src, n)
        if not seen[key] then
          seen[key] = true
          L.log("TILES " .. key .. " f" .. L.frame)
          due = due or L.frame + 2
        end
      end
    end
  end
end)
L.on_frame(function(n)
  if due and n >= due and n >= last + 4 then
    L.shot(string.format("m%06d.png", n))
    last, due = n, nil
  end
end)
