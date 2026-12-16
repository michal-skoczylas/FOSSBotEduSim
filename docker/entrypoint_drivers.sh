#!/usr/bin/env bash
set -e

export XDG_RUNTIME_DIR=/tmp/runtime-root
mkdir -p "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"

source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash

if [ "${USE_NOVNC:-false}" = "true" ]; then
    rm -f /tmp/.X99-lock /tmp/.X11-unix/X99
    Xvfb :99 -screen 0 "${SCREEN_RESOLUTION:-1600x900x24}" -listen tcp -ac >/tmp/xvfb.log 2>&1 &

    for i in $(seq 1 50); do
        DISPLAY=:99 xdpyinfo >/dev/null 2>&1 && break
        sleep 0.2
    done

    export DISPLAY=:99
    fluxbox >/tmp/fluxbox.log 2>&1 &
    x11vnc -display :99 -forever -shared -nopw -rfbport 5900 -quiet >/tmp/x11vnc.log 2>&1 &
    websockify --web=/usr/share/novnc/ 6080 localhost:5900 >/tmp/novnc.log 2>&1 &
    echo "[drivers] noVNC ready at http://localhost:6080"
else
    export DISPLAY="${DISPLAY:-:0}"
    if ! xdpyinfo >/dev/null 2>&1; then
        echo "[drivers] Cannot connect to X display '${DISPLAY}'. On Ubuntu host run: xhost +local:docker" >&2
        exit 1
    fi
    echo "[drivers] Using native X11 display ${DISPLAY}."
fi

exec ros2 launch fossbot_educational_description single.launch.py \
    world:="${WORLD:-single_wall.sdf}" \
    rviz:="${START_RVIZ:-false}"
