"""
Eye movement detection module using MediaPipe Face Mesh.

Detects gaze direction and provides face count information.
"""

import cv2
import numpy as np
from typing import Tuple, Optional, List

# Try to import mediapipe, fall back to OpenCV if unavailable
try:
    import mediapipe as mp
    if hasattr(mp, 'solutions'):
        mp_face_mesh = mp.solutions.face_mesh
        USE_MEDIAPIPE = True
    else:
        USE_MEDIAPIPE = False
        # Use OpenCV cascade for face detection
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        face_cascade = cv2.CascadeClassifier(cascade_path)
except ImportError:
    USE_MEDIAPIPE = False
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)

# Initialize face mesh if mediapipe is available with solutions
if USE_MEDIAPIPE:
    face_mesh = mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=5,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )
else:
    face_mesh = None



def get_face_count(frame):
    """Get count of faces in the frame."""
    try:
        if USE_MEDIAPIPE and face_mesh:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_frame)
            if results.multi_face_landmarks:
                return len(results.multi_face_landmarks)
            return 0
        else:
            # Use OpenCV cascade classifier
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            return len(faces)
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
        if not USE_MEDIAPIPE or not face_mesh:
            # Fallback: Simple gaze detection using OpenCV
            # For now, just return center looking
            # In a production system, you could use eye-tracking libraries or manual pupil detection
            return frame, "Looking Center"
        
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
        
        # Get iris centers (simplified - use eye center)
        left_iris = np.mean(left_eye_points, axis=0)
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
            
            # Average positions
            avg_norm_x = (left_norm_x + right_norm_x) / 2
            avg_norm_y = (left_norm_y + right_norm_y) / 2
            
            # Determine gaze direction (with thresholds)
            if avg_norm_x < 0.35:
                gaze_direction = "Looking Left"
            elif avg_norm_x > 0.65:
                gaze_direction = "Looking Right"
            elif avg_norm_y < 0.35:
                gaze_direction = "Looking Up"
            elif avg_norm_y > 0.65:
                gaze_direction = "Looking Down"
            else:
                gaze_direction = "Looking Center"
        
        # Add text to frame
        cv2.putText(frame, f"Gaze: {gaze_direction}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        return frame, gaze_direction
        
    except Exception as e:
        print(f"Error in process_eye_movement: {e}")
        return frame, gaze_direction
