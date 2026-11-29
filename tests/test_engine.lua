-- Run with: lua5.4 tests/test_engine.lua
local E = dofile("engine.luau")

local failures = 0
local function eq(what, got, want)
    if got ~= want then
        failures = failures + 1
        print(string.format("FAIL %s\n  got  %q\n  want %q", what, tostring(got), tostring(want)))
    end
end

local fixture = {
    ink = "#fef6f1", faint = "#f5f9fa", mint = "#fff2ea", mintlo = "#ffd2b7",
    minthi = "#fff6f0", onmint = "#10161a", tint = "#204d5c", panel = "#296377",
    deep = "#122a33", off = "#51727d", alert = "#ebc3b7", wink = "#fef6f1",
}

-- colour maths
eq("hex shorthand", E.rgb_to_hex(E.hex_to_rgb("#fff")), "#ffffff")
eq("mix", E.mix("#000000", "#ffffff", 0.25), "#404040")
eq("desaturate", E.desaturate("#122a33", 0.12, 0.10), "#161b1d")
eq("rgb_csv", E.format_color("#122a33", "rgb"), "18,42,51")
eq("rgba", E.format_color("#122a33", "rgba"), "18,42,51,255")

-- palette expansion
local p = E.Palette.new(fixture, "dark")
eq("background", p:token("background"), "#161b1d")
eq("surface", p:token("surface"), "#222628")
eq("on_surface", p:token("on_surface"), "#f5f9fa")
eq("primary", p:token("primary"), "#fff2ea")
eq("secondary", p:token("secondary"), "#fff2ea")
eq("tertiary", p:token("tertiary"), "#ffd2b7")
eq("error", p:token("error"), "#ebc3b7")
eq("terminal_background", p:token("terminal_background"), "#161b1d")
eq("terminal_bright_red", p:token("terminal_bright_red"), "#eed6ce")

-- rendering
eq("render default", E.render("bg={{colors.background.default.hex}}", p), "bg=#161b1d")
eq("render dark", E.render("x={{colors.primary.dark.hex}}", p), "x=#fff2ea")
eq("render set_alpha", E.render("x={{colors.primary.default.hex | set_alpha: 0.3}}", p), "x=255,242,234,76")
eq("render image", E.render("w={{image}}", p, "dark", "/tmp/w.jpg"), "w=/tmp/w.jpg")
eq("render unknown fails", pcall(E.render, "{{colors.nope.default.hex}}", p), false)

-- paths
local env = { HOME = "/home/u" }
eq("xdg path", E.expand_path("$XDG_CONFIG_HOME/kitty/x", env, "/cfg"), "/home/u/.config/kitty/x")
eq("home path", E.expand_path("~/.config/x", env, "/cfg"), "/home/u/.config/x")
eq("relative path", E.expand_path("out/x", env, "/cfg"), "/cfg/out/x")

-- plan
local plan = E.plan(
    { { id = "demo", input = "t", output = "$XDG_CACHE_HOME/demo/pleamar.conf", marker = "// p" } },
    { t = "v={{colors.primary.default.hex}}" },
    p, { env = env, config_dir = "/cfg" })
eq("plan count", #plan, 1)
eq("plan content", plan[1].content, "v=#fff2ea")
eq("plan output", plan[1].outputs[1], "/home/u/.cache/demo/pleamar.conf")

if failures > 0 then
    print(string.format("%d failure(s)", failures))
    os.exit(1)
end
print("engine.luau: all checks passed")
