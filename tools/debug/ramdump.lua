-- Dump main RAM at frame DUMP_AT (default 10) to DUMP_TO (default "ram.bin" in the run's folder), then stop.
--   emu.py ... --script tools/debug/ramdump.lua --var DUMP_AT=30 --var "DUMP_TO='C:/.../ram.bin'"
local at = DUMP_AT or 10
L.on_frame(function(n)
    if n == at then
        L.dump_ram(DUMP_TO or "ram.bin")
        L.shot("ram")
        L.stop()
    end
end)
