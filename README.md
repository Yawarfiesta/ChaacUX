# ChaacUX

ChaacUX is a modular, Maya-inspired Wayland desktop, not a Linux distribution.
Fedora and Hyprland are the reference setup; GNOME remains the fallback.

See the [roadmap](ROADMAP.md) for the next milestone and what remains unverified.
See the [Void Linux installation guide](#install-chaacux-on-void-linux) for a reversible preview.

## Install ChaacUX on Void Linux

ChaacUX can be tried on an **existing x86_64 glibc Void Linux system** without replacing your current desktop. Fedora/Hyprland remains the reference platform; Void support is **experimental**, not a completed live-hardware verification. Void uses **XBPS and runit**, not Fedora's DNF/systemd. The [full Void setup and rollback guide](docs/void-linux.md) includes a disposable Hyprland/Waybar session and optional power-action checks.

### 1. Prepare Void

Hyprland is not in Void’s official repositories. Add a community XBPS repository that carries it (the [Void preview VM](vm/void/README.md) uses [Blackhole](https://github.com/Event-Horizon-VL/blackhole-vl)), review the repository's signing key when XBPS asks, then inspect and approve the package transaction in an administrator shell:

```sh
xbps-install -S
xbps-install -S hyprland xdg-desktop-portal-hyprland Waybar ghostty fuzzel \
  swaylock mako dbus elogind polkit python3 python3-gobject gtk+3 \
  gtk-layer-shell librsvg
```

Configure the system D-Bus service and elogind session support according to the [Void handbook](https://docs.voidlinux.org/config/session-management.html). Verify §XDG_RUNTIME_DIR§ exists after logging in. Preserve an existing graphical session and its login manager as a fallback. On NVIDIA hardware, follow [Void's driver instructions](https://docs.voidlinux.org/config/graphical-session/graphics-drivers/nvidia.html) separately; do not carry Fedora §akmods§ or §systemctl§ commands over to Void.

### 2. Clone and verify

```sh
mkdir -p "$HOME/Projects"
git clone https://github.com/Yawarfiesta/ChaacUX.git "$HOME/Projects/chaacux"
cd "$HOME/Projects/chaacux"

python3 -B components/tzolkin/tzolkin.py 2012-12-21
python3 -B -m unittest discover -s components/tzolkin -v
python3 -B -m unittest discover -s components/diagnostics -v
python3 -m json.tool config/waybar/config.json >/dev/null
```

The calendar example should print §4 Ajaw§. Run these checks again whenever upgrading dependencies. The GTK calendar and diagnostics dropdowns need their GI bindings; the basic Python calculator can run without a graphical session.

### 3. Run a reversible Void preview

Start from a normal user TTY in the repository directory. Validate the session config, then start Hyprland from the checkout with the Power menu inert:

```sh
Hyprland --verify-config -c config/hyprland/hyprland.lua
dbus-run-session -- env CHAACUX_ROOT="$PWD" CHAACUX_POWER_PREVIEW=1 \
  Hyprland -c "$PWD/config/hyprland/hyprland.lua"
```

**Rollback:** Quit the session (`Super+Shift+E` in `hyprland.lua`); it returns to the TTY. Your existing configuration and display manager are not replaced.

### 4. Optional integrations and limits

- **Power menu:** Fedora uses `systemctl`; Void uses `elogind`/`loginctl`. The repository now selects between them, but reboot and shutdown must be tested only in a disposable Void guest after confirming authentication and inhibitors. Keep `CHAACUX_POWER_PREVIEW=1` for ordinary evaluation.
- **Waybar:** Void's package may trail the Waybar 0.16 release used to develop the image-backed Tzolk'in glyph. Check `waybar --version` and confirm that the glyph and inset actually display; an older version can still be used to evaluate the bar.
- **Three Realms:** The wallpaper system depends on local artwork not stored in Git and optional Parra/layer-renderer components. It is not part of the base installation. Start with a static background, then follow [Three Realms](config/wallpaper/three-realms.md).
- **Greeter:** The [SDDM theme](config/sddm/README.md) is a staged candidate, not something the Void setup activates.
- **NVIDIA and audio:** Driver installation, PipeWire/WirePlumber session setup, portals and GTK layer-shell must be checked on the Void machine; Fedora acceptance tests do not prove Void runtime compatibility.

**Acceptance criterion:** Hyprland launches and exits cleanly, Xibalba opens in Ghostty, the Tzolk'in tests pass, and exactly one Waybar appears with the Power menu in preview mode. Only then consider opting into persistent dotfiles. See [Void-specific steps](docs/void-linux.md), [roadmap](ROADMAP.md) and [Xibalba preview](#xibalba-v01-for-ghostty).

## KawiilWM

KawiilWM is the chosen name for the ChaacUX window manager. It honors K’awiil
(God K), the Maya lightning deity closely tied to Chaahk, shown with a smoking
obsidian mirror or axe blade in his forehead and carried by rulers as a
sceptre. Use `kawiilwm` (lowercase, no apostrophe) for commands, packages, and
paths. KawiilWM is intended to be a new Wayland compositor. It is a direction,
not an implementation: Hyprland remains the reference setup until KawiilWM exists
and passes the same checks. See [the idea](docs/ideas.md#kawiilwm-compositor).

## Three Realms SDDM candidate

The [Qt 6 greeter and standalone preview](config/sddm/README.md) share one
layout with three realm palettes. Review them without changing GDM.

## Xibalba v0.1 for Ghostty

[`themes/palette.toml`](themes/palette.toml) defines the shared ChaacUX colors.
[`config/ghostty/Xibalba`](config/ghostty/Xibalba) maps those colors to Ghostty
and defines the normal and bright ANSI colors. When changing a shared color,
update the TOML first, then sync its uses in Xibalba.

### Preview and revert

From the repository root, launch a separate Ghostty instance with Xibalba:

```sh
ghostty --config-default-files=false --gtk-single-instance=false --theme="$PWD/config/ghostty/Xibalba"
```

The preview skips your usual Ghostty configuration. To sample all 16 ANSI
foreground colors, run this inside the preview window:

```sh
for code in 30 31 32 33 34 35 36 37 90 91 92 93 94 95 96 97; do
  printf '\033[%sm %s \033[0m' "$code" "$code"
done
printf '\n'
```

Close the preview window to revert. If you later apply Xibalba persistently,
back up your active Ghostty config before changing it. To revert that change,
restore the backup and reload Ghostty's configuration.
