"""
Mobile phone detection module.

Uses YOLOv8 to detect mobile phones in the video frame.
"""

import cv2
import torch
from ultralytics import YOLO
import os
from typing import Tuple
from utils import MOBILE_CONFIDENCE

# Load trained YOLO model
script_dir = os.path.dirname(os.path.abspath(__file__))
model = YOLO(os.path.join(script_dir, "model", "best.pt"))
device = "cuda" if torch.cuda.is_available() else "cpu"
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
