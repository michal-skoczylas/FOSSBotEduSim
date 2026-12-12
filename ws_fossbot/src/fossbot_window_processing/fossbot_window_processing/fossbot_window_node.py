import cv2
import numpy as np
import rclpy
from geometry_msgs.msg import Point, Twist
from rclpy.node import Node


class FossbotWindowNode(Node):
    def __init__(self):
        super().__init__("fossbot_window_node")

        # Parametry
        self.declare_parameter("click_pos_topic", "/click_position")
        self.declare_parameter("cmd_vel_topic", "/cmd_vel")

        click_topic = (
            self.get_parameter("click_pos_topic").get_parameter_value().string_value
        )
        cmd_topic = (
            self.get_parameter("cmd_vel_topic").get_parameter_value().string_value
        )

        # Publishery i Subscriber
        self.click_publisher = self.create_publisher(Point, click_topic, 10)
        self.cmd_publisher = self.create_publisher(Twist, cmd_topic, 10)
        self.click_sub = self.create_subscription(
            Point, click_topic, self.click_callback, 10
        )

        # Ustawienia okna
        self.width = 400
        self.height = 400
        self.status_text = "STOP"
        self.window_name = "Control window"

        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self.mouse_callback)
        self.timer = self.create_timer(0.05, self.timer_callback)
        self.get_logger().info("Window started")

    def mouse_callback(self, event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            tmp_point = Point(x=float(x), y=float(y), z=0.0)
            self.click_publisher.publish(tmp_point)
        elif event == cv2.EVENT_RBUTTONDOWN:
            tmp_point = Point(x=-1.0, y=-1.0, z=0.0)
            self.click_publisher.publish(tmp_point)

    def timer_callback(self):
        img = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        cv2.line(
            img,
            (0, self.height // 2),
            (self.width, self.height // 2),
            (255, 255, 255),
            2,
        )
        cv2.putText(
            img, "KLIK: PRZOD", (110, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2
        )
        cv2.putText(
            img, "KLIK: TYL", (130, 290), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2
        )
        cv2.putText(
            img,
            f"Stan: {self.status_text}",
            (20, 380),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 0),
            2,
        )

        cv2.imshow(self.window_name, img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord(" "):
            self.click_publisher.publish(Point(x=-1.0, y=-1.0, z=0.0))

    def click_callback(self, msg: Point):
        tmp_cmd_vel = Twist()

        if msg.x < 0 or msg.y < 0:
            tmp_cmd_vel.linear.x = 0.0
            self.status_text = "STOP"
        elif msg.y < self.height / 2:
            tmp_cmd_vel.linear.x = 0.5
            self.status_text = "PRZOD (0.5)"
        else:
            tmp_cmd_vel.linear.x = -0.5
            self.status_text = "TYL (-0.5)"

        self.cmd_publisher.publish(tmp_cmd_vel)


def main(args=None):
    rclpy.init(args=args)
    node = FossbotWindowNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
