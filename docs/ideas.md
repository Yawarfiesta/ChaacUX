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
