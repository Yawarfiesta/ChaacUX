# ChaacUX Void Linux preview VM

A disposable Void (glibc, runit, elogind) guest for checking ChaacUX without
systemd before Void goes on hardware. It mirrors the [NixOS preview](../nixos/README.md):
QEMU, a 40 GiB sparse disk in `vm/void/.local` (Git ignores it), and a
read-only share of the preview sources. KVM is used when `/dev/kvm` is
accessible; otherwise QEMU emulates the CPU and everything is much slower.

What the guest exercises, and the Fedora piece it replaces:

| Concern | Fedora | This guest |
| --- | --- | --- |
| Compositor | Hyprland 0.57 (COPR) | Hyprland from the [Blackhole community repository](https://github.com/Event-Horizon-VL/blackhole-vl) |
| Init / services | systemd | runit: `dbus polkitd bluetoothd greetd seatd dhcpcd` linked into `/etc/runit/runsvdir/default`; elogind is D-Bus-activated |
| Login | GDM → Hyprland | greetd + tuigreet → `dbus-run-session /usr/local/bin/chaacux-session` |
| Audio | PipeWire user units | `chaacux-session` starts `pipewire`; PipeWire starts WirePlumber and pipewire-pulse |
| Wallpaper | `awww` | `swaybg`, swapped into the installed `hyprland.lua` |
| Power menu | `systemctl reboot/poweroff` | `loginctl reboot/poweroff` via elogind. **Live** here, so it can be tested |
| ChaacUX files | `~/Projects/chaacux` | `/usr/local/share/chaacux` |

GNOME is not installed; this guest is about the Hyprland path. NVIDIA, Parra
and Three Realms need real hardware and are out of scope.

**Version caveat:** Void does not package Hyprland. The installer uses the
Blackhole repository's current release (0.56.x at the time of writing) while
`config/hyprland/hyprland.lua` targets 0.57. The installer prints the installed
version and runs `Hyprland --verify-config`; if the older Lua API rejects a
call, the check shows where and the guest may need a small config fix or a
locally built 0.57 package.

The VM copy of `hyprland.lua` differs from the repository one in three places:
Ghostty runs with `LIBGL_ALWAYS_SOFTWARE=1` (VirGL exposes OpenGL 4.2, Ghostty
needs 4.3), `swaybg` replaces `awww` for wallpapers, and the missing
`polkit-kde` agent line is dropped. `python3-Pillow` is installed so the
lustre service samples each compartment wallpaper for its accent.

## First boot

Download `void-live-x86_64-<date>-base.iso` (glibc, not `-musl`) from
<https://repo-default.voidlinux.org/live/current/> and check it against
`sha256sum.txt` there. From the repository root:

```sh
vm/void/run.sh /path/to/void-live-x86_64-<date>-base.iso
```

Log in as `root` (password `voidlinux`), then:

```sh
mkdir -p /run/chaacux-share
mount -t 9p -o trans=virtio,version=9p2000.L,ro chaacux /run/chaacux-share
bash /run/chaacux-share/vm/void/install.sh
poweroff
```

The installer partitions the empty `/dev/vda`, installs current packages from
the network, adds the Blackhole repository and installs Hyprland from it, then
validates the Waybar JSON and checks that `pam_elogind` is wired into PAM. If
it stops after formatting, rerun it with `--resume`. Set `CHAACUX_VOID_REPO`
for a different Void mirror and `CHAACUX_VOID_BLACKHOLE` for a different
Blackhole mirror.

## Checks in the installed guest

Start it with `vm/void/run.sh`. In tuigreet log in as `preview` / `chaacux`.

1. Hyprland starts, Waybar appears once with the ribbon and medallion on top.
2. `echo $XDG_RUNTIME_DIR` and `loginctl session-status` show an elogind session.
3. `wpctl status` lists PipeWire nodes; volume opens pavucontrol.
4. Super+T opens Ghostty with the Xibalba theme; `ghostty +validate-config`
   reports no unknown keys.
5. Switching between workspaces 1–4 swaps the swaybg wallpaper; Tzolk'in,
   Diagnostics and Bluetooth panels open and Escape dismisses them (the GPU
   graph shows gaps: no `nvidia-smi` in a VM).
6. Power menu → Restart → confirm reboots the guest; Shut down powers it off.
   Then, after a fresh login, run `elogind-inhibit --what=shutdown sleep 300 &`
   in Ghostty and confirm Restart is refused while it runs.

If OpenGL display start fails, use `CHAACUX_VM_GRAPHICS=standard vm/void/run.sh`.
`CHAACUX_VM_STATE=/path` keeps a separate disk; `CHAACUX_VM_RAM` sets memory in MiB.
