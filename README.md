# ChaacUX

ChaacUX is a modular, Maya-inspired Wayland desktop, not a Linux distribution.
Fedora and Niri are the reference setup; GNOME remains the fallback.

See the [roadmap](ROADMAP.md) for the next milestone and what remains unverified.
For an existing Void Linux install, see the [experimental Void setup](docs/void-linux.md).

## KawiilWM

KawiilWM is the chosen name for the ChaacUX window manager. It honors K’awiil
(God K), the Maya lightning deity closely tied to Chaahk, shown with a smoking
obsidian mirror or axe blade in his forehead and carried by rulers as a
sceptre. Use `kawiilwm` (lowercase, no apostrophe) for commands, packages, and
paths. KawiilWM is intended to be a new Wayland compositor. It is a direction,
not an implementation: Niri remains the reference setup until KawiilWM exists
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
