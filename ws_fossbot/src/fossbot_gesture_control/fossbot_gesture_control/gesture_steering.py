import os
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision

# MediaPipe hand landmark indices (21 points per hand)
THUMB_TIP = 4
INDEX_MCP, INDEX_PIP, INDEX_TIP = 5, 6, 8
MIDDLE_PIP, MIDDLE_TIP = 10, 12
RING_PIP, RING_TIP = 14, 16
PINKY_PIP, PINKY_TIP = 18, 20

FORWARD_SPEED = 0.2  # metres per second
TURN_SPEED = 0.5  # radians per second


def finger_extended(landmarks, tip, pip):
    return landmarks[tip].y < landmarks[pip].y


def classify_gesture(landmarks):
    """Return one of 'forward', 'back', 'left', 'right' or 'stop'.

    `landmarks` is a list of 21 points, each with `.x` and `.y` in [0, 1].
    x grows to the right, y grows downward.
    """
    # thumb = finger_extended(landmarks,THUMB_TIP)
    index = finger_extended(landmarks, INDEX_TIP, INDEX_PIP)
    middle = finger_extended(landmarks, MIDDLE_TIP, MIDDLE_PIP)
    ring = finger_extended(landmarks, RING_TIP, RING_PIP)
    pinky = finger_extended(landmarks, PINKY_TIP, PINKY_PIP)
    # TODO (Step 5): replace this with the gesture rules.
    forward = index and not (middle or ring or pinky)
    back = index and middle and ring and pinky
    fingers_folded = not (index or middle or ring or pinky)
    right_forward = index and pinky and not (middle or ring)
    left_forward = middle and not (index or ring or pinky)
    if forward:
        return "forward"
    elif back:
        return "back"
    elif right_forward:
        return "right_forward"
    elif left_forward:
        return "left_forward"
    elif fingers_folded:
        dx = landmarks[THUMB_TIP].x - landmarks[INDEX_MCP].x
        if abs(dx) > 0.05:
            return "left" if dx < 0 else "right"
    return "stop"


def gesture_to_twist(gesture):
    """Turn a gesture label into a Twist velocity command."""
    twist = Twist()
    # TODO (Step 6): set twist.linear.x / twist.angular.z for each gesture.
    if gesture == "forward":
        twist.linear.x = FORWARD_SPEED
    elif gesture == "back":
        twist.linear.x = -FORWARD_SPEED
    elif gesture == "left":
        twist.angular.z = TURN_SPEED
    elif gesture == "right":
        twist.angular.z = -TURN_SPEED
    elif gesture == "right_forward":
        twist.linear.x = FORWARD_SPEED
        twist.angular.z = TURN_SPEED / 2
    elif gesture == "left_forward":
        twist.linear.x = FORWARD_SPEED
        twist.angular.z = -TURN_SPEED / 2
    # "stop": leave the Twist at zero
    return twist


class GestureSteering(Node):
    def __init__(self):
        super().__init__("gesture_steering")
        self.declare_parameter("cmd_vel_topic", "/cmd_vel")
        self.declare_parameter(
            "model_path", os.path.expanduser("~/hand_landmarker.task")
        )
        self.declare_parameter("camera_index", 0)

        cmd_vel_topic = (
            self.get_parameter("cmd_vel_topic").get_parameter_value().string_value
        )
        model_path = os.path.expanduser(
            self.get_parameter("model_path").get_parameter_value().string_value
        )
        camera_index = (
            self.get_parameter("camera_index").get_parameter_value().integer_value
        )

        if not os.path.exists(model_path):
            msg = f"Hand landmarker model not found at: {model_path}"
            self.get_logger().error(msg)
            raise FileNotFoundError(msg)

        self.publisher = self.create_publisher(Twist, cmd_vel_topic, 10)

        options = vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=model_path), num_hands=1
        )
        self.landmarker = vision.HandLandmarker.create_from_options(options)

        self.capture = cv2.VideoCapture(camera_index)  # 0 = default webcam
        if not self.capture.isOpened():
            self.get_logger().error(
                f"Failed to open camera index {camera_index}. "
                "Verify that the webcam /dev/video* device is connected and mapped into the container."
            )
        self.timer = self.create_timer(0.1, self.process_frame)  # 10 Hz

    def process_frame(self):
        ok, frame = self.capture.read()
        if not ok:
            return
        frame = cv2.flip(frame, 1)  # mirror, so it feels natural
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self.landmarker.detect(
            mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        )

        gesture = "stop"
        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]
            gesture = classify_gesture(landmarks)
            self.draw_landmarks(frame, landmarks)

        self.publisher.publish(gesture_to_twist(gesture))

        cv2.putText(
            frame, gesture, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2
        )
        cv2.imshow("Gesture steering", frame)
        cv2.waitKey(1)

    def draw_landmarks(self, frame, landmarks):
        h, w = frame.shape[:2]
        for lm in landmarks:
            cv2.circle(frame, (int(lm.x * w), int(lm.y * h)), 4, (0, 0, 255), -1)


def main():
    rclpy.init()
    node = GestureSteering()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.publisher.publish(Twist())  # stop the robot on exit
        node.capture.release()
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
