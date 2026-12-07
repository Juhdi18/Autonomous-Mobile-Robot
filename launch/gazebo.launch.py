import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    package_name = 'agv_juhdi'
    pkg_share = get_package_share_directory(package_name)
    xacro_file = os.path.join(pkg_share, 'urdf', 'agv_robot.urdf.xacro')
    pkg_parent_share = os.path.abspath(os.path.join(pkg_share, '..'))

    doc = xacro.parse(open(xacro_file))
    xacro.process_doc(doc, mappings={'mesh_scale': '1 1 1'})
    robot_xml = doc.toxml()
    robot_description = {'robot_description': robot_xml}

    set_gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=[pkg_parent_share]
    )
    set_ign_resource_path = SetEnvironmentVariable(
        name='IGN_GAZEBO_RESOURCE_PATH',
        value=[pkg_parent_share]
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ]),
        launch_arguments={'gz_args': '-r empty.sdf'}.items()
    )

    # Definisi Node RViz2
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        output='screen'
    )

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-string', robot_xml, '-name', 'agv_juhdi_robot', '-allow_renaming', 'true'],
        output='screen'
    )

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
    )

    diff_drive_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['diff_drive_controller', '--controller-manager', '/controller_manager'],
    )

    lift_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['lift_controller', '--controller-manager', '/controller_manager'],
    )

    return LaunchDescription([
        set_gz_resource_path,
        set_ign_resource_path,
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[robot_description]
        ),
        gazebo,
        diff_drive_spawner,
        lift_controller_spawner,
        spawn_entity,
        joint_state_broadcaster_spawner
    ])