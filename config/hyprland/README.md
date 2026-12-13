# ChaacUX on Hyprland (trial)

A minimal Hyprland 0.57 session for comparing Hyprland's scrolling layout with
the Niri reference session. It reuses ChaacUX parts and adds nothing new: no
plugins, no greeter, no custom daemons. Niri and GNOME are unchanged.

What it starts:

- ChaacUX Waybar through `config/waybar/hyprland.json`, which includes
  `config.json` and swaps the Niri workspace and window modules for the
  Hyprland ones. Same style, power menu, Diagnostics and Tzolk'in.
- mako with `config/mako/config`, and the polkit-kde agent.
- `swww` with a static Earth image (`~/.config/niri/assets/earth.jpg`). The
  animated Three Realms wallpapers depend on Niri and are not used here.

Layout: scrolling columns, half-width by default; Super+R cycles 1/3, 1/2 and
2/3. Jade border on the focused window, copper on the others. Workspaces 1-3
are named Heaven, Earth and Xibalba.

## Keys (same as Niri where possible)

| Keys | Action |
|---|---|
| Super+T / Super+D | Ghostty / fuzzel |
| Super+Q | Close window |
| Super+arrows or H J K L | Focus column or window |
| Super+Ctrl+Left/Right or H/L | Move column |
| Super+R / Super+Shift+R | Next / previous column width |
| Super+Minus / Super+Equal | Column width −/+ 10% |
| Super+Ctrl+F | Fit column to screen |
| Super+Shift+F | Fullscreen |
| Super+V | Toggle floating |
| Super+1…9, Super+Ctrl+1…9 | Go to / move window to workspace |
| Super+U / I, Page Down / Up, wheel | Next / previous workspace |
| Super+Alt+L | Lock (swaylock) |
| Super+Shift+E | Leave Hyprland |
| Print | Screenshot of the whole screen to the clipboard |

Not carried over: Overview (Mod+O), tabbed columns, consume/expel windows,
Parra and the animated wallpapers.

## Install and check

```sh
Hyprland --verify-config -c config/hyprland/hyprland.lua
ln -s ~/Projects/chaacux/config/hyprland/hyprland.lua ~/.config/hypr/hyprland.lua
```

Then pick **Hyprland** on the SDDM login screen.

`--verify-config` checks option names and types but not the text of layout
commands (`swapcol l`, `colresize +conf`, `fit active`); try those keys once
after logging in.

## Rollback

`rm ~/.config/hypr/hyprland.lua` (it is only a symlink) and log in to Niri as
before. Nothing else outside the repo is changed.
