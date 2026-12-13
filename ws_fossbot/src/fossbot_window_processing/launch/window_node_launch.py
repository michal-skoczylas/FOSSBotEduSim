import os

from ament_index_python.packages import get_package_share_directory
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from launch import LaunchDescription


def generate_launch_description():
    click_topic = LaunchConfiguration("click_pos_topic", default="/click_position")
    cmd_vel_topic = LaunchConfiguration("cmd_vel_topic", default="/cmd_vel")
    odom_topic = LaunchConfiguration("odom_topic", default="/odom")
    world = LaunchConfiguration("world", default="single_wall.sdf")

    fossbot_window_node = Node(
        package="fossbot_window_processing",
        executable="fossbot_window_node",
        name="fossbot_window_node",
        parameters=[
            {
                "click_pos_topic": click_topic,
                "cmd_vel_topic": cmd_vel_topic,
            }
        ],
    )

    dashboard_node = Node(
        package="fossbot_dashboard_processing",
        executable="fossbot_dashboard_node",
        name="fossbot_dashboard_node",
        parameters=[
            {"cmd_vel_topic": cmd_vel_topic, "odom_topic": odom_topic, "max_vel": 1.0}
        ],
    )

    sim_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("fossbot_educational_description"),
                "launch",
                "single.launch.py",
            )
        ),
        launch_arguments={"world": world}.items(),
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("click_pos_topic", default_value="/click_position"),
            DeclareLaunchArgument("cmd_vel_topic", default_value="/cmd_vel"),
            DeclareLaunchArgument("odom_topic", default_value="/odom"),
            DeclareLaunchArgument(
                "world",
                default_value="single_wall.sdf",
            ),
            sim_launch,
            fossbot_window_node,
            dashboard_node,
        ]
    )
