import os
import subprocess
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    xacro_file = '/root/ros2_ws/src/agv_juhdi/urdf/agv_robot.urdf.xacro'
    mesh_scale_val = '1 1 1'
    
    robot_xml = subprocess.check_output([
        'xacro', xacro_file,
        f'mesh_scale:={mesh_scale_val}'
    ]).decode('utf-8')

    robot_description = {'robot_description': robot_xml}

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[robot_description]
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            output='screen'
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            output='screen'
        )
    ])