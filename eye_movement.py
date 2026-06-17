"""
Eye movement detection module using MediaPipe Face Mesh.

Detects gaze direction and provides face count information.
"""

import cv2
import numpy as np
from typing import Tuple, Optional, List


import mediapipe as mp

mp_face_mesh = mp.solutions.face_mesh

face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=5,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)
        



def get_face_count(frame):
    try:
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb_frame)

        if results.multi_face_landmarks:
            return len(results.multi_face_landmarks)

        return 0

    except Exception as e:
        print(f"Error in get_face_count: {e}")
        return 0


def process_eye_movement(frame: np.ndarray) -> Tuple[np.ndarray, str]:
    """
    Process eye movement from the frame and detect gaze direction.
    
    Uses MediaPipe Face Mesh to extract iris positions and determine
    if the person is looking left, right, up, down, or center.
    
    Args:
        frame (np.ndarray): Input video frame.
    
    Returns:
        Tuple: (frame_with_annotations, gaze_direction) where gaze_direction
               is one of: "Looking Left", "Looking Right", "Looking Up",
               "Looking Down", "Looking Center".
    """
    height, width = frame.shape[:2]
    gaze_direction = "Looking Center"
    
    try:
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = face_mesh.process(rgb_frame)

        if not results.multi_face_landmarks:
          return frame, gaze_direction

        landmarks = results.multi_face_landmarks[0]
        
        # Get key eye landmarks from MediaPipe Face Mesh (468 points)
        # Left eye indices: 33, 160, 158, 163, 145
        # Right eye indices: 362, 387, 385, 390, 373
        left_eye_points = np.array([
            [landmarks.landmark[point].x * width, landmarks.landmark[point].y * height]
            for point in [33, 160, 158, 163, 145]
        ], dtype=np.float32)
        
        right_eye_points = np.array([
            [landmarks.landmark[point].x * width, landmarks.landmark[point].y * height]
            for point in [362, 387, 385, 390, 373]
        ], dtype=np.float32)
        
        # Get iris centers from MediaPipe iris landmarks (indices 468, 469)
        try:
            left_iris = np.mean([
    [landmarks.landmark[i].x * width,
     landmarks.landmark[i].y * height]
    for i in [468,469,470,471,472]
], axis=0)

        except (IndexError, AttributeError):
            left_iris = np.mean(left_eye_points, axis=0)
        
        try:
            right_iris = np.mean([
    [landmarks.landmark[i].x * width,
     landmarks.landmark[i].y * height]
    for i in [473,474,475,476,477]
], axis=0)
        except (IndexError, AttributeError):
            right_iris = np.mean(right_eye_points, axis=0)
        
        # Draw eye rectangles
        left_eye_rect = cv2.boundingRect(left_eye_points.astype(np.int32))
        right_eye_rect = cv2.boundingRect(right_eye_points.astype(np.int32))
        
        cv2.rectangle(frame, (left_eye_rect[0], left_eye_rect[1]),
                      (left_eye_rect[0] + left_eye_rect[2], left_eye_rect[1] + left_eye_rect[3]),
                      (0, 255, 0), 2)
        cv2.rectangle(frame, (right_eye_rect[0], right_eye_rect[1]),
                      (right_eye_rect[0] + right_eye_rect[2], right_eye_rect[1] + right_eye_rect[3]),
                      (0, 255, 0), 2)
        
        # Draw iris circles
        cv2.circle(frame, (int(left_iris[0]), int(left_iris[1])), 4, (0, 0, 255), -1)
        cv2.circle(frame, (int(right_iris[0]), int(right_iris[1])), 4, (0, 0, 255), -1)
        
        # Calculate iris position relative to eye region
        left_eye_width = left_eye_rect[2]
        left_eye_height = left_eye_rect[3]
        right_eye_width = right_eye_rect[2]
        right_eye_height = right_eye_rect[3]
        
        if left_eye_width > 0 and left_eye_height > 0 and right_eye_width > 0 and right_eye_height > 0:
            # Normalize iris position within eye region (0.0 to 1.0)
            left_norm_x = (left_iris[0] - left_eye_rect[0]) / left_eye_width
            left_norm_y = (left_iris[1] - left_eye_rect[1]) / left_eye_height
            right_norm_x = (right_iris[0] - right_eye_rect[0]) / right_eye_width
            right_norm_y = (right_iris[1] - right_eye_rect[1]) / right_eye_height
            
            # Determine gaze direction based on iris position
            horizontal_threshold_left = 0.35
            horizontal_threshold_right = 0.65
            vertical_threshold_up = 0.35
            vertical_threshold_down = 0.65
            
            left_looking_left = left_norm_x < horizontal_threshold_left
            left_looking_right = left_norm_x > horizontal_threshold_right
            right_looking_left = right_norm_x < horizontal_threshold_left
            right_looking_right = right_norm_x > horizontal_threshold_right
            
            up = left_norm_y < vertical_threshold_up and right_norm_y < vertical_threshold_up
            down = left_norm_y > vertical_threshold_down and right_norm_y > vertical_threshold_down
            
            # Determine direction (require agreement from both eyes)
            if left_looking_left and right_looking_left:
                gaze_direction = "Looking Left"
            elif left_looking_right and right_looking_right:
                gaze_direction = "Looking Right"
            elif up:
                gaze_direction = "Looking Up"
            elif down:
                gaze_direction = "Looking Down"
            else:
                gaze_direction = "Looking Center"
    except Exception as e:
        print(f"Error in process_eye_movement: {e}")
    
    return frame, gaze_direction
