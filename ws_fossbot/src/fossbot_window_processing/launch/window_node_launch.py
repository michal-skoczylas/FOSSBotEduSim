import os

from ament_index_python.packages import PackageNotFoundError, get_package_share_directory
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

from launch import LaunchDescription


def generate_launch_description():
    click_topic = LaunchConfiguration("click_pos_topic", default="/click_position")
    cmd_vel_topic = LaunchConfiguration("cmd_vel_topic", default="/cmd_vel")
    odom_topic = LaunchConfiguration("odom_topic", default="/odom")
    world = LaunchConfiguration("world", default="single_wall.sdf")
    launch_sim = LaunchConfiguration("launch_sim", default="true")
    enable_window = LaunchConfiguration("enable_window", default="true")
    enable_dashboard = LaunchConfiguration("enable_dashboard", default="true")
    enable_gesture = LaunchConfiguration("enable_gesture", default="false")
    camera_index = LaunchConfiguration("camera_index", default="0")
    model_path = LaunchConfiguration(
        "model_path", default=os.path.expanduser("~/hand_landmarker.task")
    )

    fossbot_window_node = Node(
        package="fossbot_window_processing",
        executable="fossbot_window_node",
        name="fossbot_window_node",
        condition=IfCondition(enable_window),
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
        condition=IfCondition(enable_dashboard),
        parameters=[
            {"cmd_vel_topic": cmd_vel_topic, "odom_topic": odom_topic, "max_vel": 1.0}
        ],
    )

    gesture_node = Node(
        package="fossbot_gesture_control",
        executable="gesture_steering",
        name="gesture_steering",
        condition=IfCondition(enable_gesture),
        parameters=[
            {
                "cmd_vel_topic": cmd_vel_topic,
                "camera_index": ParameterValue(camera_index, value_type=int),
                "model_path": model_path,
            }
        ],
    )

    try:
        sim_pkg_dir = get_package_share_directory("fossbot_educational_description")
        sim_launch = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    sim_pkg_dir,
                    "launch",
                    "single.launch.py",
                )
            ),
            launch_arguments={"world": world}.items(),
            condition=IfCondition(launch_sim),
        )
    except PackageNotFoundError:
        sim_launch = None

    return LaunchDescription(
        [
            DeclareLaunchArgument("click_pos_topic", default_value="/click_position"),
            DeclareLaunchArgument("cmd_vel_topic", default_value="/cmd_vel"),
            DeclareLaunchArgument("odom_topic", default_value="/odom"),
            DeclareLaunchArgument(
                "world",
                default_value="single_wall.sdf",
            ),
            DeclareLaunchArgument(
                "launch_sim",
                default_value="true",
                description="Start FOSSBot Gazebo simulation alongside control nodes",
            ),
            DeclareLaunchArgument("enable_window", default_value="true"),
            DeclareLaunchArgument("enable_dashboard", default_value="true"),
            DeclareLaunchArgument("enable_gesture", default_value="false"),
            DeclareLaunchArgument("camera_index", default_value="0"),
            DeclareLaunchArgument(
                "model_path",
                default_value=os.path.expanduser("~/hand_landmarker.task"),
            ),
            *([sim_launch] if sim_launch is not None else []),
            fossbot_window_node,
            dashboard_node,
            gesture_node,
        ]
    )
