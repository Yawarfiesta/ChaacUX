#!/usr/bin/env bash
# Runs as root inside the Void live ISO; installs a disposable ChaacUX Hyprland
# preview to /dev/vda. Hyprland comes from the Blackhole community repository
# (Void does not package it); adjust CHAACUX_VOID_BLACKHOLE for a mirror.
set -euo pipefail

if [[ $EUID != 0 || $(cat /sys/class/dmi/id/sys_vendor 2>/dev/null) != QEMU || ! -b /dev/vda ]]; then
    printf 'Run as root inside the QEMU installer with the preview disk attached.\n' >&2
    exit 1
fi
share=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
repo=${CHAACUX_VOID_REPO:-https://repo-default.voidlinux.org/current}
blackhole=${CHAACUX_VOID_BLACKHOLE:-https://mirror.black-hole.dev/x86_64}

case ${1:-} in
    '')
        if [[ $(lsblk -nr -o NAME /dev/vda) != vda || -n $(wipefs -n /dev/vda) ]]; then
            printf 'The preview installer needs an empty /dev/vda.\n' >&2
            exit 1
        fi
        printf 'label: dos\n,,L,*\n' | sfdisk /dev/vda
        udevadm settle 2>/dev/null || sleep 2
        mkfs.ext4 -L chaacux-preview /dev/vda1
        ;;
    --resume)
        if [[ $(blkid -p -s LABEL -o value /dev/vda1) != chaacux-preview ]]; then
            printf 'The preview partition was not found.\n' >&2
            exit 1
        fi
        ;;
    *) printf 'Usage: %s [--resume]\n' "$0" >&2; exit 2 ;;
esac
if mountpoint -q /mnt; then
    if [[ $(findmnt -n -o SOURCE --mountpoint /mnt) != /dev/vda1 ]]; then
        printf 'The guest mount point /mnt is in use.\n' >&2
        exit 1
    fi
else
    mount -t ext4 /dev/vda1 /mnt
fi

