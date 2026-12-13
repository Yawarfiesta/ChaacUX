# Next Waybar iteration

- Give main categories more visual weight than their expanded entries. Start
  with Diagnostics: style the clickable label as a control and use a distinct
  surface or divider for the CPU, RAM, and temperature readouts. Keep the
  readouts legible and check the distinction with the drawer open and closed.

- Try an archive-folder HUD for Diagnostics. Keep **Diagnostics** as the main
  label and open a compact panel beneath the bar, with a folder-tab header and
  three stacked rows for CPU, RAM, and CPU temperature. Give each row a current
  value and a small, one-hour line graph. Use a shared time axis and label the
  units (% for CPU and RAM, °C for temperature).
- Keep collection lightweight. Sample Linux counters and the existing
  `k10temp` sensor every 15 seconds with one background sampler tied to the
  preview. Keep only the latest hour, open the HUD on click, and dismiss it
  with Escape. Show the available history during the first hour and leave
  gaps where data is missing.

# Why Hyprland (impression from the trial, 2026-12-13)

- Niri feels constrained, a finished ("worked") design to arrange rather than
  build on. Hyprland feels like open space for ChaacUX's own widgets and
  ideas.
- The opportunity: build tools, not tools taped onto tools. Hyprland's Lua
  config is programmable (events, `hyprctl eval`), so ChaacUX parts can be
  designed as one coherent desktop instead of layered on top of another
  compositor's finished model.
- Trade-offs to keep in view: Hyprland's config format has changed between
  versions, so custom parts need upkeep; and an open space invites sprawl,
  so keep building one milestone at a time.
- This is an impression, not a decision; Niri remains the reference until
  the trial is concluded.
