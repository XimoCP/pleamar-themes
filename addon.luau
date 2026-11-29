-- Pleamar Themes: turn Vitreus's palette (pushed as pal_* facts) into app themes.
-- No Python, no systemd: a Vitreus add-on scene, supervised by vitreus-keep.

local E = require("engine")
local catalog = require("catalog")
local templates = require("templates")

local ROLES = {
    "ink", "faint", "mint", "mintlo", "minthi", "onmint",
    "tint", "panel", "deep", "off", "alert",
}

local ENV = { HOME = sys.ask("env", "HOME") or "" }
for _, name in ipairs({ "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_CACHE_HOME", "XDG_STATE_HOME" }) do
    ENV[name] = sys.ask("env", name)
end
local DATA = sys.ask("files.folder") or "."

local queue, busy = {}, false
local function next_task()
    local task = table.remove(queue, 1)
    if not task then busy = false; return end
    busy = true
    task(function() next_task() end)
end
local function enqueue(task)
    queue[#queue + 1] = task
    if not busy then next_task() end
end

local function dirname(path)
    return path:match("^(.*)/[^/]*$") or "."
end

local function build_palette()
    local raw = {}
    for _, role in ipairs(ROLES) do
        local r = fact["pal_" .. role .. "_r"]
        local g = fact["pal_" .. role .. "_g"]
        local b = fact["pal_" .. role .. "_b"]
        if r and g and b then raw[role] = E.rgb_to_hex(r, g, b) end
    end
    if raw.tint and raw.ink then
        raw.wink = E.luminance(raw.tint) > 0.45 * 255 and "#f7f4fb" or raw.ink
    end
    return raw
end

local function enqueue_item(item)
    for _, target in ipairs(item.outputs) do
        enqueue(function(done)
            run("mkdir", { "-p", dirname(target) }, function()
                run("cat", { target }, function(existing, code)
                    if code == 0 and item.marker and not item.force
                        and not existing:find(item.marker, 1, true) then
                        done(); return
                    end
                    local name = item.id .. ".tmp"
                    local ok = pcall(sys.call, "files.write", name, item.content)
                    if not ok then done(); return end
                    run("cp", { DATA .. "/" .. name, target .. ".pleamar-tmp" }, function(_, cpcode)
                        if cpcode ~= 0 then done(); return end
                        run("mv", { target .. ".pleamar-tmp", target }, function() done() end)
                    end)
                end)
            end)
        end)
    end
end

local generation = 0
local function apply()
    generation = generation + 1
    local mine = generation
    local raw = build_palette()
    if not raw.ink then return end
    local palette = E.Palette.new(raw, "dark")
    run("awww", { "query" }, function(out)
        if mine ~= generation then return end
        local image = out:match("image:%s*(%S+)") or ""
        local plan = E.plan(catalog, templates, palette, { env = ENV, config_dir = DATA, image = image })
        for _, item in ipairs(plan) do enqueue_item(item) end
    end)
end

local function schedule()
    generation = generation + 1
    local mine = generation
    after(250, function() if mine == generation then apply() end end)
end

for _, role in ipairs(ROLES) do
    on("fact:pal_" .. role .. "_r", schedule)
end
after(800, apply)
