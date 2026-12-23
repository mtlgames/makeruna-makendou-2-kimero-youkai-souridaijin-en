-- Playtest cheat for player 1's fights: full energy on every frame, and a foe who falls after a hit or two. No warp, real input only.
--   play.py SESSION --rom build/makendou2_en.sfc --script tools/debug/god.lua [--state work/states/scene4.mss]
-- $0804 / $0864 = energy of side 1 / 2 (docs/re/engine.md); the same place in the fight loop as warp.lua's GOD.
local wram = emu.memType.snesWorkRam
local function r16(a) return emu.read(a, wram) | emu.read(a + 1, wram) << 8 end
local function w16(a, v) emu.write(a, v & 0xFF, wram); emu.write(a + 1, v >> 8, wram) end
L.on_exec(0x00AAFB, 0x00AAFB, function()
  w16(0x0804, emu.read(0x0D01, wram) << 10)
  if r16(0x0864) > 0x0800 then w16(0x0864, 0x0800) end
end)
