#!/usr/bin/env bash
set -e

export XDG_RUNTIME_DIR=/tmp/runtime-root
mkdir -p "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"

source /opt/ros/jazzy/setup.bash
source /ros2_ws/install/setup.bash

export DISPLAY="${DISPLAY:-drivers:99}"
echo "[control] Waiting for X display ${DISPLAY}..."
until xdpyinfo >/dev/null 2>&1; do
    sleep 0.5
done
echo "[control] Connected to X display ${DISPLAY}."

exec ros2 launch fossbot_window_processing window_node_launch.py \
    launch_sim:=false \
    click_pos_topic:="${CLICK_POS_TOPIC:-/click_position}" \
    cmd_vel_topic:="${CMD_VEL_TOPIC:-/cmd_vel}" \
    odom_topic:="${ODOM_TOPIC:-/odom}"
