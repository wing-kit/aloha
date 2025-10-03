#!/usr/bin/env python3
"""
ROS2 Launch file for ALOHA 4-arm teleoperation system
Migrated from ROS1 XML launch file to ROS2 Python launch file
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    # Declare launch arguments
    robot_model_master_arg = DeclareLaunchArgument(
        'robot_model_master',
        default_value='wx250s',
        description='Master robot model'
    )
    
    robot_model_puppet_arg = DeclareLaunchArgument(
        'robot_model_puppet',
        default_value='vx300s',
        description='Puppet robot model'
    )
    
    base_link_master_arg = DeclareLaunchArgument(
        'base_link_master',
        default_value='base_link',
        description='Base link frame for master robots'
    )
    
    base_link_puppet_arg = DeclareLaunchArgument(
        'base_link_puppet',
        default_value='base_link',
        description='Base link frame for puppet robots'
    )
    
    launch_driver_arg = DeclareLaunchArgument(
        'launch_driver',
        default_value='true',
        description='Whether to launch robot drivers'
    )
    
    use_sim_arg = DeclareLaunchArgument(
        'use_sim',
        default_value='false',
        description='Use simulation mode'
    )
    
    # Get launch configurations
    robot_model_master = LaunchConfiguration('robot_model_master')
    robot_model_puppet = LaunchConfiguration('robot_model_puppet')
    base_link_master = LaunchConfiguration('base_link_master')
    base_link_puppet = LaunchConfiguration('base_link_puppet')
    launch_driver = LaunchConfiguration('launch_driver')
    use_sim = LaunchConfiguration('use_sim')
    
    # Get package share directory
    aloha_share = get_package_share_directory('aloha')
    
    # Config file paths
    master_modes_left = os.path.join(aloha_share, 'config', 'master_modes_left.yaml')
    puppet_modes_left = os.path.join(aloha_share, 'config', 'puppet_modes_left.yaml')
    master_modes_right = os.path.join(aloha_share, 'config', 'master_modes_right.yaml')
    puppet_modes_right = os.path.join(aloha_share, 'config', 'puppet_modes_right.yaml')
    
    # Find interbotix launch file share directory
    interbotix_share = FindPackageShare('interbotix_xsarm_control')
    
    # Include Interbotix xsarm_control launch files for each robot
    # NOTE: The exact launch file name may differ in ROS2 version
    # Check Interbotix ROS2 documentation for the correct launch file name
    
    master_left_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                interbotix_share,
                'launch',
                'xsarm_control.launch.py'  # Verify this filename in ROS2
            ])
        ]),
        launch_arguments={
            'robot_model': robot_model_master,
            'robot_name': 'master_left',
            'base_link_frame': base_link_master,
            'use_world_frame': 'false',
            'use_rviz': 'false',
            'mode_configs': master_modes_left,
            'use_sim': use_sim,
        }.items(),
        condition=launch_driver
    )
    
    master_right_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                interbotix_share,
                'launch',
                'xsarm_control.launch.py'
            ])
        ]),
        launch_arguments={
            'robot_model': robot_model_master,
            'robot_name': 'master_right',
            'base_link_frame': base_link_master,
            'use_world_frame': 'false',
            'use_rviz': 'false',
            'mode_configs': master_modes_right,
            'use_sim': use_sim,
        }.items(),
        condition=launch_driver
    )
    
    puppet_left_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                interbotix_share,
                'launch',
                'xsarm_control.launch.py'
            ])
        ]),
        launch_arguments={
            'robot_model': robot_model_puppet,
            'robot_name': 'puppet_left',
            'base_link_frame': base_link_puppet,
            'use_world_frame': 'false',
            'use_rviz': 'false',
            'mode_configs': puppet_modes_left,
            'use_sim': use_sim,
        }.items(),
        condition=launch_driver
    )
    
    puppet_right_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                interbotix_share,
                'launch',
                'xsarm_control.launch.py'
            ])
        ]),
        launch_arguments={
            'robot_model': robot_model_puppet,
            'robot_name': 'puppet_right',
            'base_link_frame': base_link_puppet,
            'use_world_frame': 'false',
            'use_rviz': 'false',
            'mode_configs': puppet_modes_right,
            'use_sim': use_sim,
        }.items(),
        condition=launch_driver
    )
    
    # Static transform publishers
    master_left_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='master_left_transform_broadcaster',
        arguments=['0', '-0.25', '0', '0', '0', '0', 'world', 'master_left/base_link']
    )
    
    master_right_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='master_right_transform_broadcaster',
        arguments=['0', '-0.25', '0', '0', '0', '0', 'world', 'master_right/base_link']
    )
    
    puppet_left_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='puppet_left_transform_broadcaster',
        arguments=['0', '0.25', '0', '0', '0', '0', 'world', 'puppet_left/base_link']
    )
    
    puppet_right_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='puppet_right_transform_broadcaster',
        arguments=['0', '0.25', '0', '0', '0', '0', 'world', 'puppet_right/base_link']
    )
    
    # USB Camera nodes
    # NOTE: Parameters syntax may vary depending on camera driver used
    # This example uses usb_cam ROS2 port
    # For RealSense cameras, use realsense2_camera package instead
    
    cam_high = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam_high',
        parameters=[{
            'video_device': '/dev/CAM_HIGH',
            'framerate': 60.0,
            'image_width': 640,
            'image_height': 480,
            'pixel_format': 'yuyv',
            'camera_frame_id': 'usb_cam',
            'io_method': 'mmap',
            'autofocus': False,
            'focus': 5,
            'autoexposure': True,
        }],
        output='screen'
    )
    
    cam_low = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam_low',
        parameters=[{
            'video_device': '/dev/CAM_LOW',
            'framerate': 60.0,
            'image_width': 640,
            'image_height': 480,
            'pixel_format': 'yuyv',
            'camera_frame_id': 'usb_cam',
            'io_method': 'mmap',
            'autofocus': False,
            'focus': 35,
            'autoexposure': True,
        }],
        output='screen'
    )
    
    cam_left_wrist = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam_left_wrist',
        parameters=[{
            'video_device': '/dev/CAM_LEFT_WRIST',
            'framerate': 60.0,
            'image_width': 640,
            'image_height': 480,
            'pixel_format': 'yuyv',
            'camera_frame_id': 'usb_cam',
            'io_method': 'mmap',
            'autofocus': False,
            'focus': 40,
            'autoexposure': True,
        }],
        output='screen'
    )
    
    cam_right_wrist = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam_right_wrist',
        parameters=[{
            'video_device': '/dev/CAM_RIGHT_WRIST',
            'framerate': 60.0,
            'image_width': 640,
            'image_height': 480,
            'pixel_format': 'yuyv',
            'camera_frame_id': 'usb_cam',
            'io_method': 'mmap',
            'autofocus': False,
            'focus': 40,
            'autoexposure': True,
        }],
        output='screen'
    )
    
    # Create launch description
    ld = LaunchDescription()
    
    # Add launch arguments
    ld.add_action(robot_model_master_arg)
    ld.add_action(robot_model_puppet_arg)
    ld.add_action(base_link_master_arg)
    ld.add_action(base_link_puppet_arg)
    ld.add_action(launch_driver_arg)
    ld.add_action(use_sim_arg)
    
    # Add robot launches
    ld.add_action(master_left_launch)
    ld.add_action(master_right_launch)
    ld.add_action(puppet_left_launch)
    ld.add_action(puppet_right_launch)
    
    # Add transform broadcasters
    ld.add_action(master_left_tf)
    ld.add_action(master_right_tf)
    ld.add_action(puppet_left_tf)
    ld.add_action(puppet_right_tf)
    
    # Add camera nodes
    ld.add_action(cam_high)
    ld.add_action(cam_low)
    ld.add_action(cam_left_wrist)
    ld.add_action(cam_right_wrist)
    
    return ld
