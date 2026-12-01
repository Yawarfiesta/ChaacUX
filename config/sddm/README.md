# ChaacUX Three Realms greeter

A Qt 6 SDDM candidate with one layout and three palettes. The full-width
panorama sits at the bottom of the 16:9 composition. A color-matched
gradient extends the sky or cavern ceiling behind the clock and opaque form.
On narrow windows the form stacks below the clock. On short windows, focus
scrolls the form into view while the realm selector and Power stay in place.

| Realm | Panel | Accent |
| --- | --- | --- |
| Celestial | `#162A39` | `#EAC978` |
| Terrestrial | `#142821` | `#7BC4A5` |
| Xibalba | `#231E30` | `#DF8F64` |

## Standalone preview

From the checkout root, with Qt 6 Qt Quick Controls and PySide6 available
(`python3-pyside6` on Fedora):

```sh
/usr/bin/python3 -B config/sddm/preview.py
/usr/bin/python3 -B config/sddm/preview.py --size 360x600
```

Use a dummy account and password. Any non-empty pair simulates a successful
sign-in. An empty password simulates failure. Neither sign-in nor Power
contacts the system. **Tab** and **Shift+Tab** move focus. On a realm
button, use **Left/Right**, **Space**, or **Enter**. Switching realms keeps
both fields and the selected session. The Power menu requires confirmation
and starts with **Cancel** focused.

## Stage and review the SDDM candidate

The default wallpaper pack is `~/Downloads/ChaacUX-Three-Realms`.
Both launchers accept `--pack PATH`. They use `composite.png` from each
of the `celestial`, `terrestrial`, and `xibalba` folders. The three originals
are copied into the staged directory for self-contained review, not
committed or redistributed.

```sh
/usr/bin/python3 -B config/sddm/stage.py
theme="$PWD/config/sddm/.local-build/chaacux-three-realms"
/usr/bin/python3 -B config/sddm/preview.py --theme "$theme"
```

The staging tool refuses to overwrite an existing directory. Use
`--output PATH` to build another copy. Celestial is the default; to
override it, create `theme.conf.user` beside `theme.conf` in the staged
directory:

```ini
[General]
Realm=Xibalba
```

The value is case-insensitive. Missing or unknown realms use Celestial.
The running selector is session-local and does not write to this file.

If the Qt 6 SDDM greeter binary is available, review the same directory in
test mode, preferably in a nested Wayland session:

```sh
sddm-greeter-qt6 --test-mode --theme "$theme"
```

The SDDM candidate uses the real greeter's hostname, last account, session
model, and login and power APIs. Test mode does not exercise real
authentication or power operations. **Keep GDM active:** these steps do
not install SDDM, edit either display manager's settings, or switch the
display-manager service. Close the preview to return to the current desktop.

## Automated preview checks

```sh
/usr/bin/python3 -B config/sddm/test_preview.py \
  --screenshots "$PWD/config/sddm/.local-build/screenshots"
```

The checks drive real Qt windows at 1024×576, 640×360, 360×600, and
280×245. They cover all palettes and panorama edges at 16:9; mouse and
keyboard switching; session and field persistence; focus and compact
scrolling; simulated sign-in, power confirmation and cancellation; and
startup realm overrides. The screenshot directory is ignored by Git.
