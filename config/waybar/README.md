# Waybar v0.1

From the repository root, run this in a terminal inside the Niri session:

```sh
waybar -c "$PWD/config/waybar/config.json" -s "$PWD/config/waybar/style.css"
```

The candidate opens along the bottom edge and reserves no screen space. The
existing top bar stays in place. To revert the preview, press **Ctrl+C** in
the terminal that launched it. Keep that terminal open so you can stop the
preview process independently.

Workspace cells show their Niri index. A jade underline marks the workspace
visible on each output, and a slate fill with bold text marks the focused
workspace. Long window titles are shortened in the center. The right group
keeps idle inhibition, audio and microphone levels, network status, CPU,
memory, CPU temperature, clock, and tray. Review idle inhibition and volume
controls only when you intend to change those session settings.

The Fedora reference host uses the `k10temp` CPU temperature sensor. The
candidate omits battery and backlight indicators because the host exposes
neither, and omits the inactive power-profiles service.

Update [the shared palette](../../themes/palette.toml) first when changing colors,
then sync [the GTK color definitions](palette.css). Layout and state styles
live in [style.css](style.css).

If the candidate is later adopted with approval, back up the effective Waybar
configuration before changing it. Restore that backup and restart Waybar
through its usual launch path to revert a persistent change.
