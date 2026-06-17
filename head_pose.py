"""
Head pose estimation module using MediaPipe Face Mesh.

Detects head position and orientation (yaw, pitch, roll) using facial landmarks
and perspective-n-point (PnP) solving.
"""

import cv2
import mediapipe as mp
import numpy as np
import math
from collections import deque
from typing import Tuple, Optional

# Initialize MediaPipe Face Mesh
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ==============================================================================
# 3D MODEL POINTS (Using MediaPipe Face Mesh landmarks)
# ==============================================================================

model_points = np.array([
    (0.0, 0.0, 0.0),        # Nose tip (landmark 1)
    (0.0, -50.0, -10.0),    # Chin (landmark 152)
    (-30.0, 40.0, -10.0),   # Left eye (landmark 33)
    (30.0, 40.0, -10.0),    # Right eye (landmark 263)
    (-25.0, -30.0, -10.0),  # Left mouth (landmark 61)
    (25.0, -30.0, -10.0)    # Right mouth (landmark 291)
], dtype=np.float64)

# ==============================================================================
# CAMERA CALIBRATION
# ==============================================================================

# Assume standard 640x480 resolution
# FOCAL_LENGTH = 640
# CENTER = (320, 240)
# CAMERA_MATRIX = np.array([
#     [FOCAL_LENGTH, 0, CENTER[0]],
#     [0, FOCAL_LENGTH, CENTER[1]],
#     [0, 0, 1]
# ], dtype=np.float64)

DIST_COEFFS = np.zeros((4, 1))  # Assuming no lens distortion

# ==============================================================================
# SMOOTHING AND STATE TRACKING
# ==============================================================================

ANGLE_HISTORY_SIZE = 10
yaw_history = deque(maxlen=ANGLE_HISTORY_SIZE)
pitch_history = deque(maxlen=ANGLE_HISTORY_SIZE)
roll_history = deque(maxlen=ANGLE_HISTORY_SIZE)

previous_state = "Looking at Screen"


# ==============================================================================
# HEAD POSE CALCULATION
# ==============================================================================

def get_head_pose_angles(image_points: np.ndarray) -> Tuple[float, float, float]:
    """
    Calculate head pose angles (pitch, yaw, roll) using PnP solver.
    
    Args:
        image_points (np.ndarray): 2D image coordinates of facial landmarks.
    
    Returns:
        Tuple: Exactly (pitch, yaw, roll) angles in degrees. Always returns a tuple.
    """
    try:
        width = image_points[:, 0].max()
        height = image_points[:, 1].max()

        focal_length = width

        camera_matrix = np.array([
        [focal_length, 0, width / 2],
        [0, focal_length, height / 2],
        [0, 0, 1]   
        ], dtype=np.float64)
        
        success, rotation_vector, translation_vector = cv2.solvePnP(
         model_points,
        image_points,
         camera_matrix,
        DIST_COEFFS,
        flags=cv2.SOLVEPNP_ITERATIVE
)
        
        if not success:
            return (0.0, 0.0, 0.0)

        # Convert rotation vector to rotation matrix
        rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
        
        # Extract angles using the rotation matrix
        sy = math.sqrt(rotation_matrix[0, 0]**2 + rotation_matrix[1, 0]**2)
        singular = sy < 1e-6

        if not singular:
            pitch = math.atan2(rotation_matrix[2, 1], rotation_matrix[2, 2])
            yaw = math.atan2(-rotation_matrix[2, 0], sy)
            roll = math.atan2(rotation_matrix[1, 0], rotation_matrix[0, 0])
        else:
            pitch = math.atan2(-rotation_matrix[1, 2], rotation_matrix[1, 1])
            yaw = math.atan2(-rotation_matrix[2, 0], sy)
            roll = 0.0

        return (np.degrees(pitch), np.degrees(yaw), np.degrees(roll))
    except Exception:
        return (0.0, 0.0, 0.0)


def smooth_angle(angle_history: deque, new_angle: float) -> float:
    """
    Apply moving average smoothing to angle measurements.
    
    Args:
        angle_history (deque): History of angle measurements.
        new_angle (float): New angle measurement to add.
    
    Returns:
        float: Smoothed angle value.
    """
    angle_history.append(new_angle)
    return np.mean(angle_history)


