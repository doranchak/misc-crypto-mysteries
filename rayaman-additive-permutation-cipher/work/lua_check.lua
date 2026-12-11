-- Optional cross-check (not run in this analysis): decrypt the posted hex with the author's
-- original generator file under LuaJIT / Lua 5.1.
-- usage (from the report folder): luajit work/lua_check.lua source/rayaman_bin_numbers_random.lua
local randomGen = dofile(arg[1])
local hex = "937C997484388EB95AAA78927EB26482B18C9A2AA3A3843B87A08D6EAF9B6B4B54737BA0448CBF7060776C468D7C839F4FB484A38B7E6C5B529063A9AE2584BE736656C4AAA26E49928B58749D656F35"
local n = #hex / 2
local rand = randomGen:newND(1, n, 1)
local out, keys = {}, {}
for i = 1, n do
  local k = rand:nextInt()
  keys[#keys + 1] = k
  out[#out + 1] = string.char(tonumber(hex:sub(2 * i - 1, 2 * i), 16) - k)
end
print(table.concat(out))
print(table.concat(keys, " "))
local r6 = randomGen:newND(1, 6, 1)
local h = {}
for i = 1, 6 do h[#h + 1] = r6:nextInt() end
print("Hint 3 additives (expect 1 5 6 4 3 2): " .. table.concat(h, " "))
