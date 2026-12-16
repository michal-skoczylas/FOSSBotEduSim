#!/usr/bin/env bash
set -e

export XDG_RUNTIME_DIR=/tmp/runtime-root
mkdir -p "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"

source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash

export DISPLAY="${DISPLAY:-:0}"
echo "[control] Waiting for X display ${DISPLAY}..."
until xdpyinfo >/dev/null 2>&1; do
    echo "[control] Still waiting for X display ${DISPLAY} (if on Ubuntu host, ensure: xhost +local:docker)..."
    sleep 1
done
echo "[control] Connected to X display ${DISPLAY}."

CONTROL_MODE="${CONTROL_MODE:-gesture}"
case "$CONTROL_MODE" in
    gesture)
        DEFAULT_GESTURE=true
        DEFAULT_WINDOW=false
        DEFAULT_DASHBOARD=true
        ;;
    window)
        DEFAULT_GESTURE=false
        DEFAULT_WINDOW=true
        DEFAULT_DASHBOARD=true
        ;;
    all)
        DEFAULT_GESTURE=true
        DEFAULT_WINDOW=true
        DEFAULT_DASHBOARD=true
        ;;
    *)
        echo "[control] Unknown CONTROL_MODE='${CONTROL_MODE}' (expected: gesture, window, all)" >&2
        exit 1
        ;;
esac

ENABLE_GESTURE="${ENABLE_GESTURE:-$DEFAULT_GESTURE}"
ENABLE_WINDOW="${ENABLE_WINDOW:-$DEFAULT_WINDOW}"
ENABLE_DASHBOARD="${ENABLE_DASHBOARD:-$DEFAULT_DASHBOARD}"

exec ros2 launch fossbot_window_processing window_node_launch.py \
    launch_sim:=false \
    enable_window:="${ENABLE_WINDOW}" \
    enable_dashboard:="${ENABLE_DASHBOARD}" \
    enable_gesture:="${ENABLE_GESTURE}" \
    camera_index:="${CAMERA_INDEX:-0}" \
    model_path:="${MODEL_PATH:-/root/hand_landmarker.task}" \
    click_pos_topic:="${CLICK_POS_TOPIC:-/click_position}" \
    cmd_vel_topic:="${CMD_VEL_TOPIC:-/cmd_vel}" \
    odom_topic:="${ODOM_TOPIC:-/odom}"
