from collections import deque

import cv2
import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from std_msgs.msg import String
import numpy as np


class DashboardNode(Node):
    def __init__(self):
        super().__init__("dashboard_node")

        # parametry
        self.declare_parameter("cmd_vel_topic", "/cmd_vel")
        self.declare_parameter("odom_topic", "/odom")
        self.declare_parameter("max_vel", 1.0)
        cmd_topic = (
            self.get_parameter("cmd_vel_topic").get_parameter_value().string_value
        )
        odom_topic = self.get_parameter("odom_topic").get_parameter_value().string_value
        self.max_vel = self.get_parameter("max_vel").get_parameter_value().double_value

        # subs
        self.cmd_sub = self.create_subscription(Twist, cmd_topic, self.cmd_callback, 10)
        self.odom_sub = self.create_subscription(
            Odometry, odom_topic, self.odom_callback, 10
        )

        # wykres
        self.latest_cmd = 0.0
        self.latest_odom = 0.0
        self.width = 600
        self.height = 400
        self.max_points = 200
        self.cmd_history = deque([0.0] * self.max_points, maxlen=self.max_points)
        self.odom_history = deque([0.0] * self.max_points, maxlen=self.max_points)
        self.window_name = "Predkosci (odom vs cmd)"
        cv2.namedWindow(self.window_name)
        self.timer = self.create_timer(0.05, self.timer_callback)
        self.get_logger().info(f"Plot start ")

    def cmd_callback(self, msg: Twist):
        self.latest_cmd = msg.linear.x

    def odom_callback(self, msg: Odometry):
        self.latest_odom = msg.twist.twist.linear.x

    def val_to_y(self, val: float) -> int:
        # Przelicza prędkość [-max_vel, +max_vel] na piksel Y (0 u góry, height na dole)
        margin = 30
        usable_half = (self.height // 2) - margin
        y = int((self.height // 2) - (val / self.max_vel) * usable_half)
        return int(np.clip(y, 0, self.height - 1))

    def draw_curve(self, img, data, color):
        pts = []
        step_x = self.width / (self.max_points - 1)
        for i, val in enumerate(data):
            x = int(i * step_x)
            y = self.val_to_y(val)
            pts.append([x, y])
        pts_array = np.array(pts, dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(img, [pts_array], isClosed=False, color=color, thickness=2)

    def timer_callback(self):
        # 1. Dopisz aktualne wartości do buforów
        self.cmd_history.append(self.latest_cmd)
        self.odom_history.append(self.latest_odom)

        # 2. Czyste tło i siatka (oś 0 oraz linie max/min)
        img = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        mid_y = self.height // 2
        cv2.line(img, (0, mid_y), (self.width, mid_y), (100, 100, 100), 1)
        cv2.line(
            img,
            (0, self.val_to_y(self.max_vel)),
            (self.width, self.val_to_y(self.max_vel)),
            (50, 50, 50),
            1,
        )
        cv2.line(
            img,
            (0, self.val_to_y(-self.max_vel)),
            (self.width, self.val_to_y(-self.max_vel)),
            (50, 50, 50),
            1,
        )

        # Opisy osi Y
        cv2.putText(
            img,
            f"+{self.max_vel:.1f}",
            (5, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (150, 150, 150),
            1,
        )
        cv2.putText(
            img,
            "0.0",
            (5, mid_y - 5),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (150, 150, 150),
            1,
        )
        cv2.putText(
            img,
            f"-{self.max_vel:.1f}",
            (5, self.height - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (150, 150, 150),
            1,
        )

        # 3. Rysowanie obu wykresów
        self.draw_curve(img, self.cmd_history, (0, 255, 0))  # Zielony: cmd_vel
        self.draw_curve(img, self.odom_history, (0, 165, 255))  # Pomarańczowy: odom

        # 4. Legenda z aktualnymi wartościami
        cv2.putText(
            img,
            f"cmd_vel: {self.latest_cmd:.2f} m/s",
            (80, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2,
        )
        cv2.putText(
            img,
            f"odom:    {self.latest_odom:.2f} m/s",
            (330, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 165, 255),
            2,
        )

        cv2.imshow(self.window_name, img)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)

    node = DashboardNode()
    rclpy.spin(node)

    # Destroy the node explicitly
    # (optional - otherwise it will be done automatically
    # when the garbage collector destroys the node object)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
