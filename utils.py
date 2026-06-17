"""
Utility module for the AI-Based Intelligent Online Proctoring System.

Contains configuration constants, state management, and helper functions.
"""

import time
from typing import Dict, Optional
from collections import deque

# ==============================================================================
# CONFIGURATION CONSTANTS
# ==============================================================================

CALIBRATION_TIME = 5  # Time (seconds) to calibrate head pose
MOBILE_CONFIDENCE = 0.6  # YOLO confidence threshold for mobile detection
NO_FACE_TIMEOUT = 3  # Time (seconds) before flagging no face event
MULTIPLE_FACE_TIMEOUT = 3  # Time (seconds) before flagging multiple faces event
EVENT_TIMEOUT = 3  # Time (seconds) to detect sustained suspicious behavior
WARNING_THRESHOLD = 5  # Suspicion score threshold for WARNING verdict
SUSPICIOUS_THRESHOLD = 15  # Suspicion score threshold for SUSPICIOUS verdict

# Face detection stability constants
FACE_DETECTION_BUFFER_SIZE = 10  # Number of frames to buffer for smoothing
FACE_DETECTION_MIN_PRESENCE = 6  # Require face in at least 6/10 frames to consider "present"
FACE_DETECTION_GRACE_TIME = 2.0  # Grace time (seconds) before reporting no-face after detector loss

# Head pose thresholds
PITCH_THRESHOLD = 8  # Angle threshold for pitch (degrees)
YAW_THRESHOLD = 12  # Angle threshold for yaw (degrees)
ROLL_THRESHOLD = 5  # Angle threshold for roll (degrees)

# Suspicion score increments
SCORE_LOOK_LEFT = 1
SCORE_LOOK_RIGHT = 1
SCORE_LOOK_UP = 1
SCORE_LOOK_DOWN = 2
SCORE_HEAD_LEFT = 1
SCORE_HEAD_RIGHT = 1
SCORE_HEAD_UP = 1
SCORE_HEAD_DOWN = 2
SCORE_MOBILE_DETECTED = 5
SCORE_NO_FACE = 5
SCORE_MULTIPLE_FACES = 10


# ==============================================================================
# STATE MANAGEMENT
# ==============================================================================

def initialize_system_state() -> Dict:
    """
    Initialize the central system state dictionary.
    
    Returns:
        Dict: System state containing all counters and metrics.
    """
    return {
        "eye_events": 0,
        "head_events": 0,
        "mobile_events": 0,
        "no_face_events": 0,
        "multiple_face_events": 0,
        "suspicion_score": 0,
        "verdict": "NORMAL",
        "start_time": time.time(),
    }


def get_verdict(score: int) -> str:
    """
    Determine the verdict based on suspicion score.
    
    Args:
        score (int): Current suspicion score.
    
    Returns:
        str: Verdict - "NORMAL", "WARNING", or "SUSPICIOUS".
    """
    if score < WARNING_THRESHOLD:
        return "NORMAL"
    elif score < SUSPICIOUS_THRESHOLD:
        return "WARNING"
    else:
        return "SUSPICIOUS"


# ==============================================================================
# EVENT TRACKING
# ==============================================================================

class EventTracker:
    """
    Tracks sustained events to enable event-based scoring.
    
    Prevents continuous score increases for the same event by requiring
    a sustained detection duration before scoring.
    """
    
    def __init__(self, timeout: float = EVENT_TIMEOUT):
        """
        Initialize the event tracker.
        
        Args:
            timeout (float): Duration (seconds) before an event triggers scoring.
        """
        self.timeout = timeout
        self.event_start_time: Optional[float] = None
        self.event_scored = False
    
    def update(self, event_detected: bool) -> bool:
        """
        Update the tracker with current event status.
        
        Args:
            event_detected (bool): Whether the event is currently detected.
        
        Returns:
            bool: True if event has just been scored, False otherwise.
        """
        if event_detected:
            if self.event_start_time is None:
                # Event just started
                self.event_start_time = time.time()
                self.event_scored = False
                return False
            elif not self.event_scored:
                # Event is ongoing
                elapsed = time.time() - self.event_start_time
                if elapsed >= self.timeout:
                    # Event duration threshold reached
                    self.event_scored = True
                    return True
            return False
        else:
            # Event stopped, reset tracker
            self.event_start_time = None
            self.event_scored = False
            return False
    
    def reset(self):
        """Reset the event tracker."""
        self.event_start_time = None
        self.event_scored = False


