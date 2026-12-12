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
            DeclareLaunchArgument(
                "world",
                default_value="single_wall.sdf",
            ),
            sim_launch,
            fossbot_window_node,
        ]
    )
