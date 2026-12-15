# ChaacUX on Void Linux

This experimental setup runs ChaacUX’s Hyprland and Waybar configuration from a
checkout on an existing Void Linux system. Start on an x86_64 glibc guest if you
want to try live power actions. Keep your current desktop and login method
available. Follow the [Void installation guide][install] for the base system.

## Prepare the desktop

Hyprland is not in Void’s official repositories. Add a community XBPS
repository that provides it (the [preview VM](../vm/void/README.md) uses
[Blackhole](https://github.com/Event-Horizon-VL/blackhole-vl)), review the
repository’s signing key when XBPS asks, then install these packages from an
administrator shell. Review the XBPS transaction before accepting it.

```sh
mkdir -p /etc/xbps.d
printf 'repository=%s\n' "https://mirror.black-hole.dev/x86_64" > /etc/xbps.d/10-blackhole.conf
xbps-install -S
xbps-install -S hyprland xdg-desktop-portal-hyprland Waybar ghostty fuzzel \
  swaylock mako dbus elogind polkit python3 python3-gobject gtk+3 \
  gtk-layer-shell librsvg
```

The checkout’s `config/hyprland/hyprland.lua` autostarts `awww` and Fedora’s
`polkit-kde` agent path; [vm/void/install.sh](../vm/void/install.sh) shows a
Void-adjusted copy that uses `swaybg` and omits the missing agent.

Use the normal runit setup for the system D-Bus service (`dbus`) and polkit
(`polkitd`). Void can start elogind through D-Bus. If `acpid` is enabled, follow
Void’s guidance on assigning ACPI events to one handler before enabling
elogind. Sign out and back in after setting up elogind so PAM registers the
session and creates `XDG_RUNTIME_DIR`. [Runit services][runit],
[session setup][session], [power management][power].

## Start ChaacUX from a text console

Sign in as a normal user on a local TTY and enter the ChaacUX checkout.
`loginctl session-status` should show your local session. Run this block in a
POSIX shell. It validates the session config and starts Hyprland from the
checkout. The Power menu starts in preview mode, so confirming an item only
shows preview feedback.

```sh
Hyprland --verify-config -c config/hyprland/hyprland.lua
dbus-run-session -- env CHAACUX_ROOT="$PWD" CHAACUX_POWER_PREVIEW=1 \
  Hyprland -c "$PWD/config/hyprland/hyprland.lua"
```

Super+D opens Fuzzel, Super+T opens Ghostty, and Super+Shift+E quits
Hyprland. Quitting returns you to the console. You can then return to your
usual desktop.

## Verify the Power menu in a disposable guest

Void’s elogind build of `loginctl` provides `reboot` and `poweroff`. A working
system bus, a local elogind session, and polkit policy determine whether the
guest permits these actions. The menu uses the normal inhibitor checks.
[Void power management][power], [elogind loginctl manual][loginctl].

1. In preview mode, open Power and select Restart. Check that **Cancel** has
   focus and that confirming shows preview feedback.
2. To test live actions, save your guest work and rerun the TTY block in the
   guest. Replace `export CHAACUX_POWER_PREVIEW=1` with
   `unset CHAACUX_POWER_PREVIEW`. Confirm Restart, sign in again, and then
   confirm Shut down.
3. To check inhibition, start
   `elogind-inhibit --what=shutdown --mode=block sleep 120` in a guest terminal.
   With the inhibitor active, try Restart from the menu as the normal user
   and verify that the guest stays up. End the inhibitor with Ctrl+C.

Automated tests cover command selection and preview blocking. Live Void power
actions, hardware graphics, audio, Bluetooth, portals, the greeter, and the
wallpaper renderer remain unverified by this setup.

[install]: https://docs.voidlinux.org/installation/live-images/guide.html
[runit]: https://docs.voidlinux.org/config/services/index.html
[session]: https://docs.voidlinux.org/config/session-management.html
[power]: https://docs.voidlinux.org/config/power-management.html#elogind
[loginctl]: https://github.com/elogind/elogind/blob/v252.39/man/loginctl.xml
