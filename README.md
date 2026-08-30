# ROS 2 자율주행 검사 로봇 시뮬레이터 V1

ROS 2 Humble + Gazebo Fortress(`ign gazebo`)용 differential-drive 검사 로봇이다. Gazebo의 360° LiDAR, odometry, TF를 `ros_gz_bridge`로 ROS에 연결하고, 기존 `lidar_obstacle_detector`가 1.0 m 이내 장애물을 감지하면 safety controller가 실제 전진 명령을 차단한다. 회전과 후진은 탈출을 위해 허용된다. LiDAR 데이터가 1초 이상 끊겨도 전진을 차단한다.

## 빌드

```bash
cd ~/robot_ws
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## 실행

첫 번째 터미널에서 전체 시뮬레이션을 실행한다.

```bash
source /opt/ros/humble/setup.bash
source ~/robot_ws/install/setup.bash
ros2 launch inspection_robot_bringup inspection_robot.launch.py
```

GUI가 없는 CI/WSL 세션에서는 같은 launch를 서버 모드로 실행한다.

```bash
ros2 launch inspection_robot_bringup inspection_robot.launch.py headless:=true rviz:=false
```

WSLg가 없는 환경에서는 launch 파일의 RViz/Gazebo GUI가 열리지 않을 수 있다. 시뮬레이션 노드 자체는 별도로 headless 실행할 수 있다.

두 번째 터미널에서 teleop의 출력 토픽을 반드시 `/cmd_vel_raw`로 remap한다.

```bash
source /opt/ros/humble/setup.bash
source ~/robot_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/cmd_vel_raw
```

`i`로 전진한다. 정면의 빨간 장애물에 약 1 m까지 접근하면 `/obstacle_blocked=True`가 되고 전진 속도만 0으로 바뀐다. `,`로 후진한 뒤 다시 전진할 수 있다.

## 확인 명령

```bash
ros2 node list
ros2 topic list
ros2 topic echo /lidar --once
ros2 topic echo /odom --once
ros2 topic echo /tf --once
ros2 topic echo /obstacle_state
ros2 topic echo /nearest_obstacle_distance
ros2 topic echo /cmd_vel_raw
ros2 topic echo /cmd_vel
```

GUI 없이 명령 발행으로도 시험할 수 있다.

```bash
# 2초 동안 전진 입력 (safety controller 입력)
ros2 topic pub -r 10 /cmd_vel_raw geometry_msgs/msg/Twist \
  "{linear: {x: 0.4}, angular: {z: 0.0}}"
```

## 장애물 이동

Fortress의 UserCommands 시스템과 `/world/inspection_world/set_pose` 서비스를 사용한다. 장애물을 로봇 바로 앞 0.8 m에 놓거나 멀리 이동할 수 있다.

```bash
ign service -s /world/inspection_world/set_pose \
  --reqtype ignition.msgs.Pose --reptype ignition.msgs.Boolean --timeout 1000 \
  --req 'name: "test_obstacle", position: {x: 0.8, y: 0, z: 0.5}'

ign service -s /world/inspection_world/set_pose \
  --reqtype ignition.msgs.Pose --reptype ignition.msgs.Boolean --timeout 1000 \
  --req 'name: "test_obstacle", position: {x: 4.0, y: 0, z: 0.5}'
```

정적 모델 이동이 설치된 Fortress 빌드에서 제한되면 Gazebo GUI에서 Entity tree의 `test_obstacle`을 선택한 뒤 Translate 도구로 옮길 수 있다.

## 테스트

```bash
colcon test --packages-select inspection_robot_bringup lidar_obstacle_detector
colcon test-result --verbose
```

토픽 흐름은 `teleop -> /cmd_vel_raw -> safety_controller -> /cmd_vel -> Gazebo`이며, `Gazebo /lidar -> obstacle_detector -> /obstacle_blocked -> safety_controller`이다.
