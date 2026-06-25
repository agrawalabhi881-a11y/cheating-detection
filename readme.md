# AI-Based Intelligent Online Proctoring System

> Advanced real-time exam monitoring and cheating-risk detection with a Flask web dashboard, computer vision pipeline, local session history, analytics, and exports.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8-red)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10-orange)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-purple)
![Storage](https://img.shields.io/badge/Storage-SQLite-lightgrey)

## Table of Contents

- [Overview](#overview)
- [Screenshots](#screenshots)
- [System Architecture](#system-architecture)
- [Features](#features)
- [Detection and Scoring](#detection-and-scoring)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Model Files Setup](#model-files-setup)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Configuration](#configuration)
- [Data Storage and Outputs](#data-storage-and-outputs)
- [Performance Notes](#performance-notes)
- [Troubleshooting](#troubleshooting)
- [Development Guide](#development-guide)
- [Deployment Guide](#deployment-guide)
- [Security and Privacy](#security-and-privacy)
- [FAQ](#faq)

## Overview

The AI-Based Intelligent Online Proctoring System is a computer vision application for monitoring online examination sessions. It observes a candidate through a webcam, detects suspicious conditions, scores those events, and presents the result through a real-time dashboard.

The system combines eye gaze analysis, head pose estimation, mobile device detection, and face validation. Each module contributes signals to a central scoring engine, which classifies the session as `NORMAL`, `WARNING`, or `SUSPICIOUS`.

The project is designed for local-first educational use. Video frames are processed locally, session metadata is stored in SQLite, and reports/exports are generated on the same machine.

## Screenshots

### Live Dashboard

![Live web dashboard](assets/09_web_dashboard_live.png)

### Monitoring Flow

| Calibration | Normal Monitoring |
|---|---|
| ![Calibration screen](assets/02_calibration_screen.png) | ![Normal monitoring](assets/03_normal_monitoring.png) |

| Eye and Head Detection | Mobile Detection |
|---|---|
| ![Eye and head detection](assets/04_eye_head_detection.png) | ![Mobile detection](assets/05_mobile_detection.png) |

| No Face Warning | Generated Report |
|---|---|
| ![No face warning](assets/06_no_face_warning.png) | ![Generated report](assets/08_generated_report.png) |

| History and Analytics |
|---|
| ![History analytics](assets/10_history_analytics.png) |

## System Architecture

![System architecture](assets/system_architecture.svg)

### High-Level Pipeline

```text
Webcam Input
    |
    v
Frame Capture and Preprocessing
    |
    v
Detection Modules
    |-- Eye Movement Detection
    |-- Head Pose Estimation
    |-- Mobile Device Detection
    |-- Face Count Validation
    |
    v
Event Stabilization and Timeout Logic
    |
    v
Suspicion Scoring Engine
    |
    v
Verdict Classification
    |
    v
Dashboard Updates + SQLite Storage + Reports + Exports
```

### Component Responsibilities

| Component | File | Responsibility |
|---|---|---|
| Web app and API | `app.py` | Flask routes, session lifecycle, analytics, export endpoints |
| CLI monitor | `main.py` | Local OpenCV monitoring mode |
| Eye movement | `eye_movement.py` | Gaze direction and face count processing |
| Head pose | `head_pose.py` | Pitch, yaw, and roll estimation |
| Mobile detection | `mobile_detection.py` | YOLO-based mobile device detection |
| Reports | `report_generator.py` | Text report generation |
| Shared logic | `utils.py` | Thresholds, scoring values, state helpers, event buffering |
| Dashboard UI | `templates/dashboard.html` | Main browser interface |
| Frontend logic | `static/js/app.js` | API polling, controls, UI updates |
| Styling | `static/css/style.css` | Dashboard layout and theme |

## Features

### Real-Time Monitoring

- Live webcam-based session monitoring
- Continuous frame processing
- Dashboard status updates
- Start, pause, resume, and stop controls
- Session timer and frame count tracking

### Detection Modules

- Eye gaze direction detection
- Head movement detection using pitch, yaw, and roll
- Mobile phone detection using YOLOv8
- Single-face validation
- No-face detection
- Multiple-face detection
- Buffered face detection to reduce temporary false alarms

### Risk Assessment

- Weighted scoring for suspicious events
- Timeout-based event scoring to avoid noisy one-frame alerts
- Verdict classification using configurable thresholds
- Event counters for mobile, no-face, multiple-face, and suspicious movement events

### Dashboard and Analytics

- Live monitoring panel
- Session history
- Session details view
- Analytics summary
- Trend endpoints
- Session comparison endpoint
- Filtering for stored sessions
- CSV and JSON export
- Downloadable session reports

### Local Persistence

- SQLite database for session metadata and events
- Local reports directory
- Local export directory
- Application log file

## Detection and Scoring

### Suspicion Scoring

Suspicion is calculated by adding weighted event scores. Sustained behaviors are scored through timeout logic so short, accidental movements do not immediately dominate the verdict.

| Event | Score | Description |
|---|---:|---|
| Look left | +1 | Candidate repeatedly looks to the left |
| Look right | +1 | Candidate repeatedly looks to the right |
| Look up | +1 | Candidate repeatedly looks upward |
| Look down | +2 | Candidate looks toward desk, notes, or lap |
| Head left | +1 | Head turns left beyond the threshold |
| Head right | +1 | Head turns right beyond the threshold |
| Head up | +1 | Head moves upward beyond the threshold |
| Head down | +2 | Head moves downward beyond the threshold |
| Mobile detected | +5 | Phone or device is detected in frame |
| No face | +5 | Candidate face is missing for the timeout window |
| Multiple faces | +10 | More than one face appears in frame |

### Verdict Levels

| Verdict | Score Range | Meaning |
|---|---|---|
| `NORMAL` | Less than 5 | Low risk session |
| `WARNING` | 5 to 14 | Suspicious behavior detected |
| `SUSPICIOUS` | 15 or higher | Strong cheating-risk signal |

### Default Thresholds

| Setting | Default |
|---|---:|
| Calibration time | 5 seconds |
| Event timeout | 3 seconds |
| No-face timeout | 3 seconds |
| Multiple-face timeout | 3 seconds |
| Mobile confidence | 0.6 |
| Pitch threshold | 8 degrees |
| Yaw threshold | 12 degrees |
| Roll threshold | 5 degrees |

## Technology Stack

| Layer | Technology |
|---|---|
| Language | Python |
| Backend | Flask, Flask-CORS |
| Computer vision | OpenCV, MediaPipe |
| Object detection | Ultralytics YOLOv8 |
| Data storage | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Reports | Text report generation |
| Exports | CSV, JSON |

## Project Structure

```text
project/
|-- app.py                         # Flask dashboard, API, sessions, exports
|-- main.py                        # CLI/local monitoring entry point
|-- eye_movement.py                # Eye gaze and face count processing
|-- head_pose.py                   # Head pose estimation
|-- mobile_detection.py            # YOLO-based device detection
|-- report_generator.py            # Session report generation
|-- utils.py                       # Thresholds, scoring, event helpers
|-- config_example.py              # Example deployment configuration
|-- requirements.txt               # Python dependencies
|-- sessions.db                    # SQLite database
|-- proctoring.log                 # Application log file
|-- assets/
|   |-- system_architecture.svg
|   |-- system_architecture_overview.svg
|   |-- 02_calibration_screen.png
|   |-- 03_normal_monitoring.png
|   |-- 04_eye_head_detection.png
|   |-- 05_mobile_detection.png
|   |-- 06_no_face_warning.png
|   |-- 08_generated_report.png
|   |-- 09_web_dashboard_live.png
|   |-- 10_history_analytics.png
|-- model/
|   |-- best.pt
|   |-- shape_predictor_68_face_landmarks.dat
|-- reports/                       # Generated reports
|-- exports/                       # CSV/JSON exports
|-- static/
|   |-- css/style.css
|   |-- js/app.js
|-- templates/
|   |-- dashboard.html
```

## Installation

### Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| Python | 3.8 | 3.10 or newer |
| RAM | 8 GB | 16 GB |
| Camera | Built-in or USB webcam | HD webcam |
| Storage | 2 GB | 5 GB or more |
| GPU | Not required | NVIDIA CUDA-capable GPU |

### 1. Open the Project Directory

```bash
cd "C:\Users\This_PC\OneDrive\Desktop\Cheating detector\project"
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Windows:

```bash
.\venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Model Files Setup

The mobile phone detector uses an Ultralytics YOLO model from this path:

```text
model/best.pt
```

Keep the model files in the `model/` directory:

```text
model/
|-- best.pt                              # Custom YOLOv8 model for mobile detection
|-- shape_predictor_68_face_landmarks.dat # Face landmark model file
```

### Required YOLO Model

`mobile_detection.py` loads the model like this:

```python
from ultralytics import YOLO

model = YOLO("model/best.pt")
```

Make sure `best.pt` exists before running the dashboard. If the file is missing or invalid, mobile detection will not work correctly.

### Verify `best.pt` with Ultralytics

Run this command from the project root:

```bash
python -c "from ultralytics import YOLO; model = YOLO('model/best.pt'); print('YOLO model loaded successfully')"
```

You can also test prediction on an image:

```bash
yolo predict model=model/best.pt source=assets/05_mobile_detection.png conf=0.6
```

The prediction output is usually saved under `runs/detect/predict/`.

### Download a Base YOLOv8 Model

If you only want to verify that Ultralytics is installed, you can load a base model:

```bash
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt'); print('Base YOLOv8 model ready')"
```

Note: `yolov8n.pt` is a general-purpose model. For this project, keep your trained mobile-detection model as `model/best.pt`.

### Train or Export a Custom Model

If you train a custom model with Ultralytics, copy the best weights into the project model folder:

```bash
yolo detect train data=data.yaml model=yolov8n.pt epochs=100 imgsz=640
```

After training, copy:

```text
runs/detect/train/weights/best.pt
```

to:

```text
model/best.pt
```

Expected class setup:

| Class ID | Class Name | Used For |
|---:|---|---|
| 0 | mobile | Phone/mobile device detection |

The current detector checks class index `0`, so your custom model should use class `0` for mobile phones.

### 4. Verify Camera Access

```bash
python -c "import cv2; cap=cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera not found'); cap.release()"
```

### 5. Verify Imports

```bash
python -c "import flask, cv2, mediapipe, ultralytics, numpy; print('Imports OK')"
```

## Usage

### Web Dashboard Mode

Run the Flask application:

```bash
python app.py
```

Open the dashboard:

```text
http://localhost:5000
```

Recommended workflow:

1. Start the server with `python app.py`.
2. Open the dashboard in your browser.
3. Click the start session control.
4. Complete calibration while facing the camera normally.
5. Monitor live verdict, score, alerts, and session status.
6. Stop the session to save results and generate a report.
7. Review session history, analytics, and exports.

### CLI Mode

Run the local OpenCV monitoring entry point:

```bash
python main.py
```

Use this mode when you want a simpler local computer-vision window without the browser dashboard.

## API Documentation

### Session Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/session/start` | Start a new monitoring session |
| `POST` | `/api/session/stop` | Stop the active session and save results |
| `POST` | `/api/session/pause` | Pause or resume the current session |
| `GET` | `/api/status` | Return current live monitoring status |

### History and Analytics Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/sessions` | List stored sessions |
| `GET` | `/api/sessions/<session_id>` | Get one session and its event details |
| `POST` | `/api/sessions/filter` | Filter stored sessions |
| `GET` | `/api/analytics/summary` | Return analytics summary |
| `GET` | `/api/analytics/trends` | Return trend data |
| `GET` | `/api/analytics/compare/<session1>/<session2>` | Compare two sessions |

### Export and Utility Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/export/csv` | Export session data as CSV |
| `GET` | `/api/export/json` | Export session data as JSON |
| `GET` | `/api/export/report/<session_id>` | Download a generated session report |
| `GET` | `/api/config` | View runtime scoring and threshold configuration |
| `GET` | `/api/health` | Health check |

### Example: Start a Session

```bash
curl -X POST http://localhost:5000/api/session/start
```

Example response:

```json
{
  "success": true,
  "session_id": "20260625_153000",
  "message": "Session started successfully"
}
```

### Example: Get Live Status

```bash
curl http://localhost:5000/api/status
```

The status response includes fields such as running state, pause state, session id, duration, frame count, suspicion score, verdict, and detection counters.

### Example: Stop a Session

```bash
curl -X POST http://localhost:5000/api/session/stop
```

Stopping a session stores the final session details and generates report output when report generation is available.

## Configuration

Core runtime settings are currently defined in `utils.py`. A broader deployment template is available in `config_example.py`.

### Main Runtime Values

| Setting | Default | Description |
|---|---:|---|
| `CALIBRATION_TIME` | 5 | Seconds used for head pose calibration |
| `MOBILE_CONFIDENCE` | 0.6 | Confidence threshold for mobile detection |
| `NO_FACE_TIMEOUT` | 3 | Seconds before a no-face event is counted |
| `MULTIPLE_FACE_TIMEOUT` | 3 | Seconds before a multiple-face event is counted |
| `EVENT_TIMEOUT` | 3 | Seconds before sustained suspicious behavior is scored |
| `WARNING_THRESHOLD` | 5 | Score where verdict becomes `WARNING` |
| `SUSPICIOUS_THRESHOLD` | 15 | Score where verdict becomes `SUSPICIOUS` |
| `FACE_DETECTION_BUFFER_SIZE` | 10 | Number of frames used for face smoothing |
| `FACE_DETECTION_MIN_PRESENCE` | 6 | Minimum face-present frames required in the buffer |
| `FACE_DETECTION_GRACE_TIME` | 2.0 | Grace period before reporting face loss |
| `PITCH_THRESHOLD` | 8 | Head up/down angle threshold |
| `YAW_THRESHOLD` | 12 | Head left/right angle threshold |
| `ROLL_THRESHOLD` | 5 | Head tilt threshold |

### Customizing Configuration

For quick tuning, edit constants in `utils.py`.

Common changes:

- Increase `MOBILE_CONFIDENCE` to reduce false phone detections.
- Increase `NO_FACE_TIMEOUT` if lighting causes temporary face loss.
- Increase `WARNING_THRESHOLD` or `SUSPICIOUS_THRESHOLD` to make scoring less strict.
- Adjust `PITCH_THRESHOLD`, `YAW_THRESHOLD`, and `ROLL_THRESHOLD` for different camera positions.

## Data Storage and Outputs

| Path | Purpose |
|---|---|
| `sessions.db` | SQLite database for sessions and events |
| `reports/` | Generated session reports |
| `exports/` | CSV and JSON export files |
| `proctoring.log` | Runtime logs |
| `assets/` | README screenshots and architecture diagrams |
| `model/` | Detection model files |

### Database Tables

The application initializes SQLite tables for:

- sessions: session id, start/end time, duration, verdict, score, report path, creation time
- events: session id, event type, timestamp, and description

## Performance Notes

Performance depends on camera resolution, CPU/GPU availability, lighting, and model size.

| Area | Practical Note |
|---|---|
| Frame rate | Lower camera resolution improves FPS |
| Lighting | Good lighting improves face and gaze stability |
| CPU usage | YOLO and MediaPipe can be CPU-intensive |
| GPU | CUDA-capable GPUs can improve object detection speed |
| Browser polling | Dashboard status updates depend on API response time |

Optimization ideas:

- Use a well-lit environment.
- Keep the candidate centered in the frame.
- Close heavy background applications.
- Use a lower camera resolution if processing is slow.
- Use GPU acceleration when available.

## Troubleshooting

### Camera Not Opening

Check whether another application is using the webcam. Close video meeting apps, browser camera tabs, and camera utilities.

Test camera access:

```bash
python -c "import cv2; cap=cv2.VideoCapture(0); print(cap.isOpened()); cap.release()"
```

If it prints `False`, try a different camera index in the code, such as `cv2.VideoCapture(1)`.

### Flask Port Already in Use

If port `5000` is occupied, stop the other process or change the Flask port in `app.py`.

### False No-Face Alerts

Improve lighting, sit closer to the camera, keep the face centered, and avoid backlighting. You can also increase `NO_FACE_TIMEOUT` or `FACE_DETECTION_GRACE_TIME`.

### Mobile Detection Is Too Sensitive

Increase `MOBILE_CONFIDENCE` in `utils.py` or verify that the model in `model/best.pt` is appropriate for your environment.

### Slow Performance

Try lower resolution input, close other applications, and use a GPU-enabled PyTorch setup if your hardware supports it.

### Dependency Installation Errors

Make sure the virtual environment is active and Python version is compatible:

```bash
python --version
pip --version
```

Then reinstall:

```bash
pip install -r requirements.txt
```

## Development Guide

### Adding a New Detection Module

1. Create a new Python module, for example `audio_detection.py`.
2. Implement a function that accepts a frame or signal and returns a clear result.
3. Import the function in `app.py`.
4. Add event scoring constants in `utils.py`.
5. Update the session state and dashboard response.
6. Add UI fields in `templates/dashboard.html` and `static/js/app.js`.
7. Document the feature in this README.

### Suggested Code Style

- Keep detection logic isolated in separate modules.
- Keep scoring constants in `utils.py`.
- Avoid hardcoding thresholds in multiple files.
- Log meaningful session events.
- Keep API responses predictable and JSON-friendly.

### Useful Local Checks

```bash
python -m py_compile app.py main.py eye_movement.py head_pose.py mobile_detection.py report_generator.py utils.py
```

```bash
python -c "from utils import initialize_system_state, get_verdict; print(initialize_system_state()); print(get_verdict(15))"
```

## Deployment Guide

### Local Deployment

For local use, run:

```bash
python app.py
```

Then open:

```text
http://localhost:5000
```

### LAN Deployment

If Flask is configured to listen on `0.0.0.0`, another device on the same network can access:

```text
http://<your-machine-ip>:5000
```

Use this carefully because the current project is intended primarily for trusted local environments.

### Production Considerations

Before using in a real institution or multi-user setting, add:

- Authentication and authorization
- HTTPS
- Role-based access controls
- Secure data retention policies
- Database backups
- Audit logs
- Human review workflow
- Clear student consent and privacy notices

## Security and Privacy

This project is local-first and does not require cloud APIs for normal operation. Still, proctoring data can be sensitive.

Recommended safeguards:

- Inform users what is being monitored.
- Store only the data required for review.
- Restrict access to reports and exports.
- Delete old sessions according to policy.
- Use human review before high-stakes decisions.
- Comply with applicable institutional and legal requirements.

## FAQ

### Do I need a GPU?

No. The project can run on CPU, but object detection may be faster with a CUDA-capable NVIDIA GPU.

### Is data sent to the cloud?

No normal workflow requires cloud processing. Webcam analysis, database storage, reports, and exports are local.

### Can I use a custom YOLO model?

Yes. Place your model file in `model/` and update the relevant model path in the detection code or configuration.

### Why does calibration matter?

Calibration gives the system a baseline for normal head position. Better calibration improves head-pose verdict quality.

### Can this replace human proctoring?

No. This system should be treated as a decision-support tool. Suspicious results should be reviewed by a human.

### Where are reports saved?

Generated reports are saved in the `reports/` directory. Exported CSV and JSON files are saved in `exports/`.

## Version Information

| Item | Details |
|---|---|
| Project type | AI proctoring and monitoring system |
| Interface | Flask web dashboard and Python CLI mode |
| Database | SQLite |
| Main language | Python |
| Status | Educational/research project |

## Educational Use Notice

This project demonstrates full-stack development, computer vision integration, real-time event handling, REST API design, local persistence, and dashboard-based analytics. Use it responsibly and avoid making automated high-stakes decisions without review.
