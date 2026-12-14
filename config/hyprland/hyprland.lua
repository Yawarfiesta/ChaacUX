-- ChaacUX on Hyprland: a minimal trial session (Hyprland 0.57 Lua config).
--
-- Goal: compare Hyprland's scrolling layout with the Niri session using the
-- same ChaacUX parts (Waybar, mako, polkit agent, Ghostty, fuzzel). No
-- plugins, no greeter, no wallpaper daemon logic. Key bindings follow the
-- Niri config where an equivalent exists. See config/hyprland/README.md.
--
-- Check syntax with:  Hyprland --verify-config -c config/hyprland/hyprland.lua

local home = os.getenv("HOME")
local root = os.getenv("CHAACUX_ROOT") or (home .. "/Projects/chaacux")
hl.env("CHAACUX_ROOT", root)
hl.env("XCURSOR_SIZE", "24")
hl.env("HYPRCURSOR_SIZE", "24")
-- Qt apps take the ChaacUX palette from config/qt/ via qt6ct.
hl.env("QT_QPA_PLATFORMTHEME", "qt6ct")

-- Palette (themes/palette.toml): jade focus, copper elsewhere.
local jade   = "rgba(4fae91ff)"
local copper = "rgba(c48b59aa)"

local terminal = "ghostty"
local launcher = "fuzzel"
local wallpaper = home .. "/.config/niri/assets/earth.jpg"

---------------
-- MONITORS
---------------
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = "auto" })
-- Secondary (AOC 2460G4) mirrors the main AOC 32G1WG4. Delete this line to
-- return to an extended desktop.
hl.monitor({ output = "HDMI-A-1", mode = "preferred", position = "auto", scale = 1, mirror = "HDMI-A-2" })

---------------
-- AUTOSTART
---------------
hl.on("hyprland.start", function()
    hl.exec_cmd("/usr/bin/waybar -c \"$CHAACUX_ROOT/config/waybar/hyprland.json\" -s \"$CHAACUX_ROOT/config/waybar/style.css\"")
    hl.exec_cmd("/usr/bin/mako -c \"$CHAACUX_ROOT/config/mako/config\"")
    hl.exec_cmd("/usr/libexec/kf6/polkit-kde-authentication-agent-1")
    hl.exec_cmd("swww-daemon & sleep 1 && swww img \"" .. wallpaper .. "\"")
end)

---------------
-- LOOK AND FEEL
---------------
hl.config({
    general = {
        gaps_in = 16,          -- half of Niri's 32 px gap between columns
        gaps_out = 32,
        border_size = 3,
        col = { active_border = jade, inactive_border = copper },
        layout = "scrolling",
        resize_on_border = false,
        allow_tearing = false,
    },
    decoration = {
        rounding = 6,
        shadow = { enabled = true, range = 8, render_power = 3, color = 0xee0c0e12 },
        blur = { enabled = false },
    },
    scrolling = {
        column_width = 0.5,
        explicit_column_widths = "0.33333, 0.5, 0.66667",
        fullscreen_on_one_column = false,
        follow_focus = true,
    },
    misc = {
        force_default_wallpaper = 0,
        disable_hyprland_logo = true,
    },
    input = {
        kb_layout = "us",
        numlock_by_default = true,
        follow_mouse = 1,
        touchpad = { natural_scroll = true, tap_to_click = true },
    },
})

hl.curve("easeOutQuint", { type = "bezier", points = { {0.23, 1}, {0.32, 1} } })
hl.animation({ leaf = "global",     enabled = true, speed = 8, bezier = "default" })
hl.animation({ leaf = "windows",    enabled = true, speed = 4, bezier = "easeOutQuint" })
hl.animation({ leaf = "workspaces", enabled = true, speed = 4, bezier = "easeOutQuint", style = "slidevert" })

-- The three Realms as named workspaces.
hl.workspace_rule({ workspace = "1", default_name = "Heaven" })
hl.workspace_rule({ workspace = "2", default_name = "Earth" })
hl.workspace_rule({ workspace = "3", default_name = "Xibalba" })

---------------
-- KEY BINDINGS (mirroring ~/.config/niri/config.kdl)
---------------
local mod = "SUPER"
local function bind(keys, dsp, opts) hl.bind(mod .. " + " .. keys, dsp, opts) end

bind("T", hl.dsp.exec_cmd(terminal))
bind("D", hl.dsp.exec_cmd(launcher))
bind("Q", hl.dsp.window.close())
bind("ALT + L", hl.dsp.exec_cmd("swaylock"))
bind("SHIFT + E", hl.dsp.exit())

-- Focus: columns left/right, windows up/down.
for key, dir in pairs({ Left = "left", Right = "right", Up = "up", Down = "down",
                        H = "left", L = "right", K = "up", J = "down" }) do
    bind(key, hl.dsp.focus({ direction = dir }))
end

-- Move columns (scrolling layout messages).
bind("CTRL + Left",  hl.dsp.layout("swapcol l"))
bind("CTRL + Right", hl.dsp.layout("swapcol r"))
bind("CTRL + H",     hl.dsp.layout("swapcol l"))
bind("CTRL + L",     hl.dsp.layout("swapcol r"))

-- Column width: cycle presets, nudge, fit.
bind("R",         hl.dsp.layout("colresize +conf"))
bind("SHIFT + R", hl.dsp.layout("colresize -conf"))
bind("Minus",     hl.dsp.layout("colresize -0.1"))
bind("Equal",     hl.dsp.layout("colresize +0.1"))
bind("CTRL + F",  hl.dsp.layout("fit active"))
bind("SHIFT + F", hl.dsp.window.fullscreen())
bind("V",         hl.dsp.window.float({ action = "toggle" }))

-- Workspaces 1-9 and moving the focused window to them.
for i = 1, 9 do
    bind(tostring(i),            hl.dsp.focus({ workspace = i }))
    bind("CTRL + " .. i,         hl.dsp.window.move({ workspace = i }))
end
bind("Page_Down", hl.dsp.focus({ workspace = "e+1" }))
bind("Page_Up",   hl.dsp.focus({ workspace = "e-1" }))
bind("U",         hl.dsp.focus({ workspace = "e+1" }))
bind("I",         hl.dsp.focus({ workspace = "e-1" }))
bind("mouse_down", hl.dsp.focus({ workspace = "e+1" }))
bind("mouse_up",   hl.dsp.focus({ workspace = "e-1" }))

-- Mouse move/resize.
bind("mouse:272", hl.dsp.window.drag(),   { mouse = true })
bind("mouse:273", hl.dsp.window.resize(), { mouse = true })

-- Screenshot of the whole screen to the clipboard.
hl.bind("Print", hl.dsp.exec_cmd("grim - | wl-copy"))

-- Media and volume keys, allowed while locked.
local locked = { locked = true, repeating = true }
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 0.1+ -l 1.0"), locked)
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 0.1-"), locked)
hl.bind("XF86AudioMute",        hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"), locked)
hl.bind("XF86AudioMicMute",     hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle"), locked)
hl.bind("XF86AudioPlay",        hl.dsp.exec_cmd("playerctl play-pause"), { locked = true })
hl.bind("XF86AudioPrev",        hl.dsp.exec_cmd("playerctl previous"), { locked = true })
hl.bind("XF86AudioNext",        hl.dsp.exec_cmd("playerctl next"), { locked = true })

---------------
-- WINDOW RULES
---------------
hl.window_rule({ name = "suppress-maximize", match = { class = ".*" }, suppress_event = "maximize" })
