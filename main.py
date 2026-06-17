"""
AI-Based Intelligent Online Proctoring System

Main entry point for real-time proctoring with:
- Eye gaze detection
- Head pose estimation
- Mobile phone detection
- Face presence detection (no face / multiple faces)
- Suspicion score calculation
- Verdict generation

Press 'q' to exit and generate the proctoring report.
"""

import cv2
import time
from eye_movement import process_eye_movement, get_face_count
from head_pose import process_head_pose
from mobile_detection import process_mobile_detection
from report_generator import generate_report
from utils import (
    initialize_system_state,
    get_verdict,
    get_verdict_color,
    EventTracker,
    FaceDetectionBuffer,
    get_duration_string,
    CALIBRATION_TIME,
    WARNING_THRESHOLD,
    SUSPICIOUS_THRESHOLD,
    NO_FACE_TIMEOUT,
    MULTIPLE_FACE_TIMEOUT,
    SCORE_LOOK_LEFT,
    SCORE_LOOK_RIGHT,
    SCORE_LOOK_UP,
    SCORE_LOOK_DOWN,
    SCORE_HEAD_LEFT,
    SCORE_HEAD_RIGHT,
    SCORE_HEAD_UP,
    SCORE_HEAD_DOWN,
    SCORE_MOBILE_DETECTED,
    SCORE_NO_FACE,
    SCORE_MULTIPLE_FACES,
)