packages=(
    base-system grub dhcpcd
    dbus elogind polkit greetd tuigreet mesa-dri
    seatd swaybg swaylock fuzzel mako Waybar
    pipewire wireplumber pavucontrol playerctl brightnessctl bluez
    xdg-desktop-portal xdg-desktop-portal-gtk xdg-desktop-portal-gnome
    python3 python3-Pillow python3-gobject gtk+3 gtk-layer-shell librsvg gdk-pixbuf pango
    ghostty noto-fonts-ttf dejavu-fonts-ttf
)
# The live ISO's xbps can be too old for the current repository.
xbps-install -Syu -R "$repo" xbps
mkdir -p /mnt/var/db/xbps/keys
cp /var/db/xbps/keys/* /mnt/var/db/xbps/keys/
XBPS_ARCH=x86_64 xbps-install -Sy -r /mnt -R "$repo" "${packages[@]}"

for fs in proc sys dev; do
    mountpoint -q "/mnt/$fs" || mount --rbind "/$fs" "/mnt/$fs"
done
in_guest() { chroot /mnt "$@"; }

# Hyprland is not in Void's repositories; install it and the portal from the
# Blackhole community repository inside the new system.
mkdir -p /mnt/etc/xbps.d
printf 'repository=%s\n' "$blackhole" > /mnt/etc/xbps.d/10-blackhole.conf
cp -L /etc/resolv.conf /mnt/etc/resolv.conf
set +o pipefail
yes | in_guest xbps-install -Sy
set -o pipefail
in_guest xbps-install -Sy hyprland xdg-desktop-portal-hyprland
hypr_version=$(in_guest xbps-query -p pkgver hyprland)

echo chaacux-preview > /mnt/etc/hostname
grep -qx 'en_US.UTF-8 UTF-8' /mnt/etc/default/libc-locales ||
    echo 'en_US.UTF-8 UTF-8' >> /mnt/etc/default/libc-locales
cat > /mnt/etc/fstab <<FSTAB
UUID=$(blkid -s UUID -o value /dev/vda1) / ext4 defaults 0 1
tmpfs /tmp tmpfs defaults,nosuid,nodev 0 0
FSTAB
grep -q 'console=ttyS0' /mnt/etc/default/grub ||
    sed -i 's/^GRUB_CMDLINE_LINUX_DEFAULT="\(.*\)"/GRUB_CMDLINE_LINUX_DEFAULT="\1 console=tty0 console=ttyS0,115200n8"/' \
        /mnt/etc/default/grub
in_guest grub-install /dev/vda
in_guest xbps-reconfigure -fa

in_guest id preview >/dev/null 2>&1 ||
    in_guest useradd -m -G wheel,audio,video,input -s /bin/bash preview
# Void's /etc/pam.d/chpasswd ends in pam_permit, so PAM-mode chpasswd reports
# success without writing. -c makes chpasswd hash and write /etc/shadow itself.
echo preview:chaacux | in_guest chpasswd -c SHA512
if ! awk -F: '$1 == "preview" && $2 ~ /^\$6\$/ { ok = 1 } END { exit !ok }' /mnt/etc/shadow; then
    printf 'Setting the preview password failed.\n' >&2
    exit 1
fi
in_guest passwd -l root

# runit: a service is enabled by linking it into the default runlevel.
# elogind is left to D-Bus activation (the Void handbook default); enabling its
# runit service as well races with activation and leaves runsv in a restart loop.
for sv in dhcpcd dbus polkitd bluetoothd greetd seatd; do
    ln -sfn "/etc/sv/$sv" "/mnt/etc/runit/runsvdir/default/$sv"
done
rm -f /mnt/etc/runit/runsvdir/default/elogind
in_guest sh -c 'getent group _seatd >/dev/null && usermod -aG _seatd preview || true'
install -m 755 "$share/vm/void/chaacux-session.sh" /mnt/usr/local/bin/chaacux-session
install -m 644 "$share/vm/void/greetd.toml" /mnt/etc/greetd/config.toml

# PipeWire launches WirePlumber and pipewire-pulse (Void handbook layout).
mkdir -p /mnt/etc/pipewire/pipewire.conf.d
ln -sfn /usr/share/examples/wireplumber/10-wireplumber.conf /mnt/etc/pipewire/pipewire.conf.d/
ln -sfn /usr/share/examples/pipewire/20-pipewire-pulse.conf /mnt/etc/pipewire/pipewire.conf.d/

root=/usr/local/share/chaacux
rm -rf "/mnt$root"
mkdir -p "/mnt$root/components" "/mnt$root/assets" \
    "/mnt$root/config/ghostty" "/mnt$root/config/hyprland" "/mnt$root/config/mako" \
    "/mnt$root/config/waybar" "/mnt$root/config/wallpaper/compartments"
cp -r "$share/components/diagnostics" "$share/components/tzolkin" \
    "$share/components/lustre" "$share/components/ribbon" "/mnt$root/components/"
cp "$share"/assets/av[0-9].svg "/mnt$root/assets/"
cp "$share/config/ghostty/Xibalba" "/mnt$root/config/ghostty/"
cp "$share/config/mako/config" "/mnt$root/config/mako/"
cp "$share/config/waybar/"{config.json,hyprland.json,style.css,palette.css,lustre.default.css,strip-shadow-left.svg,strip-shadow-right.svg} \
    "/mnt$root/config/waybar/"
cp "$share"/config/wallpaper/compartments/*.png "/mnt$root/config/wallpaper/compartments/"

# VM adjustments to the session config: software GL for Ghostty (VirGL exposes
# OpenGL 4.2, Ghostty needs 4.3), swaybg instead of awww, and no polkit-kde agent.
sed -e 's|local terminal = "ghostty"|local terminal = "env LIBGL_ALWAYS_SOFTWARE=1 ghostty"|' \
    -e 's|awww img --transition-type fade --transition-duration 0.4|pkill -x swaybg; swaybg -m fill -i|' \
    -e "s|sleep 1 && awww img '|sleep 1 \&\& swaybg -m fill -i '|" \
    -e 's|hl.exec_cmd("awww-daemon")|-- awww replaced by swaybg in the Void VM|' \
    -e 's|hl.exec_cmd("/usr/libexec/kf6/polkit-kde-authentication-agent-1")|-- polkit agent is not installed in the Void VM|' \
    "$share/config/hyprland/hyprland.lua" > "/mnt$root/config/hyprland/hyprland.lua"

mkdir -p /mnt/home/preview/.config/ghostty /mnt/home/preview/.config/fuzzel \
    /mnt/home/preview/.local/share/chaacux
echo "theme = $root/config/ghostty/Xibalba" > /mnt/home/preview/.config/ghostty/config
cp "$share/config/fuzzel/fuzzel.ini" /mnt/home/preview/.config/fuzzel/fuzzel.ini
# Waybar imports lustre.css beside its style.css. Point that at the preview
# user's runtime state so the lustre service can retint it per compartment.
cp "$share/config/waybar/lustre.default.css" /mnt/home/preview/.local/share/chaacux/lustre.css
ln -sfn /home/preview/.local/share/chaacux/lustre.css "/mnt$root/config/waybar/lustre.css"
in_guest chown -R preview:preview /home/preview/.config /home/preview/.local

printf '\nChecks:\n'
printf 'Hyprland package: %s (configuration targets 0.57)\n' "$hypr_version"
if in_guest env CHAACUX_ROOT="$root" Hyprland --verify-config -c "$root/config/hyprland/hyprland.lua"; then
    echo 'Hyprland config: valid'
else
    echo 'Hyprland config: verification failed above; the Void package may predate the Lua API used by hyprland.lua' >&2
fi
python3 -m json.tool "/mnt$root/config/waybar/hyprland.json" >/dev/null &&
    python3 -m json.tool "/mnt$root/config/waybar/config.json" >/dev/null &&
    echo 'Waybar config: valid JSON'
if grep -rqs pam_elogind /mnt/etc/pam.d/; then
    echo 'PAM: pam_elogind is wired in'
else
    echo 'PAM: pam_elogind NOT found in /etc/pam.d; logins will lack XDG_RUNTIME_DIR' >&2
fi
umount -R /mnt
printf 'Done. Power off, then start the installed guest with vm/void/run.sh\n'
