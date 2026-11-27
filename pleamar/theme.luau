-- Reusable palette helpers for Pleamar logic.
-- No io, no os, no file writes: this module only converts colours and talks to
-- scenes through the permission-gated `sys.call("say", ...)` service.
local M = {}

local ROLES = {
    "ink", "faint", "mint", "mintlo", "minthi", "onmint",
    "tint", "panel", "deep", "off", "alert", "wink",
}

function M.channels(hex)
    local s = tostring(hex):gsub("^#", "")
    if #s == 3 then s = s:gsub(".", function(c) return c .. c end) end
    if #s ~= 6 then error("not a hex colour: " .. tostring(hex)) end
    local r = tonumber(s:sub(1, 2), 16) / 255
    local g = tonumber(s:sub(3, 4), 16) / 255
    local b = tonumber(s:sub(5, 6), 16) / 255
    return r, g, b
end

local function fmt(n)
    return string.format("%.4f", n)
end

-- Lines a scene can paste into its declarations so Theme has facts to read.
function M.fact_lines(palette, prefix)
    prefix = prefix or "th"
    local lines = {}
    for _, role in ipairs(ROLES) do
        local hex = palette[role]
        if hex then
            local r, g, b = M.channels(hex)
            lines[#lines + 1] = "fact " .. prefix .. "_" .. role .. "_r = " .. fmt(r)
            lines[#lines + 1] = "fact " .. prefix .. "_" .. role .. "_g = " .. fmt(g)
            lines[#lines + 1] = "fact " .. prefix .. "_" .. role .. "_b = " .. fmt(b)
        end
    end
    return lines
end

-- Push a palette into one or more running scenes. Requires the scene's
-- `permissions { services: "say:name" }` (or "say:*").
function M.push(scene, palette, prefix)
    prefix = prefix or "th"
    for _, line in ipairs(M.fact_lines(palette, prefix)) do
        local name, value = line:match("^fact (%S+) = (%S+)$")
        sys.call("say", scene, "fact " .. name .. " " .. value)
    end
end

M.roles = ROLES
return M
