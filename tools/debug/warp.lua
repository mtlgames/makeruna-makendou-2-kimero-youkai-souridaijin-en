-- Debug tool: from a cold boot, land on any scene of tools/debug/scenes.tsv, or show any string in the game's own box.
--   emu.py ROM --out D --script tools/debug/warp.lua --var "SCENE='win3'" --frames 6000 --smoke
--   options, each --var NAME=..: PAGE=n (stop at the scene's nth message box), HOLD=n (run n frames past the scene),
--   PICTURES=1 (log every packed picture the game unpacks),
--   GOD=1 (player 1 keeps full energy), PAGES=1 (f<frame>.png of every message box and fight call), LEVEL=0..3,
--   COVER='strings.tsv' (id, file offset: log "TEXT <offset>" when the game reads a string there, for textcover.py)
-- String viewers, one shot per string, from one cold boot; VIEW='1A 40' limits the ids:
--   messages (docs/re/strings.tsv: quotes, scenes, extra mode), intro, ending_text, staff (the messages without a box),
--   windows (menus), calls (fight names and calls)
-- Every step hangs on the game's own code, not on frame counts. A scene is reached when its `at` code ran, or its
-- nth message box (`page`) or fight call (`call`) was drawn; SCENE_OK also needs the RAM flag of scenes.tsv.
-- Addresses: docs/re/engine.md.
local wram, vram, prg = emu.memType.snesWorkRam, emu.memType.snesVideoRam, emu.memType.snesPrgRom
local function r(a) return emu.read(a, wram) end
local function w(a, v) emu.write(a, v, wram) end
local function w16(a, v) w(a, v & 0xFF); w(a + 1, v >> 8) end
local STARTKEY, AKEY = 0x10, 0x80 -- in $A5 / $A4 (new presses, pad 1); pad 2 is $A7 / $A6

-- Scene fields
--   cut       cutscene 0-E; stage: story fight 1-9, quotes first if `quotes`
--   title, menu, config (row, "" = just the list), debug: stay on that screen
--   versus    versus mode; row: open that row of player 1's list ("" = none); go: start the fight; com: player 2 is the computer
--   all       the hidden ninth fighter and stage are unlocked (X Y A B X Y A B on the title)
--   extra     the hidden extra mode (Select x8 on the title); row as above
--   finish    how each round ends: "win", "perfect", "lose", "timeup", "draw"; rounds: rounds already won (default 1)
--   side      "left" or "right": the fight's view at that end of the stage
--   exp       experience given before the round ends; press: "pause" or "join" during the round
--   answer    "yes" or "no" on the continue screen
--   at, nth, page, call, wait (frames to stay on after it)
local S = {
  title  = { title = true, at = 0x01C83B, wait = 90 },
  menu   = { menu = true, at = 0x01D31E, wait = 40 },
  config = { config = "", at = 0x01D501, wait = 40 },
  debug_scenes = { debug = true, at = 0x01D102, wait = 20 },
  versus = { versus = true, row = "", at = 0x01DADF, wait = 60 },
  extra  = { extra = true, row = "", at = 0x01DCB9, wait = 60 },
  vs_before = { versus = true, go = true, quotes = true, page = 2, wait = 20 },
  vs_fight = { versus = true, go = true, call = 0x17, wait = 10 },
  vs_win = { versus = true, go = true, finish = "win", at = 0x01C6A6, wait = 20 },
  vs_lose = { versus = true, go = true, finish = "lose", at = 0x01C6A6, wait = 20 },
  vs_tally = { versus = true, go = true, finish = "win", rounds = 0, call = 0x1F, wait = 40 },
  vs_join = { versus = true, go = true, com = true, press = "join", call = 0x1E, wait = 30 },
  extra_before = { extra = true, go = true, page = 1, wait = 20 },
  extra_end = { extra = true, go = true, finish = "lose", page = 1, wait = 20 },
  pause   = { stage = 1, press = "pause", call = 0x1D, wait = 20 },
  round1   = { stage = 1, call = 0x12, wait = 30 },
  round2   = { stage = 1, finish = "win", rounds = 0, call = 0x14, wait = 30 },
  round3   = { stage = 1, finish = "draw", rounds = 0, call = 0x15, wait = 30 },
  ippon    = { stage = 1, finish = "win", rounds = 0, call = 0x0A, wait = 30 },
  perfect  = { stage = 1, finish = "perfect", rounds = 0, call = 0x0C, wait = 30 },
  timeup   = { stage = 1, finish = "timeup", rounds = 0, call = 0x0A, wait = 30 },
  draw     = { stage = 1, finish = "draw", rounds = 0, call = 0x0B, wait = 30 },
  tally    = { stage = 1, finish = "perfect", rounds = 0, call = 0x11, wait = 50 },
  levelup  = { stage = 1, finish = "win", rounds = 0, exp = 200, call = 0x19, wait = 20 },
  continue = { stage = 1, finish = "lose", page = 2, wait = 40 },
  continue_yes = { stage = 1, finish = "lose", answer = "yes", page = 3, wait = 20 },
  continue_no  = { stage = 1, finish = "lose", answer = "no", page = 3, wait = 20 },
  ending   = { stage = 9, finish = "win", page = 2, wait = 20 }, -- the last win runs on into scene A
  -- numbers at their widest
  levelup_high = { stage = 1, finish = "win", rounds = 0, exp = 9000, level = 9, call = 0x19, wait = 20 },
  vs_streak = { versus = true, go = true, call = 0x17, wait = 60, poke = { 0x018230, { 0x0D1D, 0x0D7D } } },
  vs_tally_high = { versus = true, go = true, finish = "win", rounds = 0, call = 0x1F, wait = 40, poke = { 0x00B6A7, { 0x0D1C, 0x0D7C } } },
  -- whole modes without input, for tools/tour.py: every round is won, quotes and scenes play at their own pace
  story = { stage = 1, quotes = true, finish = "win", rounds = 0, last = 0x95, wait = 60 }, -- 95 = THE END, stays up
  extra_run = { extra = true, go = true, quotes = true, finish = "win", last = 0x95, wait = 60 },
}
for i = 0, 3 do S["cfg_set" .. i] = { config = "", at = 0x01D501, nth = 20, wait = 20, settings = i } end
for i, name in ipairs({ "level", "time", "keys", "sound", "stereo" }) do
  S["cfg_" .. name] = { config = i - 1, at = 0x01D501, wait = 60 }
end
for i, name in ipairs({ "me", "foe", "keys", "handicap", "com", "stage", "time", "mode", "stereo" }) do
  S["vs_" .. name] = { versus = true, row = i - 1, at = 0x01DADF, wait = 60 }
end
for _, i in ipairs({ 2, 4, 7 }) do -- the stages with Japanese signs (docs/re/graphics.md)
  for _, side in ipairs({ "left", "right" }) do
    S["sign" .. i .. "_" .. side] = { stage = i, side = side, at = 0x00AAFB, nth = 150, wait = 2 }
  end
end
S.vs_me_all ={ versus = true, all = true, row = 0, at = 0x01DADF, wait = 60 }
S.vs_stage_all = { versus = true, all = true, row = 5, at = 0x01DADF, wait = 60 }
for i = 1, 9 do
  S["before" .. i] = { stage = i, quotes = true, page = 3, wait = 20 }
  S["fight" .. i] = { stage = i, call = 0x17, wait = 60 }
  S["win" .. i] = { stage = i, finish = "win", page = 1, wait = 20 }
  S["lose" .. i] = { stage = i, finish = "lose", page = 1, wait = 20 }
end
for i = 0, 14 do S[string.format("scene%X", i)] = { cut = i, page = 1, wait = 20 } end
for _, i in ipairs({ 2, 3, 5, 6, 8, 0xB }) do S[string.format("scene%X", i)] = { cut = i, at = 0x019800, wait = 200 } end
S.tenasure = { cut = 1, page = 21, wait = 80 }   -- 天晴
S.mai = { cut = 1, page = 14, wait = 60 }        -- みか(ん) on the crate
S.staff_makenpo = { cut = 0xD, page = 23, wait = 60 } -- the book in his hand
S.oshimai = { cut = 0xC, page = 4, wait = 60 }   -- おしまい
S.messages = { extra = true, go = true, viewer = "messages" }
for name, cut in pairs({ intro = 0, ending_text = 0xC, staff = 0xD }) do -- full-screen text: shown in its own scene
  S[name] = { cut = cut, viewer = "messages", own = name:match("^%a+") }
end
S.windows = { debug = true, viewer = "windows" }
S.calls = { stage = 1, viewer = "calls" }

local s = S[SCENE]
if not s then error("warp.lua: no scene " .. tostring(SCENE)) end
local reached, hits, flag_was = false, 0, nil
local pages = s.finish and -99 or 0 -- boxes drawn; with `finish`, only those after the fight count

-- English build (4 MiB): is the message's sheet of tiles (tools/english.py) whole in video memory? Every id at $00:F2F3.
local bad_sheet = false
local function check_sheet()
  local id, win = r(0x07FD), r(0x07C9)
  if emu.read(0x7FD7, prg) ~= 0x0C or (win ~= 0x1F and win ~= 0x26 and win ~= 0x27 and win ~= 0x2C) then return end
  for i = 0, 0xFFF do
    if emu.read(0xD000 + i, vram) ~= emu.read(0x200000 + id * 0x1000 + i, prg) then
      bad_sheet = true
      return L.log(string.format("BAD SHEET %02X byte %03X f%d", id, i, L.frame))
    end
  end
  L.log(string.format("SHEET %02X ok", id))
end

local function land(why)
  if reached or bad_sheet then return end
  reached = L.frame
  L.log(string.format("REACHED %s f%d (%s)", SCENE, L.frame, why))
end
local function once(at, fn)
  local done = false
  L.on_exec(at, at, function() if not done then done = true; fn() end end)
end

-- Main loop entry $00:A05C: $0EAF skips the story before the title, $0EAD opens the scene list,
-- $7F:0021 skips title and menu, $7F:0020 the scene before a fight
once(0x00A05C, function()
  local fighting = s.stage or s.versus or s.extra
  if s.cut then return end
  w(0x0EAF, 1)
  if not fighting then return end
  w(0x10021, 1)
  w(0x10020, 1)
  w(0x078C, s.stage or 1)
  w(0x078A, LEVEL or 1); w(0x10009, LEVEL or 1)
  w(0x0D1E, LEVEL or 1); w(0x0D7E, LEVEL or 1)
  w(0x0D17, 0); w(0x0D77, (s.stage or s.extra or s.com) and 1 or 0)
  local mode = s.versus and (s.com and 5 or 1) or 4 -- bit 0 versus, bits 1-2 the computer plays side 1 / 2
  w(0x0789, mode); w(0x1000A, mode) -- the lists reload it from $7F:000A
  w(0x0EAE, s.extra and 1 or 0)
  if s.all then w(0x10022, 1) end
end)
if s.cut then once(0x019800, function() w(0x0EAB, s.cut) end) end
if s.debug then L.on_exec(0x00A158, 0x00A158, function() w(0x0EAD, 1) end) end

-- Title and menus: write the new-press byte just before the game reads it
if not s.title then L.on_exec(0x01C83B, 0x01C83B, function() w(0xA5, STARTKEY) end) end
if s.config or s.debug then
  L.on_exec(0x01D31E, 0x01D31E, function() w(0x0A8A, s.config and 2 or 0); w(0xA5, STARTKEY) end)
end
-- a list row opens when A is pressed on it: `turn` = top of the list's loop, `read` = its button test
local function open_row(turn, read, row)
  local n = 0
  L.on_exec(turn, turn, function() if n < 30 then w(0x0A8C, row) end end)
  L.on_exec(read, read, function()
    n = n + 1
    if n == 20 then w(0xA4, AKEY) end
  end)
end
if type(s.config) == "number" then open_row(0x01D4E4, 0x01D501, s.config); s.nth = 20 end
if type(s.row) == "number" then
  if s.extra then open_row(0x01DC7D, 0x01DCB9, s.row) else open_row(0x01DAA3, 0x01DADF, s.row) end
  s.nth = 20
end
if s.go then
  L.on_exec(0x01D8DF, 0x01D8DF, function() w(0x0A8E, 0x80); w(0x0A8F, 0x80) end) -- both players: ready
  L.on_exec(0x01DA43, 0x01DA43, function() w(0x0A8E, 0x80) end)
end
if (s.stage or s.versus) and not s.quotes then L.on_exec(0x01C0C9, 0x01C0C9, function() w(0x0A8E, 0x80) end) end

-- Fights: $0804 / $0864 energy (0 ends the round), $0788 clock, $0816 experience, $0D18 / $0D78 rounds won
if s.finish then
  L.on_exec(0x00ADE2, 0x00ADE2, function()
    pages = 0
    if s.rounds ~= 0 then w(s.finish == "lose" and 0x0D78 or 0x0D18, 1) end
    if s.exp then w16(0x0816, s.exp) end
    if s.level then w(0x0815, s.level) end
    if s.finish == "win" then w16(0x0804, 0x2000); w16(0x0864, 0)
    elseif s.finish == "perfect" then w16(0x0864, 0)
    elseif s.finish == "lose" then w16(0x0804, 0); w16(0x0864, 0x2000)
    else
      w16(0x0804, 0x2000); w16(0x0864, s.finish == "draw" and 0x2000 or 0x1000)
      w(0x0788, 0)
    end
  end)
end
if s.extra and s.finish then L.on_exec(0x01C18A, 0x01C18A, function() w(0xA5, STARTKEY) end) end -- leave the box before the fight
if s.press then
  local n = 0
  L.on_exec(0x00AB54, 0x00AB54, function()
    n = n + 1
    if n == 60 then w(s.press == "join" and 0xA7 or 0xA5, STARTKEY) end
  end)
end
if s.poke then
  L.on_exec(s.poke[1], s.poke[1], function() for _, a in ipairs(s.poke[2]) do w(a, 99) end end)
end
if s.settings then -- difficulty, time, sound and the magic button (L or R), just before the summary draws them
  L.on_exec(0x00F5F5, 0x00F5F5, function()
    w(0x078A, s.settings); w(0x0788, ({ 30, 60, 99, 0x80 })[s.settings + 1]); w(0x1001F, s.settings % 2)
    w16(0x0825, s.settings % 2 == 0 and 0x0020 or 0x0010)
  end)
end
if s.side then -- scroll speed, 4 pixels a frame; the game stops at the stage's ends
  L.on_exec(0x018493, 0x018493, function() w16(emu.getState()["cpu.d"] + 0x45, s.side == "left" and 0xFC00 or 0x0400) end)
end
if GOD then L.on_exec(0x00AAFB, 0x00AAFB, function() w16(0x0804, r(0x0D01) << 10) end) end
if s.answer then
  L.on_exec(0x01C714, 0x01C714, function() -- one frame of the countdown ($81 = seconds left)
    if s.answer == "yes" then w(0xA5, STARTKEY) else w(0x0A80, 0); w(0x0A81, 0) end
  end)
end

-- Message boxes ($07FD = id) and fight calls ($07B7 = id * 2)
local shots = {} -- PAGES: frames to shoot
if PAGES then L.on_frame(function(n) if shots[n] then L.shot(string.format("f%06d.png", n)) end end) end
if not s.viewer then
  L.on_exec(0x00F2F3, 0x00F2F3, function()
    check_sheet()
    if r(0x07FD) == 0 then return end -- blanks the box
    pages = pages + 1
    L.log(string.format("MSG %02X page %d f%d", r(0x07FD), pages, L.frame))
    shots[L.frame + 6] = true
    if pages == (PAGE or s.page) or r(0x07FD) == s.last then land("message box " .. pages) end
  end)
  L.on_exec(0x01901A, 0x01901A, function()
    L.log(string.format("CALL %02X f%d", r(0x07B7) >> 1, L.frame))
    if r(0x07B7) >> 1 ~= 0x21 and r(0x07B7) >> 1 ~= 0x0D then shots[L.frame + 6] = true end -- these two wipe
    if r(0x07B7) >> 1 == s.call then land("fight call") end
  end)
end

-- String viewers: keep the state from the moment the game draws its own string, reload it for each id
if s.viewer then
  local list, k, base, due = {}, 0, nil, nil
  local function wanted(id) return type(VIEW) ~= "string" or (" " .. VIEW .. " "):find(" " .. id .. " ", 1, true) end
  if s.viewer == "messages" then
    for line in L.read_file(ROOT .. (STRINGS or "docs/re/strings.tsv")):gmatch("[^\r\n]+") do
      local id, _, _, fonts = line:match("^(%x%x)\t(%x+)\t(%d+)\t(%S+)")
      local own = fonts and not fonts:match("^kana") and fonts or nil
      local blank = id == "00" or id == "84" -- these two only clear the box
      if id and not blank and wanted(id) and own == s.own then list[#list + 1] = { id = id, fonts = fonts } end
    end
  else
    local boxes = " 1F 26 27 2A 2C " -- windows that only frame a message
    for i = 0, s.viewer == "windows" and 0x2B or 0x21 do
      local id = string.format("%02X", i)
      if wanted(id) and not (s.viewer == "windows" and boxes:find(id, 1, true)) then list[#list + 1] = { id = id } end
    end
  end
  if #list == 0 then error("viewer: no strings") end

  -- font sets as $00:F006 loads them: [bytes][VRAM word][ROM address] until 0
  local function rom16(o) return emu.read(o, prg) | emu.read(o + 1, prg) << 8 end
  local function load_font(set, at)
    local bank = (emu.read(0x17F9 + set, prg) & 0x7F) * 0x8000
    local p = rom16(0x18A9 + set) & 0x7FFF -- the list is in bank 0, the glyphs in `bank`
    while rom16(p) ~= 0 do
      local src, dst = bank + (rom16(p + 4) & 0x7FFF), (at + rom16(p + 2)) * 2
      for i = 0, rom16(p) - 1 do emu.write(dst + i, emu.read(src + i, prg), vram) end
      p = p + 6
    end
  end
  local SETS = { s1 = 0x1C, s2 = 0x1E, s3 = 0x20, s4 = 0x22, s5 = 0x24 } -- the rest is set 8 + 2 * fighter
  local function window_of(row) -- extra mode, scenes, fight quotes
    return row.fonts == "kana" and 0x2C or row.fonts:match("s%d") and 0x26 or 0x1F
  end
  local function fonts(row) -- codes 0000, 0200, 0280 = VRAM words 6000, 7000, 7400
    local at = 0x6000
    for f in row.fonts:gmatch("[^,]+") do
      if SETS[f] then load_font(SETS[f], 0x6000)
      elseif f:match("^c%d$") then load_font(tonumber(f:sub(2)) * 2 + 8, at) end
      at = at == 0x6000 and 0x7000 or 0x7400
    end
  end

  local ready = {} -- font list -> state with those fonts in VRAM (copying them for each message is slow)
  local function open()
    local row = list[k + 1]
    if s.viewer == "messages" and not s.own and not ready[row.fonts] then
      ready[row.fonts] = string.format("%sviewer_%s.mss", OUT, row.fonts:gsub("%W", "_"))
      fonts(row)
      return L.save_state(ready[row.fonts], open)
    end
    k, due = k + 1, nil
  end
  local function start()
    if base then return end
    base = OUT .. "viewer.mss"
    L.save_state(base, open)
  end
  local function drawn()
    if k == 0 or due then return end
    L.log(string.format("SHOW %s %s f%d", s.viewer, list[k].id, L.frame)) -- "TEXT" is COVER's
    due = L.frame + 6
  end
  if s.viewer == "messages" then
    local at = s.own and 0x019FD7 or 0x01C15D -- a few instructions before the call of $00:F000 (docs/skill-gotchas.md)
    L.on_exec(at, at, start)
    local function ids()
      if k == 0 then return end
      if not s.own then w(0x07C9, window_of(list[k])) end
      w(0x07FD, tonumber(list[k].id, 16))
    end
    L.on_exec(0x00F080, 0x00F080, ids) -- the English build reads them here, the original at $00:F097 and $00:F2EE
    L.on_exec(0x00F097, 0x00F097, ids)
    L.on_exec(0x00F2EE, 0x00F2EE, ids)
    L.on_exec(0x00F2F3, 0x00F2F3, function() if k > 0 and not due then check_sheet() end; drawn() end)
  elseif s.viewer == "windows" then
    L.on_exec(0x01D0BA, 0x01D0BA, start)
    L.on_exec(0x00F097, 0x00F097, function()
      if k > 0 then w(0x07C9, tonumber(list[k].id, 16)); drawn() end
    end)
  else
    L.on_exec(0x00AA07, 0x00AA07, start) -- just before the round's 勝負！
    L.on_exec(0x01901A, 0x01901A, function() -- runs once per half; the second half keeps id and place
      if k == 0 or due then return end
      for a = 0x10400, 0x104BF do w(a, 0) end -- wipe the round number ($7F:0100 = the text map)
      w16(0x07B7, tonumber(list[k].id, 16) * 2); w16(0x07B9, 0x0314)
      drawn()
    end)
  end
  L.on_frame(function(n)
    if not due or n < due then return end
    due = nil
    L.shot(string.format("%s_%s.png", s.viewer, list[k].id))
    if k < #list then L.load_state(ready[list[k + 1].fonts] or base, open) else land(#list .. " strings") end
  end)
end

if TRAP then -- "START-END ..." file offsets, END not included: log every piece of code that reads there (tools/trap.py)
  local seen = {}
  for a, b in TRAP:gmatch("(%x+)-(%x+)") do
    emu.addMemoryCallback(function(addr)
      local c = emu.getState()
      local pc = c["cpu.k"] << 16 | c["cpu.pc"]
      if not seen[pc] then seen[pc] = true; L.log(string.format("TRAP pc=%06X read file %06X", pc, addr)) end
    end, emu.callbackType.read, tonumber(a, 16), tonumber(b, 16) - 1, emu.cpuType.snes, prg)
  end
end

if COVER then
  local want, spans = {}, {} -- one callback per 4 KB that holds strings: also sees DMA and every bank mirror
  for hex in L.read_file(ROOT .. COVER):gmatch("\t(%x+)") do
    local at = tonumber(hex, 16)
    want[at], spans[at >> 12] = true, true
  end
  for span in pairs(spans) do
    emu.addMemoryCallback(function(at)
      if want[at] then want[at] = nil; L.log(string.format("TEXT %06X f%d", at, L.frame)) end
    end, emu.callbackType.read, span << 12, (span << 12) + 0xFFF, emu.cpuType.snes, prg)
  end
end

if PICTURES then -- log every packed picture the game unpacks: file offset and tile count (docs/re/graphics.md)
  local seen = {}
  L.on_exec(0x008788, 0x008788, function()
    local at = (r(0x0E04) & 0x7F) << 15 | (r(0x0E03) & 0x7F) << 8 | r(0x0E02)
    local line = string.format("PICTURE %06X x%d", at, r(0x0E01) << 8 | r(0x0E00))
    if not seen[line] then seen[line] = true; L.log(line) end
  end)
end

if s.at then
  L.on_exec(s.at, s.at, function()
    hits = hits + 1
    if hits == (s.nth or 1) then land(string.format("%06X", s.at)) end
  end)
end

L.on_frame(function(n)
  if SCENE_FLAG and reached then
    local ok = r(SCENE_FLAG & 0x1FFFF) == SCENE_VAL
    if ok ~= flag_was then L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. n) end
    flag_was = ok
  end
  if reached and n - reached >= (HOLD or s.wait or 2) then
    L.log(string.format("RAM EAB=%02X 78C=%02X 789=%02X 7C9=%02X 7FD=%02X D18=%02X D78=%02X 7B5=%02X A8A=%02X A8C=%02X 78B=%02X EAE=%02X 7B7=%02X",
      r(0xEAB), r(0x78C), r(0x789), r(0x7C9), r(0x7FD), r(0xD18), r(0xD78), r(0x7B5), r(0xA8A), r(0xA8C), r(0x78B), r(0xEAE), r(0x7B7)))
    L.stop()
  end
end)
