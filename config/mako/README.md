# ChaacUX notifications (mako)

`config` themes mako with the ChaacUX palette: obsidian background,
limestone text, a jade border, dark brass for low urgency and copper for
critical notifications. Critical notifications stay until dismissed.

Hyprland starts mako and the polkit-kde password agent from its autostart in
`config/hyprland/hyprland.lua`. Together they replace the notification and
polkit services that DankMaterialShell provided; `dms.service` is disabled.

Useful commands:

```sh
makoctl reload                 # re-read this config after editing
makoctl dismiss --all          # clear visible notifications
notify-send "Test" "Hello"     # show a test notification
```

Rollback: remove the mako and polkit-kde `exec_cmd` lines from the autostart
in `config/hyprland/hyprland.lua` (or restore your backup of it), then run
`pkill mako; pkill -f polkit-kde-authentication-agent-1` and
`systemctl --user enable --now dms.service`.
