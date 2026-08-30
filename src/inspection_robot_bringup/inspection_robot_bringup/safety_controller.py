import time

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Bool

from .safety_logic import safe_command


class SafetyController(Node):
    def __init__(self):
        super().__init__('safety_controller')
        self.declare_parameter('scan_timeout', 1.0)
        self.scan_timeout = self.get_parameter(
            'scan_timeout').get_parameter_value().double_value
        self.blocked = True
        self.last_safety_update = 0.0
        self.last_input = Twist()
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Twist, '/cmd_vel_raw', self.command_cb, 10)
        self.create_subscription(Bool, '/obstacle_blocked', self.blocked_cb, 10)
        self.create_timer(0.1, self.watchdog_cb)
        self.get_logger().info(
            'Safety controller: /cmd_vel_raw -> /cmd_vel (fail-safe enabled)')

    def scan_fresh(self):
        return time.monotonic() - self.last_safety_update <= self.scan_timeout

    def publish_safe(self, command):
        output = Twist()
        output.linear.x, output.angular.z = safe_command(
            command.linear.x, command.angular.z,
            self.blocked, self.scan_fresh())
        self.publisher.publish(output)

    def command_cb(self, msg):
        self.last_input = msg
        self.publish_safe(msg)

    def blocked_cb(self, msg):
        was_blocked = self.blocked
        self.blocked = msg.data
        self.last_safety_update = time.monotonic()
        if self.blocked and not was_blocked:
            self.get_logger().warning('Forward motion blocked by LiDAR')
            self.publish_safe(self.last_input)
        elif not self.blocked and was_blocked:
            self.get_logger().info('Path clear; forward motion enabled')

    def watchdog_cb(self):
        if not self.scan_fresh() and self.last_input.linear.x > 0.0:
            self.publish_safe(self.last_input)


def main(args=None):
    rclpy.init(args=args)
    node = SafetyController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
