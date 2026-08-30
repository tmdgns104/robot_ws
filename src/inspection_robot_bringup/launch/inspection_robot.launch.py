import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = get_package_share_directory('inspection_robot_bringup')
    world = os.path.join(share, 'worlds', 'inspection_world.sdf')
    rviz = os.path.join(share, 'rviz', 'inspection_robot.rviz')
    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false'),
        DeclareLaunchArgument('rviz', default_value='true'),
        ExecuteProcess(cmd=['ign', 'gazebo', '-r', world], output='screen',
                       condition=UnlessCondition(LaunchConfiguration('headless'))),
        ExecuteProcess(cmd=['ign', 'gazebo', '-r', '-s', world], output='screen',
                       condition=IfCondition(LaunchConfiguration('headless'))),
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen',
             arguments=[
                 '/inspection_robot/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
                 '/inspection_robot/lidar@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan',
                 '/inspection_robot/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
                 '/inspection_robot/tf@tf2_msgs/msg/TFMessage[ignition.msgs.Pose_V',
                 '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock',
             ], remappings=[
                 ('/inspection_robot/cmd_vel', '/cmd_vel'),
                 ('/inspection_robot/lidar', '/lidar'),
                 ('/inspection_robot/odom', '/odom'),
                 ('/inspection_robot/tf', '/tf'),
             ]),
        Node(package='lidar_obstacle_detector', executable='obstacle_detector',
             parameters=[{'use_sim_time': True, 'warning_distance': 1.0}], output='screen'),
        Node(package='inspection_robot_bringup', executable='safety_controller',
             parameters=[{'use_sim_time': True, 'scan_timeout': 1.0}], output='screen'),
        Node(package='rviz2', executable='rviz2', arguments=['-d', rviz],
             parameters=[{'use_sim_time': True}], output='screen',
             condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
