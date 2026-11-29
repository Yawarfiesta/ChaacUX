#!/bin/sh
set -eu

here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -z "${DISPLAY:-}" ]; then
    printf '%s\n' "Run this preview from a graphical session." >&2
    exit 1
fi

export CHAACUX_DIAGNOSTICS_DIR="$here"
unset NIRI_SOCKET NIRI_CONFIG
niri validate -c "$here/preview.kdl"
exec dbus-run-session -- niri -c "$here/preview.kdl" -- \
    env GDK_BACKEND=wayland GIO_USE_VFS=local \
    waybar -c "$here/waybar.json" -s "$here/waybar.css"
