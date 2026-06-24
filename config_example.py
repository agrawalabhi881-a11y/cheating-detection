"""
Configuration file for AI Proctoring System
Copy this to config.py and customize for your deployment
"""

# ============================================================================
# DETECTION THRESHOLDS
# ============================================================================

# Head movement thresholds (in degrees)
HEAD_PITCH_THRESHOLD = 8      # Look up/down
HEAD_YAW_THRESHOLD = 12        # Look left/right
HEAD_ROLL_THRESHOLD = 5        # Head tilt

# Calibration
CALIBRATION_TIME = 5           # seconds

# Timeouts
NO_FACE_TIMEOUT = 3            # seconds before flagging no face
MULTIPLE_FACE_TIMEOUT = 3      # seconds before flagging multiple faces
EVENT_TIMEOUT = 3              # seconds to detect sustained behavior

# ============================================================================
# SUSPICION SCORING
# ============================================================================

# Eye movement scores
SCORE_LOOK_LEFT = 1
SCORE_LOOK_RIGHT = 1
SCORE_LOOK_UP = 1
SCORE_LOOK_DOWN = 2

# Head movement scores
SCORE_HEAD_LEFT = 1
SCORE_HEAD_RIGHT = 1
SCORE_HEAD_UP = 1
SCORE_HEAD_DOWN = 2

# Device/face scores
SCORE_MOBILE_DETECTED = 5
SCORE_NO_FACE = 5
SCORE_MULTIPLE_FACES = 10

# ============================================================================
# VERDICT CONFIGURATION
# ============================================================================

WARNING_THRESHOLD = 5          # Score to trigger WARNING
SUSPICIOUS_THRESHOLD = 15      # Score to trigger SUSPICIOUS

# ============================================================================
# DETECTION MODULES
# ============================================================================

# Enable/disable specific detections
ENABLE_EYE_DETECTION = True
ENABLE_HEAD_DETECTION = True
ENABLE_MOBILE_DETECTION = True
ENABLE_FACE_DETECTION = True

# YOLO settings
YOLO_MODEL = "yolov8n.pt"      # Model size: n, s, m, l, x
YOLO_CONFIDENCE = 0.6          # Detection confidence threshold
YOLO_CUSTOM_MODEL = "model/best.pt"  # Path to custom trained model

# ============================================================================
# CAMERA SETTINGS
# ============================================================================

CAMERA_INDEX = 0               # Primary camera (0 = default)
CAMERA_WIDTH = 1280            # Frame width
CAMERA_HEIGHT = 720            # Frame height
CAMERA_FPS = 30                # Target FPS

# ============================================================================
# UI SETTINGS
# ============================================================================

# Web UI
WEB_HOST = "0.0.0.0"           # Listen on all interfaces
WEB_PORT = 5000                # Port number
WEB_DEBUG = True               # Debug mode
WEB_THEME = "dark"             # UI theme: dark, light

# Display settings
SHOW_DETECTED_OBJECTS = True   # Show bounding boxes
SHOW_LANDMARKS = False         # Show face landmarks
SHOW_DEBUG_INFO = False        # Show debug overlays

# ============================================================================
# DATABASE
# ============================================================================

DATABASE_PATH = "sessions.db"
DATABASE_BACKUP = True         # Auto backup before migrations
MAX_SESSIONS_STORED = 1000     # Limit stored sessions

# ============================================================================
# LOGGING
# ============================================================================

LOG_LEVEL = "INFO"             # DEBUG, INFO, WARNING, ERROR
LOG_FILE = "proctoring.log"    # Log file path
LOG_VERBOSE = False            # Verbose logging

# ============================================================================
# PERFORMANCE
# ============================================================================

# Processing
SKIP_FRAMES = 0                # Skip N frames between processing (0 = none)
MAX_THREADS = 4                # Thread pool size
BATCH_PROCESSING = False       # Process multiple frames in batch

# GPU
USE_GPU = True                 # Use GPU if available
DEVICE = "auto"                # "auto", "cpu", "cuda"

# ============================================================================
# REPORT GENERATION
# ============================================================================

REPORT_FORMAT = "txt"          # txt, pdf, json
REPORT_INCLUDE_FRAMES = False  # Include frame captures
REPORT_OUTPUT_DIR = "reports"  # Output directory

# ============================================================================
# SECURITY
# ============================================================================

# Authentication (for multi-user scenarios)
REQUIRE_AUTH = False
SESSION_TIMEOUT = 3600         # 1 hour

# Data retention
KEEP_REPORTS = 90              # Days to keep reports
KEEP_SESSIONS = 365            # Days to keep session data

# ============================================================================
# ALERTS & NOTIFICATIONS
# ============================================================================

# Alert settings
ALERT_ON_MOBILE = True
ALERT_ON_NO_FACE = True
ALERT_ON_MULTIPLE_FACES = True
ALERT_ON_SUSPICIOUS = True

# Notification methods
ENABLE_EMAIL_ALERTS = False
ENABLE_SMS_ALERTS = False
ENABLE_SLACK_ALERTS = False

# ============================================================================
# DEPLOYMENT
# ============================================================================

# Institution settings
INSTITUTION_NAME = "Your University"
INSTITUTION_LOGO = None        # Path to logo image

# Exam settings
EXAM_TIME_LIMIT = 120          # Minutes per exam
ENABLE_WEBCAM_RECORDING = True
ENABLE_AUDIO_RECORDING = False

# ============================================================================
# ADVANCED
# ============================================================================

# Model fine-tuning
CONFIDENCE_MULTIPLIER = 1.0    # Adjust detection confidence
SCORE_MULTIPLIER = 1.0         # Adjust suspicion scoring

# Feature flags
BETA_FEATURES = False
EXPERIMENTAL_DETECTIONS = False

# Custom scripts
CUSTOM_PRE_PROCESSING = None   # Function to call before processing
CUSTOM_POST_PROCESSING = None  # Function to call after processing
