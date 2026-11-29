# Waybar dropdown preview

From the checkout root, in a graphical session:

```sh
sh components/diagnostics/preview.sh
```

Requires Niri, Waybar, `dbus-run-session`, and system Python 3 with the
GTK 3, Cairo, and GtkLayerShell bindings. The launcher uses a minimal Niri
config and a separate session bus. It does not load the live Niri config
or change startup settings.

In the nested window, click **Diagnostics** in the status group to open
the panel. It hangs directly below the tab, which takes on the panel's
shade. Click it again or press **Escape** to close the panel. Close the
nested window or press **Alt+Shift+Q** inside it to exit the preview.

The neighboring **Bluetooth** tab lists paired devices from BlueZ,
with connection status and battery percentage when BlueZ reports it.
It updates while open. Opening either tab closes the other. The preview
does not scan, pair, disconnect, or change Bluetooth settings.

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

The preview uses the full bar's layout and styles, with sample idle,
audio, network, and tray labels. Fixed-width slots for the tray,
Tzolk’in, and clock keep the tab and panel aligned as their text changes.
This does not change the live bar or verify live startup or rollback.