def process_head_pose(frame: np.ndarray, calibrated_angles: Optional[Tuple[float, float, float]] = None) -> Tuple[np.ndarray, str]:
    """
    Process head pose from frame and detect head direction.
    
    During calibration (first 5 seconds), captures the neutral head position.
    After calibration, detects if head is turned left, right, up, or down.
    Uses MediaPipe Face Mesh for robust head rotation detection.
    
    Args:
        frame (np.ndarray): Input video frame.
        calibrated_angles (Tuple, optional): Calibrated neutral angles (pitch, yaw, roll).
                                             If None, system is in calibration mode.
    
    Returns:
        Tuple: (frame_with_annotations, head_direction) where head_direction
               is one of: "Looking at Screen", "Looking Left", "Looking Right",
               "Looking Up", "Looking Down".
    """
    global previous_state
    
    height, width = frame.shape[:2]
    head_direction = "Looking at Screen"
    
    # Convert to RGB for MediaPipe
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)
    
    if not results.multi_face_landmarks:
        return frame, head_direction
    
    landmarks = results.multi_face_landmarks[0]
    
    # Extract 2D image coordinates of facial landmarks for PnP
    # Using MediaPipe Face Mesh landmarks (468 points)
    image_points = np.array([
        [landmarks.landmark[1].x * width, landmarks.landmark[1].y * height],      # Nose tip (1)
        [landmarks.landmark[152].x * width, landmarks.landmark[152].y * height],  # Chin (152)
        [landmarks.landmark[33].x * width, landmarks.landmark[33].y * height],    # Left eye (33)
        [landmarks.landmark[263].x * width, landmarks.landmark[263].y * height],  # Right eye (263)
        [landmarks.landmark[61].x * width, landmarks.landmark[61].y * height],    # Left mouth (61)
        [landmarks.landmark[291].x * width, landmarks.landmark[291].y * height]   # Right mouth (291)
    ], dtype=np.float64)
    
    # Get head pose angles
    angles = get_head_pose_angles(image_points)
    
    # Ensure angles is always a tuple of 3 values
    if angles is None or len(angles) != 3:
        angles = (0.0, 0.0, 0.0)
    
    # Apply smoothing to angles for stability
    pitch = smooth_angle(pitch_history, angles[0])
    yaw = smooth_angle(yaw_history, angles[1])
    roll = smooth_angle(roll_history, angles[2])
    
    # During calibration, return the current angles as the calibrated baseline
    if calibrated_angles is None:
        return frame, (pitch, yaw, roll)
    
    # Ensure calibrated_angles is a tuple of 3 values
    if not isinstance(calibrated_angles, tuple) or len(calibrated_angles) != 3:
        calibrated_angles = (0.0, 0.0, 0.0)
    
    # Compare current angles to calibrated angles to determine head direction
    pitch_offset, yaw_offset, roll_offset = calibrated_angles
    
    # Thresholds for detecting head movement (in degrees)
    from utils import PITCH_THRESHOLD, YAW_THRESHOLD, ROLL_THRESHOLD
    
    # Determine current head direction based on angle differences
    if (abs(yaw - yaw_offset) <= YAW_THRESHOLD and 
        abs(pitch - pitch_offset) <= PITCH_THRESHOLD and 
        abs(roll - roll_offset) <= ROLL_THRESHOLD):
        current_state = "Looking at Screen"
    elif yaw < yaw_offset - YAW_THRESHOLD:
     current_state = "Looking Left"

    elif yaw > yaw_offset + YAW_THRESHOLD:
     current_state = "Looking Right"

    elif pitch > pitch_offset + PITCH_THRESHOLD:
      current_state = "Looking Up"

    elif pitch < pitch_offset - PITCH_THRESHOLD:
     current_state = "Looking Down"
    elif abs(roll - roll_offset) > 7:
        current_state = "Tilted"
    else:
        # Maintain previous state for stability
        current_state = previous_state
    
    previous_state = current_state
    head_direction = current_state
    
    return frame, head_direction
