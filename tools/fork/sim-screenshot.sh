#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 7Severian
# SPDX-License-Identifier: GPL-3.0-or-later
# Headless InfiniSim screenshot helper (Xvfb + xdotool). Cloud-session self-check tool.
#
# Usage: sim-screenshot.sh <infinisim-build-dir> <out-dir> [action ...]
# Actions (executed in order, 1 s apart):
#   shot        take a screenshot (InfiniSim key 'i'), PNG ends up in <out-dir>
#   button      press the hardware button (right mouse button): sleep/wake
#   tap         touch in the middle of the screen
#   swipe-up|swipe-down|swipe-left|swipe-right   (arrow keys)
#   key:<x>     any other InfiniSim debug key, e.g. key:h (heart rate), key:s (steps)
# Example: sim-screenshot.sh build /tmp/shots shot swipe-up shot
# Requires: Xvfb, xdotool.
# Why "hold" instead of click: InfiniSim polls SDL_GetMouseState/GetKeyboardState once per
# frame, so xdotool's instant press+release is usually missed.
set -euo pipefail
BUILD=$(realpath "$1"); OUT=$(realpath -m "$2"); shift 2
mkdir -p "$OUT"
export DISPLAY=${DISPLAY:-:99}
rm -f "/tmp/.X${DISPLAY#:}-lock"
Xvfb "$DISPLAY" -screen 0 800x600x24 >/dev/null 2>&1 & XVFB=$!
trap 'kill $SIM $XVFB 2>/dev/null || true' EXIT
sleep 1
cd "$BUILD"
rm -f InfiniSim_*.png
./infinisim --hide-status >"$OUT/infinisim.log" 2>&1 & SIM=$!
xdotool mousemove 400 300   # centre of the 240x240 window (window sits at 280,180)
hold_mouse() { xdotool mousedown "$1"; sleep 0.25; xdotool mouseup "$1"; }
hold_key()   { xdotool keydown "$1"; sleep 0.25; xdotool keyup "$1"; }
# Boot completes only after the first input events arrive; poll until the display task is up.
for _ in $(seq 40); do
  hold_mouse 1; sleep 0.5
  grep -q 'displayapp task started' "$OUT/infinisim.log" && break
done
sleep 1
for a in "$@"; do
  case "$a" in
    shot) hold_key i ;;
    button) hold_mouse 3 ;;
    tap) hold_mouse 1 ;;
    swipe-up) hold_key Up ;;
    swipe-down) hold_key Down ;;
    swipe-left) hold_key Left ;;
    swipe-right) hold_key Right ;;
    key:*) hold_key "${a#key:}" ;;
    *) echo "unknown action $a" >&2; exit 2 ;;
  esac
  sleep 1.2   # PNG file names have 1 s resolution
done
mv InfiniSim_*.png "$OUT"/ 2>/dev/null || true
ls "$OUT"
