-- Recon survey from a cold boot (docs/re/engine.md). Vars, all optional:
--   SCENE=0..14     the first cutscene ($01:9800) plays this scene instead
--   STAGE=1..10     skip the title ($00:A05C) and start story mode at this stage; CUT=1 keeps the scene before it
--   GOD=1           player 1 never loses energy; WIN=N: the opponent's energy is emptied N frames after each round starts
--   emu.py rom/<dump> --out D --frames 3000 --script tools/debug/survey.lua --var STAGE=3
local wram = emu.memType.snesWorkRam
local function w(a, v) emu.write(a, v, wram) end
local scene_done, stage_done = false, false
L.on_exec(0x019800, 0x019800, function()
  if STAGE and not stage_done then w(0x0EAB, 11) return end
  if scene_done or not SCENE then return end
  scene_done = true
  w(0x0EAB, SCENE)
  L.log(string.format("f%d scene %d", L.frame, SCENE))
end)
L.on_exec(0x00A05C, 0x00A05C, function()
  if stage_done or not STAGE then return end
  stage_done = true
  w(0x10021, 1)
  w(0x10020, CUT and 0 or 1)
  w(0x0789, 0)
  w(0x078C, STAGE)
  L.log(string.format("f%d stage %d", L.frame, STAGE))
end)