# ==============================================================================
# FACE DETECTION STABILITY
# ==============================================================================

class FaceDetectionBuffer:
    """
    Implements face detection buffering and smoothing to prevent temporary
    detection failures from triggering false no-face alarms.
    
    This class maintains a buffer of recent face detections and uses
    temporal smoothing to determine stable face presence state.
    """
    
    def __init__(self, buffer_size: int = FACE_DETECTION_BUFFER_SIZE,
                 min_presence: int = FACE_DETECTION_MIN_PRESENCE,
                 grace_time: float = FACE_DETECTION_GRACE_TIME):
        """
        Initialize the face detection buffer.
        
        Args:
            buffer_size (int): Number of frames to keep in buffer.
            min_presence (int): Minimum frames with face to consider "face present".
            grace_time (float): Grace period (seconds) before reporting no-face.
        """
        self.buffer: deque = deque(maxlen=buffer_size)
        self.min_presence = min_presence
        self.grace_time = grace_time
        self.last_face_seen_time: Optional[float] = None
        
        # Initialize buffer with "no face" state
        for _ in range(buffer_size):
            self.buffer.append(0)
    
    def update(self, face_count: int) -> int:
        """
        Update the buffer with new face detection data.
        
        Uses temporal smoothing to determine if face is stably detected.
        
        Args:
            face_count (int): Number of faces detected in current frame.
        
        Returns:
            int: Smoothed/stable face count (0 or 1 for single face, or > 1 for multiple).
        """
        # Add current frame's face count to buffer
        # Clamp to 0 (no face), 1 (single face), or 2+ (multiple faces)
        clamped_count = min(face_count, 2) if face_count > 0 else 0
        self.buffer.append(clamped_count)
        
        # Track when face was last seen
        if face_count > 0:
            self.last_face_seen_time = time.time()
        
        # Determine stable state based on buffer
        face_frames = sum(1 for count in self.buffer if count > 0)
        multiple_face_frames = sum(1 for count in self.buffer if count > 1)
        
        # If mostly multiple faces detected, return that
        if multiple_face_frames >= self.min_presence:
            return 2  # Multiple faces
        
        # If mostly single faces detected, return that
        if face_frames >= self.min_presence:
            return 1  # Single face
        
        # Otherwise, no stable face detection
        return 0  # No face
    
    def is_face_stable(self) -> bool:
        """
        Check if at least one face is stably detected.
        
        Returns:
            bool: True if face is stably present, False otherwise.
        """
        face_frames = sum(1 for count in self.buffer if count > 0)
        return face_frames >= self.min_presence
    
    def should_report_no_face(self) -> bool:
        """
        Determine if a no-face event should be reported.
        
        Considers both stable detection state and grace period.
        
        Returns:
            bool: True if no-face should be reported, False otherwise.
        """
        if self.is_face_stable():
            return False
        
        # If no face ever detected, report immediately
        if self.last_face_seen_time is None:
            return True
        
        # Check if grace period has elapsed since face was last seen
        elapsed = time.time() - self.last_face_seen_time
        return elapsed > self.grace_time
    
    def reset(self):
        """Reset the face detection buffer."""
        self.buffer.clear()
        for _ in range(self.buffer.maxlen):
            self.buffer.append(0)
        self.last_face_seen_time = None

def get_duration_string(start_time: float) -> str:
    """
    Calculate duration from start time and return formatted string.
    
    Args:
        start_time (float): Start time timestamp.
    
    Returns:
        str: Formatted duration string "MM:SS".
    """
    elapsed = time.time() - start_time
    minutes = int(elapsed // 60)
    seconds = int(elapsed % 60)
    return f"{minutes:02d}:{seconds:02d}"


def get_verdict_color(verdict: str) -> tuple:
    """
    Get the color code for the given verdict.
    
    Args:
        verdict (str): Verdict string ("NORMAL", "WARNING", or "SUSPICIOUS").
    
    Returns:
        tuple: BGR color code (B, G, R).
    """
    if verdict == "NORMAL":
        return (0, 255, 0)  # Green
    elif verdict == "WARNING":
        return (0, 255, 255)  # Yellow
    else:  # SUSPICIOUS
        return (0, 0, 255)  # Red
