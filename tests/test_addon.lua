-- Integration test for addon.luau with fake Pleamar APIs.
-- Run with: lua5.4 tests/test_addon.lua
local E = dofile("engine.luau")

local root = os.tmpname()
os.remove(root)
os.execute("mkdir -p '" .. root .. "'")
local home = root .. "/home"
local data = root .. "/data"
local xdg = home .. "/.config"

local function shq(s) return "'" .. tostring(s):gsub("'", "'\\''") .. "'" end
local function write(path, text)
    os.execute("mkdir -p " .. shq(path:match("^(.*)/[^/]*$") or "."))
    local f = assert(io.open(path, "w"))
    f:write(text)
    f:close()
end
local function read(path)
    local f = io.open(path, "r")
    if not f then return nil end
    local t = f:read("*a"); f:close(); return t
end

-- fake Pleamar globals
local fixture = {
    ink = "#fef6f1", faint = "#f5f9fa", mint = "#fff2ea", mintlo = "#ffd2b7",
    minthi = "#fff6f0", onmint = "#10161a", tint = "#204d5c", panel = "#296377",
    deep = "#122a33", off = "#51727d", alert = "#ebc3b7", wink = "#fef6f1",
}
fact = {}
for role, hex in pairs(fixture) do
    local r, g, b = E.hex_to_rgb(hex)
    fact["pal_" .. role .. "_r"] = r
    fact["pal_" .. role .. "_g"] = g
    fact["pal_" .. role .. "_b"] = b
end

local function env(name)
    if name == "HOME" then return home end
    return nil
end

sys = {
    ask = function(what, arg)
        if what == "env" then return env(arg) end
        if what == "files.folder" then return data end
        error("unexpected ask: " .. tostring(what))
    end,
    call = function(what, name, text)
        assert(what == "files.write")
        write(data .. "/" .. name, text)
    end,
}

run = function(program, args, cb)
    local out = ""
    local code = 0
    if program == "mkdir" then
        code = os.execute("mkdir -p " .. shq(args[2])) and 0 or 1
        code = (code == true or code == 0) and 0 or 1
    elseif program == "cp" then
        code = os.execute("cp " .. shq(args[1]) .. " " .. shq(args[2]))
        code = (code == true or code == 0) and 0 or 1
    elseif program == "mv" then
        code = os.execute("mv " .. shq(args[1]) .. " " .. shq(args[2]))
        code = (code == true or code == 0) and 0 or 1
    elseif program == "cat" then
        out = read(args[1]) or ""
        code = out ~= "" and 0 or 1
    elseif program == "awww" then
        out = "image: /tmp/wall.jpg\n"
    else
        error("unexpected run: " .. tostring(program))
    end
    if cb then cb(out, code) end
end

on = function() end
after = function(_, fn) fn() end
require = function(name) return dofile(name .. ".luau") end

-- foreign files: kitty must be preserved, gimp must be replaced (force)
write(xdg .. "/kitty/themes/pleamar.conf", "foreign kitty\n")
write(xdg .. "/GIMP/3.2/gimp.css", "foreign gimp\n")

dofile("addon.luau")

local failures = 0
local function check(what, cond)
    if not cond then failures = failures + 1; print("FAIL " .. what) end
end

check("kitty marker guard", read(xdg .. "/kitty/themes/pleamar.conf") == "foreign kitty\n")
check("gtk written", (read(xdg .. "/gtk-3.0/pleamar.css") or ""):find("pleamar-theme-engine", 1, true) ~= nil)
check("gimp force", (read(xdg .. "/GIMP/3.2/gimp.css") or ""):find("pleamar-theme-engine", 1, true) ~= nil)
check("steam force", (read(home .. "/.steam/steam/steamui/skins/Material-Theme/css/main/colors/matugen.css") or ""):find("pleamar-theme-engine", 1, true) ~= nil)
local py = read(home .. "/.cache/wal/colors.json")
check("pywalfox written", py ~= nil)
if py then
    local bg = py:match('"color0":%s*"([^"]+)"')
    local fg = py:match('"color15":%s*"([^"]+)"')
    check("pywalfox dark bg", bg and E.luminance(bg) < 60)
    check("pywalfox light text", fg and E.luminance(fg) > 180)
end
check("vscode theme", (read(home .. "/.vscode/extensions/pleamar.pleamartheme-1.0.0/themes/pleamar-color-theme.json") or ""):find('"name": "Pleamar"', 1, true) ~= nil)

os.execute("rm -rf " .. shq(root))
if failures > 0 then
    print(failures .. " failure(s)"); os.exit(1)
end
print("addon.luau: all checks passed")
