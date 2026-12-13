# ChaacUX notifications (mako)

`config` themes mako with the ChaacUX palette: obsidian background,
limestone text, a jade border, dark brass for low urgency and copper for
critical notifications. Critical notifications stay until dismissed.

Niri starts mako and the polkit-kde password agent from
`config/niri/session-services.kdl`, which `~/.config/niri/config.kdl`
includes. Together they replace the notification and polkit services that
DankMaterialShell provided; `dms.service` is disabled.

Useful commands:

```sh
makoctl reload                 # re-read this config after editing
makoctl dismiss --all          # clear visible notifications
notify-send "Test" "Hello"     # show a test notification
```

Rollback: remove the `include` of `session-services.kdl` from
`~/.config/niri/config.kdl` (or restore its
`config.kdl.pre-chaacux-session-services.*` backup), then run
`pkill mako; pkill -f polkit-kde-authentication-agent-1` and
`systemctl --user enable --now dms.service`.
