# Waybar dropdowns

The Diagnostics, Bluetooth and Power menu panels are modules in the ChaacUX
Waybar (`config/waybar/hyprland.json` and `config/waybar/config.json`); they
need Waybar and system Python 3 with the GTK 3, Cairo, and GtkLayerShell
bindings.

Click **Diagnostics** in the status group to open the panel. It hangs
directly below the tab, which takes on the panel's shade. Click it again or
press **Escape** to close the panel.

The neighboring **Bluetooth** tab lists paired devices from BlueZ,
with connection status and battery percentage when BlueZ reports it.
It updates while open. Opening either tab closes the other. It does not scan,
pair, disconnect, or change Bluetooth settings.

The dark ⏻ **Power menu** medallion sits over copper at the far left.
**Lock**, **Log out**, **Restart**, and **Shut down** each open a confirmation,
with focus on **Cancel**. **Cancel** or **Escape** returns to the menu without
running anything; a second **Escape** closes the menu. With
`CHAACUX_POWER_PREVIEW=1` the actions are inert and confirming only shows a
preview message.

The sampler reads aggregate CPU and RAM utilization from Linux every five
seconds. It queries GPU utilization for NVIDIA device index 0 with a
two-second timeout. A missing or failed reading shows as **Unavailable**
and leaves a gap in that graph. CPU needs two readings to report a value.
Each graph uses a 0–100% scale and the same rolling 20-minute time axis.
History fills in from the right and continues while the panel is closed.
Nothing persists after exit.

```sh
python3 -B -m unittest discover -s components/diagnostics -v
```
