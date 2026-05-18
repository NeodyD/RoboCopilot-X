"""Launch the laser_listener node."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([
        DeclareLaunchArgument("namespace", default_value=""),
        Node(
            package="laser_listener_pkg",
            executable="laser_listener",
            namespace=LaunchConfiguration("namespace"),
            output="screen",
        ),
    ])