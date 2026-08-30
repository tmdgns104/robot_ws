import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool, Float32, String


class LidarObstacleDetector(Node):

    def __init__(self):
        super().__init__('lidar_obstacle_detector')

        self.declare_parameter('warning_distance', 1.0)
        self.warning_distance = self.get_parameter(
            'warning_distance').get_parameter_value().double_value
        self.last_state = None

        self.state_publisher = self.create_publisher(
            String, '/obstacle_state', 10)
        self.blocked_publisher = self.create_publisher(
            Bool, '/obstacle_blocked', 10)
        self.distance_publisher = self.create_publisher(
            Float32, '/nearest_obstacle_distance', 10)

        self.subscription = self.create_subscription(
            LaserScan,
            '/lidar',
            self.scan_callback,
            10
        )

        self.get_logger().info('LiDAR obstacle detector started.')

    def scan_callback(self, msg):
        valid_ranges = [
            distance
            for distance in msg.ranges
            if math.isfinite(distance)
            and msg.range_min <= distance <= msg.range_max
        ]

        if not msg.ranges:
            current_state = 'NO_DATA'

            self.state_publisher.publish(String(data=current_state))
            # Fail safe: missing scans must not permit blind forward motion.
            self.blocked_publisher.publish(Bool(data=True))

            if current_state != self.last_state:
                self.get_logger().warning('No obstacle data detected.')
                self.last_state = current_state

            return

        # LaserScan uses +inf for rays with no return. That is valid clear-space
        # data, not a sensor failure.
        min_distance = min(valid_ranges) if valid_ranges else msg.range_max

        if min_distance <= self.warning_distance:
            current_state = 'WARNING'
        else:
            current_state = 'SAFE'

        self.state_publisher.publish(String(data=current_state))
        self.blocked_publisher.publish(Bool(data=current_state == 'WARNING'))
        self.distance_publisher.publish(Float32(data=min_distance))

        # 상태가 바뀔 때만 로그 출력
        if current_state == self.last_state:
            return

        if current_state == 'WARNING':
            self.get_logger().warning(
                f'WARNING! Obstacle too close: {min_distance:.2f} m'
            )
        else:
            self.get_logger().info(
                f'SAFE - Nearest obstacle: {min_distance:.2f} m'
            )

        self.last_state = current_state


def main(args=None):
    rclpy.init(args=args)

    node = LidarObstacleDetector()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
