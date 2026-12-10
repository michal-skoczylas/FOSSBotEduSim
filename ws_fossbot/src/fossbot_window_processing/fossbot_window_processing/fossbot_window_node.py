# Import necessary ROS2 libraries and message types
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

# Node for processing LIDAR data
class FossbotLidarNode(Node):
 # Initialization of the node
 def __init__(self):
 # Call the constructor of the parent class
    super().__init__('fossbot_lidar_node')

 # Create a subscriber to the /scan topic
 # with LaserScan message type
 # The callback function is scan_callback
 # and the queue size is 10
 self.subscriber = self.create_subscription(
 LaserScan,
 '/scan',
 self.scan_callback,
 10
 )

 # Callback function to process incoming LIDAR scans
 def scan_callback(self, msg):
 # This is the ROS2 logging approach
 # Apart from `.info()`, you can also use `.debug()`,
 # `.warn()`, `.error()`, and `.fatal()`
 # for different log levels
 self.get_logger().info('Received a LIDAR scan')

# Main function to initialize the ROS2 node
# and start spinning
def main(args=None):
 rclpy.init(args=args)
 node = FossbotLidarNode()
 rclpy.spin(node)
 node.destroy_node()
 rclpy.shutdown()

if __name__ == '__main__':
 main()