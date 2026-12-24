-- Human QA hook (humanqa.py --hook tools/debug/textlog.lua): names the strings on screen in each report.
-- Watches work/qa/strings.tsv (id, file offset; made by tools/tour.py) by file offset, like COVER in warp.lua,
-- so it sees DMA and every bank mirror. ROOT (project root, trailing slash) is set by humanqa.py.
local want, spans = {}, {}
for line in io.lines(ROOT .. "work/qa/strings.tsv") do
  local at = tonumber(line:match("\t(%x+)"), 16)
  want[at], spans[at >> 12] = true, true
end
for span in pairs(spans) do
  emu.addMemoryCallback(function(at)
    if want[at] then L.log(string.format("TEXT %06X f%d", at, L.frame)) end
  end, emu.callbackType.read, span << 12, (span << 12) + 0xFFF, emu.cpuType.snes, emu.memType.snesPrgRom)
end
