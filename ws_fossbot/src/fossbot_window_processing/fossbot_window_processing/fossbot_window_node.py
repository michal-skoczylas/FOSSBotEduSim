# Import necessary ROS2 libraries and message types
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
import cv2
import numpy as np


# Node for processing LIDAR data
class FossbotWindowNode(Node):
    # Initialization of the node
    def __init__(self):
        # Call the constructor of the parent class
        super().__init__("fossbot_window_node")
        self.declare_parameter("click_pos_topic", "/click_position")
        topic_name = (
            self.get_parameter("click_pos_topic").get_parameter_value().string_value
        )
        self.click_publisher = self.create_publisher(Point, topic_name, 10)
        # creating window
        self.width = 400
        self.height = 400
        self.target_speed = 0.0
        self.status_text = "klik"
        self.img = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        cv2.line(
            self.img,
            (0, self.height // 2),
            (self.width, self.height // 2),
            (255, 255, 255),
            2,
        )
        self.window_name = "Control window"
        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self.mouse_callback)
        self.timer = self.create_timer(0.05, self.timer_callback)
        self.get_logger().info("Window started")

    def mouse_callback(self, event, x, y, flags, param):

        if event == cv2.EVENT_LBUTTONDOWN:
            if y < self.height // 2:
                self.target_speed = 0.5
            else:
                self.target_speed = -0.5
        elif event == cv2.EVENT_RBUTTONDOWN:
            self.target_speed = 0.0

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
            self.target_speed = 0.0
            self.status_text = "STOP"

        msg = Point()
        msg.x = float(self.target_speed)
        msg.y = 0.0
        msg.z = 0.0
        self.click_publisher.publish(msg)


# Main function to initialize the ROS2 node
# and start spinning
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
