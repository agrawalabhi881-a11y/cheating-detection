"""
Mobile phone detection module.

Uses YOLOv8 to detect mobile phones in the video frame.
"""

import cv2
import torch
import torch.serialization
import os
import functools
from typing import Tuple
from utils import MOBILE_CONFIDENCE

# Fix PyTorch 2.6+ weights_only issue BEFORE importing YOLO
# Patch torch.load to disable weights_only by default
_original_torch_load = torch.load

@functools.wraps(_original_torch_load)
def _patched_torch_load(f, *args, **kwargs):
    """Patched torch.load that defaults weights_only to False."""
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return _original_torch_load(f, *args, **kwargs)

torch.load = _patched_torch_load

# Also add safe globals
try:
    from ultralytics.nn.tasks import DetectionModel
    torch.serialization.add_safe_globals([DetectionModel])
except Exception:
    pass

# Now safe to import YOLO
from ultralytics import YOLO

# Load trained YOLO model
script_dir = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(script_dir, "model", "best.pt")

try:
    model = YOLO(model_path)
except Exception as e:
    print(f"Warning: Could not load YOLO model: {e}")
    print("Mobile detection will be disabled")
    model = None

device = "cuda" if torch.cuda.is_available() else "cpu"
if model:
    model.to(device)


def process_mobile_detection(frame) -> Tuple:
    """
    Detect mobile phones in the frame using YOLO.
    
    Args:
        frame (np.ndarray): Input video frame.
    
    Returns:
        Tuple: (frame_with_annotations, mobile_detected) where mobile_detected
               is a boolean indicating if a mobile phone was detected above
               the confidence threshold.
    """
    results = model(frame, verbose=False)
    mobile_detected = False

    for result in results:
        for box in result.boxes:
            conf = box.conf[0].item()
            cls = int(box.cls[0].item())

            # Mobile class index is 0, confidence threshold is MOBILE_CONFIDENCE
            if conf < MOBILE_CONFIDENCE or cls != 0:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            label = f"Mobile ({conf:.2f})"

            # Draw bounding box and label on frame
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.6, (0, 255, 0), 2)

            mobile_detected = True
    
    return frame, mobile_detected