def draw_ui(frame, system_state, gaze_direction, head_direction, mobile_detected, 
            face_count, calibration_time_remaining):
    """
    Draw all UI information on the video frame.
    
    Args:
        frame: Video frame to draw on.
        system_state: Current system state dictionary.
        gaze_direction: Current eye gaze direction.
        head_direction: Current head direction.
        mobile_detected: Whether mobile is currently detected.
        face_count: Number of faces in current frame.
        calibration_time_remaining: Seconds until calibration complete.
    
    Returns:
        frame: Annotated frame.
    """
    height, width = frame.shape[:2]
    
    # Title bar background
    cv2.rectangle(frame, (0, 0), (width, 100), (20, 20, 20), -1)
    
    # Title
    cv2.putText(frame, "AI PROCTORING SYSTEM", (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.putText(frame, f"Verdict: {system_state['verdict']}", (10, 60), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                get_verdict_color(system_state['verdict']), 2)
    cv2.putText(frame, f"Score: {system_state['suspicion_score']}", (width - 250, 60), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                get_verdict_color(system_state['verdict']), 2)
    
    # Left panel: Detection information
    y_offset = 110
    panel_bg = (30, 30, 30)
    cv2.rectangle(frame, (0, y_offset), (350, height), panel_bg, -1)
    
    cv2.putText(frame, "DETECTION STATUS:", (10, y_offset + 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 1)
    
    y_offset += 60
    cv2.putText(frame, f"Face Count: {face_count}", (15, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    y_offset += 30
    # Face presence warning
    if face_count == 0:
        cv2.putText(frame, "[WARNING] NO FACE DETECTED", (15, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    elif face_count > 1:
        cv2.putText(frame, f"[WARNING] {face_count} FACES DETECTED", (15, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    else:
        cv2.putText(frame, "[OK] Single Face Detected", (15, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)
    
    y_offset += 35
    cv2.putText(frame, f"Eye Direction: {gaze_direction}", (15, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    y_offset += 30
    cv2.putText(frame, f"Head Direction: {head_direction}", (15, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    y_offset += 30
    mobile_color = (0, 0, 255) if mobile_detected else (0, 255, 0)
    mobile_status = "[WARNING] MOBILE DETECTED" if mobile_detected else "[OK] No Mobile"
    cv2.putText(frame, f"Mobile: {mobile_status}", (15, y_offset), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, mobile_color, 1)
    
    # Right panel: Statistics
    y_offset = 110
    cv2.rectangle(frame, (width - 350, y_offset), (width, height), panel_bg, -1)
    
    cv2.putText(frame, "STATISTICS:", (width - 340, y_offset + 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 1)
    
    y_offset += 60
    cv2.putText(frame, f"Eye Violations: {system_state['eye_events']}", 
                (width - 340, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    y_offset += 30
    cv2.putText(frame, f"Head Violations: {system_state['head_events']}", 
                (width - 340, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    y_offset += 30
    cv2.putText(frame, f"Mobile Detections: {system_state['mobile_events']}", 
                (width - 340, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    y_offset += 30
    cv2.putText(frame, f"No Face Events: {system_state['no_face_events']}", 
                (width - 340, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    y_offset += 30
    cv2.putText(frame, f"Multiple Face Events: {system_state['multiple_face_events']}", 
                (width - 340, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
    
    # Calibration indicator
    if calibration_time_remaining > 0:
        cv2.putText(frame, f"CALIBRATING: {calibration_time_remaining}s", 
                    (width // 2 - 150, height - 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
    
    return frame


def main():
    """
    Main proctoring system loop.
    
    Orchestrates all detection modules and manages central state.
    """
    # Initialize system
    system_state = initialize_system_state()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Unable to open webcam")
        return
    
    # Set webcam resolution for better performance
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    # Calibration variables
    calibrated_angles = None
    calibration_start_time = time.time()
    
    # Face detection buffer for stability
    face_detector_buffer = FaceDetectionBuffer()
    last_face_seen_time = None
    
    # Event trackers for sustained event detection
    eye_event_tracker = EventTracker(timeout=3)
    head_event_tracker = EventTracker(timeout=3)
    mobile_event_tracker = EventTracker(timeout=3)
    no_face_tracker = EventTracker(timeout=NO_FACE_TIMEOUT)
    multiple_face_tracker = EventTracker(timeout=MULTIPLE_FACE_TIMEOUT)
    
    # Previous states for change detection
    previous_gaze = "Looking Center"
    previous_head = "Looking at Screen"
    previous_mobile = False
    
    print("\n" + "="*80)
    print(" "*15 + "AI PROCTORING SYSTEM INITIALIZED")
    print("="*80)
    print(f"CALIBRATION TIME: {CALIBRATION_TIME} seconds")
    print("Keep your head straight and look at the screen during calibration.")
    print("Press 'q' to exit and generate the report.")
    print("="*80 + "\n")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Failed to read frame from webcam")
                break
            
            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Get current time for calibration check
            elapsed_time = time.time() - calibration_start_time
            in_calibration = elapsed_time < CALIBRATION_TIME
            
            # ====================================================================
            # CALIBRATION PHASE
            # ====================================================================
            
            if in_calibration:
                frame, gaze_direction = process_eye_movement(frame)
                
                # During calibration, capture neutral head position
                if calibrated_angles is None:
                    frame, calibrated_angles = process_head_pose(frame, None)
                
                calibration_time_remaining = int(CALIBRATION_TIME - elapsed_time)
                draw_ui(frame, system_state, gaze_direction, "Calibrating...", False, 
                       1, calibration_time_remaining)
            
            # ====================================================================
            # DETECTION PHASE
            # ====================================================================
            
            else:
                # Process all detection modules
                frame, gaze_direction = process_eye_movement(frame)
                frame, head_direction = process_head_pose(frame, calibrated_angles)
                frame, mobile_detected = process_mobile_detection(frame)
                raw_face_count = get_face_count(frame)
                
                # Apply face detection buffering for stability
                smoothed_face_count = face_detector_buffer.update(raw_face_count)
                
                # Update last_face_seen_time from buffer
                if face_detector_buffer.last_face_seen_time is not None:
                    last_face_seen_time = face_detector_buffer.last_face_seen_time
                
                # ================================================================
                # FACE PRESENCE DETECTION WITH STABILITY
                # ================================================================
                
                # Determine if face is stably detected (using smoothed count)
                face_present = smoothed_face_count > 0
                multiple_faces = smoothed_face_count > 1
                
                # Only report no-face if:
                # 1. No face is stably detected, AND
                # 2. Head is NOT turned (avoid false alarms during rotation)
                # 3. Grace period has elapsed since last face was seen
                head_is_turned = head_direction in ["Looking Left", "Looking Right", 
                                                     "Looking Up", "Looking Down"]
                should_report_no_face = (not face_present and 
                                        not head_is_turned and 
                                        face_detector_buffer.should_report_no_face())
                
                # No face detected
                if should_report_no_face:
                    if no_face_tracker.update(True):
                        system_state['no_face_events'] += 1
                        system_state['suspicion_score'] += SCORE_NO_FACE
                        print(f"[WARNING] NO FACE EVENT! (Total: {system_state['no_face_events']})")
                else:
                    no_face_tracker.update(False)
                
                # Multiple faces detected
                if multiple_faces:
                    if multiple_face_tracker.update(True):
                        system_state['multiple_face_events'] += 1
                        system_state['suspicion_score'] += SCORE_MULTIPLE_FACES
                        print(f"[WARNING] MULTIPLE FACE EVENT! (Total: {system_state['multiple_face_events']})")
                else:
                    multiple_face_tracker.update(False)
                
                # ================================================================
                # EYE MOVEMENT DETECTION
                # ================================================================
                
                # Detect eye movement events
                eye_event = gaze_direction != "Looking Center"
                if eye_event_tracker.update(eye_event):
                    system_state['eye_events'] += 1
                    # Score based on direction
                    if gaze_direction == "Looking Left":
                        system_state['suspicion_score'] += SCORE_LOOK_LEFT
                    elif gaze_direction == "Looking Right":
                        system_state['suspicion_score'] += SCORE_LOOK_RIGHT
                    elif gaze_direction == "Looking Up":
                        system_state['suspicion_score'] += SCORE_LOOK_UP
                    elif gaze_direction == "Looking Down":
                        system_state['suspicion_score'] += SCORE_LOOK_DOWN
                    print(f"[EYE] EVENT: {gaze_direction} (Total: {system_state['eye_events']})")
                
                # ================================================================
                # HEAD MOVEMENT DETECTION
                # ================================================================
                
                # Detect head movement events
                head_event = head_direction != "Looking at Screen"
                if head_event_tracker.update(head_event):
                    system_state['head_events'] += 1
                    # Score based on direction
                    if head_direction == "Looking Left":
                        system_state['suspicion_score'] += SCORE_HEAD_LEFT
                    elif head_direction == "Looking Right":
                        system_state['suspicion_score'] += SCORE_HEAD_RIGHT
                    elif head_direction == "Looking Up":
                        system_state['suspicion_score'] += SCORE_HEAD_UP
                    elif head_direction == "Looking Down":
                        system_state['suspicion_score'] += SCORE_HEAD_DOWN
                    print(f"[HEAD] EVENT: {head_direction} (Total: {system_state['head_events']})")
                
                # ================================================================
                # MOBILE DETECTION
                # ================================================================
                
                # Detect mobile phone events
                if mobile_event_tracker.update(mobile_detected):
                    system_state['mobile_events'] += 1
                    system_state['suspicion_score'] += SCORE_MOBILE_DETECTED
                    print(f"[MOBILE] DETECTED! (Total: {system_state['mobile_events']})")
                
                # ================================================================
                # VERDICT CALCULATION
                # ================================================================
                
                system_state['verdict'] = get_verdict(system_state['suspicion_score'])
                
                # Draw UI
                draw_ui(frame, system_state, gaze_direction, head_direction, 
                       mobile_detected, smoothed_face_count, 0)
            
            # Display frame
            cv2.imshow("AI Proctoring System", frame)
            
            # Check for exit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        
        # Calculate session duration
        duration_string = get_duration_string(system_state['start_time'])
        
        # Generate report
        print("\n" + "="*80)
        generate_report(system_state, duration_string)
        print("="*80)


if __name__ == "__main__":
    main()