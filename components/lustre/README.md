# ChaacUX lustre

Retints the Waybar, the bottom ribbon and the medallion with the dominant
accent of the focused compartment, so obsidian catches the gleam of the
wallpaper it sits on. Each workspace is a
compartment (`config/hyprland/hyprland.lua`); the service samples the
compartment wallpaper at low resolution, keeps the most saturated hue, and
derives three tones:

- `gleam`: the accent lifted toward limestone, for the bar's gold caps
- `accent`: the hue at full vividness, for copper details and selections
- `deep`: the hue dimmed toward obsidian, for the fading metal

It writes two files to `$XDG_STATE_HOME/chaacux/` (default
`~/.local/share/chaacux/`):

- `lustre.css`, the Waybar sheet that `config/waybar/lustre.css` points at
- `lustre.json`, semantic tones (`panel`, `button`, `hover`, `bronze`, ...)
  that `components/ribbon` loads for its stylesheet and medallion drawing

The service then sends Waybar `SIGUSR2` so it reloads the sheet. The ribbon
watches `lustre.json` and repaints itself, arc, satellites and medallion
included, without a restart. Hyprland starts the
service from its autostart. `config/waybar/lustre.default.css` is a committed
fallback for when the service has not run yet.

```sh
python3 components/lustre/service.py --print    # palette for the current workspace
python3 components/lustre/service.py --once     # write the sheet, no reload
python3 components/lustre/service.py --defaults # refresh the committed fallback
```

Rollback: remove the lustre `exec_cmd` from `hyprland.lua`, delete the two
`@import url("lustre...")` lines from `config/waybar/style.css`, and restart
Waybar. The bar returns to the fixed gold-to-copper of `palette.css`, and the
ribbon falls back to the jade tones in `components/ribbon/shell.py`.
