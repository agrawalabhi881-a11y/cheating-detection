# AI-Based Intelligent Online Proctoring System

Real-time online exam monitoring with computer vision, behavioral analysis, session history, analytics, exports, and a Flask web dashboard.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8-red)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10-orange)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-purple)

## Overview

This project monitors an online exam session through a webcam and combines multiple detection signals to estimate suspicious activity. It tracks eye gaze, head pose, mobile phone presence, missing faces, and multiple faces, then converts those events into a cumulative suspicion score and final verdict.

The system can be used through a browser-based dashboard or as a Python application. Session data is stored locally in SQLite, reports are generated after sessions, and analytics/export endpoints are available for review.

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

The application is organized as a real-time processing pipeline:

1. Webcam frames are captured by the Flask application.
2. Frames are passed through eye movement, head pose, face count, and mobile detection modules.
3. Detection events are stabilized with buffering and timeout logic to reduce noisy alerts.
4. Events update the session state and suspicion score.
5. The dashboard polls API endpoints for live status, analytics, and session history.
6. Completed sessions are saved to SQLite and can be exported as reports, CSV, or JSON.

## Key Features

- Real-time webcam monitoring
- Eye gaze direction detection with MediaPipe
- Head pose estimation with pitch, yaw, and roll analysis
- Mobile phone detection with YOLOv8
- Face validation for no-face and multiple-face cases
- Cumulative suspicion scoring and verdict classification
- Web dashboard with live session controls
- Session history, analytics, filtering, and comparison
- SQLite persistence
- Report generation and CSV/JSON exports
- REST API for integration or automation

## Detection and Scoring

| Event | Score | Purpose |
|---|---:|---|
| Look left or right | +1 | Detects repeated side glances |
| Look up | +1 | Detects unusual gaze direction |
| Look down | +2 | Detects possible notes or phone use |
| Head left or right | +1 | Detects repeated head turns |
| Head up | +1 | Detects unusual head posture |
| Head down | +2 | Detects desk or lap attention |
| Mobile detected | +5 | Detects unauthorized devices |
| No face | +5 | Detects candidate absence |
| Multiple faces | +10 | Detects another person in frame |

| Verdict | Score Range |
|---|---|
| NORMAL | Less than 5 |
| WARNING | 5 to 14 |
| SUSPICIOUS | 15 or higher |

## Tech Stack

| Area | Tools |
|---|---|
| Backend | Python, Flask, Flask-CORS |
| Computer Vision | OpenCV, MediaPipe |
| Object Detection | Ultralytics YOLOv8 |
| Data Storage | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Reporting | Text reports, CSV, JSON exports |

## Project Structure

```text
project/
├── app.py                    # Flask dashboard, API, sessions, exports
├── main.py                   # CLI/local monitoring entry point
├── eye_movement.py           # Eye gaze and face count processing
├── head_pose.py              # Head pose estimation
├── mobile_detection.py       # YOLO-based device detection
├── report_generator.py       # Session report generation
├── utils.py                  # Thresholds, scoring, state helpers
├── requirements.txt          # Python dependencies
├── sessions.db               # Local SQLite session database
├── assets/                   # Screenshots, logos, architecture diagrams
├── model/                    # YOLO and face landmark model files
├── reports/                  # Generated session reports
├── exports/                  # CSV/JSON exports
├── static/                   # Dashboard CSS and JavaScript
└── templates/                # Flask templates
```

## Quick Start

### 1. Create and activate a virtual environment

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

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the web dashboard

```bash
python app.py
```

Open:

```text
http://localhost:5000
```

### 4. Start a session

Use the dashboard controls to start monitoring, pause if needed, and stop the session to generate a report.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Dashboard page |
| GET | `/api/status` | Current live session status |
| POST | `/api/session/start` | Start a new proctoring session |
| POST | `/api/session/stop` | Stop the current session and save results |
| POST | `/api/session/pause` | Pause or resume monitoring |
| GET | `/api/sessions` | List saved sessions |
| GET | `/api/sessions/<session_id>` | Get details for one session |
| GET | `/api/config` | View scoring and threshold configuration |
| GET | `/api/analytics/summary` | Get analytics summary |
| GET | `/api/analytics/trends` | Get trend data |
| GET | `/api/analytics/compare/<session1>/<session2>` | Compare two sessions |
| GET | `/api/export/csv` | Export sessions as CSV |
| GET | `/api/export/json` | Export sessions as JSON |
| GET | `/api/export/report/<session_id>` | Download a session report |
| POST | `/api/sessions/filter` | Filter saved sessions |
| GET | `/api/health` | Health check |

## Configuration

Main runtime thresholds are defined in `utils.py`.

| Setting | Default | Meaning |
|---|---:|---|
| `CALIBRATION_TIME` | 5 seconds | Head pose calibration duration |
| `MOBILE_CONFIDENCE` | 0.6 | YOLO confidence threshold |
| `NO_FACE_TIMEOUT` | 3 seconds | Delay before no-face event is counted |
| `MULTIPLE_FACE_TIMEOUT` | 3 seconds | Delay before multiple-face event is counted |
| `EVENT_TIMEOUT` | 3 seconds | Sustained event duration before scoring |
| `WARNING_THRESHOLD` | 5 | Score where verdict becomes WARNING |
| `SUSPICIOUS_THRESHOLD` | 15 | Score where verdict becomes SUSPICIOUS |
| `PITCH_THRESHOLD` | 8 degrees | Head up/down sensitivity |
| `YAW_THRESHOLD` | 12 degrees | Head left/right sensitivity |
| `ROLL_THRESHOLD` | 5 degrees | Head tilt sensitivity |

## Outputs

- `sessions.db`: stored session metadata and events
- `reports/`: generated session reports
- `exports/`: exported CSV and JSON files
- `proctoring.log`: application logs

## Troubleshooting

| Issue | Fix |
|---|---|
| Webcam does not open | Close other camera apps and allow camera permissions |
| YOLO/model error | Confirm files exist in `model/` and dependencies are installed |
| Low FPS | Use better lighting, close background apps, or run on a GPU machine |
| False no-face warnings | Improve lighting and keep the face centered during calibration |
| Flask port already in use | Stop the other process or change the Flask port in `app.py` |

## Notes

This project is designed for educational and research use. Automated proctoring should always be combined with clear policies, user consent, accessibility considerations, and human review before any high-stakes decision is made.

