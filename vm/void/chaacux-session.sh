#!/bin/sh
# Void has no PipeWire user units, and Hyprland is not started by a display
# manager helper here: start PipeWire, run Hyprland, then stop PipeWire.
export CHAACUX_ROOT=/usr/local/share/chaacux
export XDG_CURRENT_DESKTOP=Hyprland
export XDG_SESSION_TYPE=wayland
export XDG_SESSION_DESKTOP=Hyprland
pipewire &
pipewire_pid=$!
trap 'kill "$pipewire_pid" 2>/dev/null || true' EXIT HUP INT TERM
Hyprland -c "$CHAACUX_ROOT/config/hyprland/hyprland.lua" "$@"
status=$?
kill "$pipewire_pid" 2>/dev/null || true
exit "$status"
