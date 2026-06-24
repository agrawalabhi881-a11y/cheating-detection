# AI-Based Intelligent Online Proctoring System

## Detailed Project Report

> Submitted in partial fulfilment of the requirements for the award of the degree/course **[Degree or Course Name]**

| Project information | Details |
|---|---|
| Submitted by | **[Student Name]** |
| Roll/Registration number | **[Roll Number]** |
| Department | **[Department Name]** |
| Institution | **[College/University Name]** |
| Project guide | **[Guide Name and Designation]** |
| Academic year | **2025–2026** |
| Submission date | **[Date]** |

---

## Certificate

This is to certify that the project entitled **“AI-Based Intelligent Online Proctoring System”** is a bona fide work carried out by **[Student Name]**, bearing registration number **[Roll Number]**, under my supervision and guidance during the academic year **2025–2026**. The work submitted is original and has not been submitted elsewhere for the award of any other degree or qualification.

| Project Guide | Head of Department | External Examiner |
|---|---|---|
| Signature: __________ | Signature: __________ | Signature: __________ |
| Name: **[Guide Name]** | Name: **[HOD Name]** | Name: __________ |

---

## Declaration

I hereby declare that this project report, entitled **“AI-Based Intelligent Online Proctoring System,”** is my original work completed under the guidance of **[Guide Name]**. All sources of information used in this report have been acknowledged in the references. The system is intended to assist a human examiner; it does not make a final allegation of misconduct without review.

**Student signature:** ____________________  
**Name:** [Student Name]  
**Date:** [Date]

---

## Acknowledgement

I express my sincere gratitude to **[Guide Name]** for continuous guidance, technical suggestions, and encouragement throughout this project. I thank the Head of the Department, faculty members, laboratory staff, classmates, and my family for providing the facilities and support required to complete this work. I also acknowledge the open-source communities behind Python, OpenCV, MediaPipe, Flask, SQLite, PyTorch, and Ultralytics YOLO, whose tools made the implementation possible.

---

## Abstract

Online examinations offer flexibility and reach, but they also make continuous human invigilation difficult. This project presents an **AI-based intelligent online proctoring system** that analyses a live webcam stream and records visual indicators that may require an examiner’s attention. The system combines eye-gaze estimation, head-pose estimation, mobile-phone detection, face-presence monitoring, multiple-face detection, temporal filtering, and weighted suspicion scoring.

MediaPipe Face Mesh supplies facial landmarks for gaze and pose analysis. Head orientation is estimated by mapping selected two-dimensional facial landmarks to a simplified three-dimensional face model and solving a Perspective-n-Point problem with OpenCV. A custom YOLO model detects mobile phones, while face counts are smoothed over recent frames to reduce false alarms caused by momentary landmark loss. Events must remain active for a configured period before they affect the score. The accumulated score maps to three interpretable verdicts: **NORMAL**, **WARNING**, and **SUSPICIOUS**.

The project provides two interfaces. The desktop application performs calibrated real-time monitoring, displays annotated frames and statistics, and produces a text report when the session ends. The Flask web application provides session control, status monitoring, SQLite-based history, analytics, filtering, comparison, and CSV/JSON/report export facilities. The design is modular, configurable, and suitable as a prototype for academic demonstration and further research.

The system does not claim to prove cheating. Its output is a decision-support signal that should be reviewed by an authorised human, with suitable privacy, consent, and data-retention safeguards.

**Keywords:** online proctoring, computer vision, MediaPipe, YOLO, head pose, gaze estimation, face detection, Flask, SQLite, suspicious-behaviour analysis.

---

## Table of Contents

1. Introduction  
2. Problem Definition and Objectives  
3. Existing and Proposed Systems  
4. Feasibility and Requirements  
5. System Analysis and Design  
6. Methodology and Algorithms  
7. Implementation  
8. Database and API Design  
9. Testing and Validation  
10. Results and Discussion  
11. Security, Privacy, and Ethics  
12. Limitations and Future Enhancements  
13. Conclusion  
14. User Manual  
15. Viva-Voce Preparation  
16. References

---

# 1. Introduction

## 1.1 Background

Remote and hybrid learning have increased the need for reliable online assessment. In a physical examination hall, an invigilator can observe candidate movement, unauthorised devices, absence from the seat, and the presence of another person. A remote examination separates the invigilator from the candidate and makes this level of continuous attention difficult, especially when many candidates are examined simultaneously.

Computer vision can assist by converting a webcam stream into structured observations. Instead of storing only raw video, the system can identify events such as sustained off-screen gaze, significant head rotation, mobile-phone presence, loss of the candidate’s face, or multiple visible faces. These observations can be combined into a risk score and presented to a human examiner.

## 1.2 Project Motivation

The project was motivated by four practical needs:

- scalable monitoring of online examinations;
- real-time identification of events worth reviewing;
- reduction of false alarms caused by single-frame detection errors; and
- generation of understandable session records instead of an unexplained binary decision.

## 1.3 Purpose

The purpose is to build a working prototype that demonstrates how multiple computer-vision signals can be fused into an interpretable proctoring workflow. The system is deliberately designed as an **assistance tool**, not an autonomous disciplinary authority.

## 1.4 Scope

The implemented scope includes:

- webcam-based monitoring of one candidate;
- five-direction eye-gaze classification;
- calibrated head-direction classification;
- mobile-phone detection using a YOLO model;
- zero-, single-, and multiple-face monitoring;
- sustained-event tracking and weighted scoring;
- on-screen status, counters, and final verdict;
- desktop report generation;
- web-based session control, history, analytics, and export; and
- local SQLite persistence.

The scope does not currently include identity verification, audio analysis, screen sharing, browser lockdown, cloud deployment, or automatic disciplinary action.

---

# 2. Problem Definition and Objectives

## 2.1 Problem Statement

To design and implement a real-time online examination monitoring system that uses a standard webcam to detect visual indicators of potentially suspicious behaviour, suppress short-lived false detections, calculate an explainable risk score, and provide session information for human review.

## 2.2 Primary Objective

To develop a modular AI-assisted proctoring prototype that combines gaze, head pose, mobile-phone, and face-presence signals in real time.

## 2.3 Specific Objectives

1. Capture and process webcam frames continuously.
2. Estimate whether the candidate is looking left, right, up, down, or at the screen.
3. Calibrate a neutral head pose and identify meaningful head rotation.
4. Detect a mobile phone above a configurable confidence threshold.
5. identify no-face and multiple-face conditions reliably.
6. Require suspicious behaviour to persist before scoring it.
7. Assign different weights according to the severity of each event.
8. Convert the total score into an understandable verdict.
9. Store and retrieve session information through a lightweight database.
10. Present live status, analytics, exports, and reports through usable interfaces.

## 2.4 Success Criteria

The prototype is successful when it can initialise a webcam session, execute all configured detectors without syntax failure, maintain a consistent state, distinguish score boundaries correctly, smooth face counts, close camera resources safely, and produce a reviewable result. Detection accuracy must be evaluated separately on a labelled and consented dataset before production use.

---

# 3. Existing and Proposed Systems

## 3.1 Existing Approaches

Common remote-proctoring approaches include live human observation, recorded-video review, browser lockdown, and automated vision-based monitoring. Live proctoring provides judgement and context but is expensive and difficult to scale. Recorded review reduces scheduling pressure but requires substantial examiner time. Browser lockdown controls the examination device but cannot fully observe the physical environment. Single-detector vision systems are easier to implement but can miss important context or produce excessive false alarms.

## 3.2 Proposed System

The proposed system combines several weak signals rather than relying on one observation. It calibrates the candidate’s normal pose, analyses frames, filters temporary fluctuations, records sustained events, applies severity-based weights, and presents the combined result. This multi-signal design is more informative than declaring misconduct from one isolated gaze or head movement.

## 3.3 Comparative Analysis

| Criterion | Manual live proctoring | Single-signal automation | Proposed system |
|---|---|---|---|
| Scalability | Low | High | High |
| Human attention required | Continuous | Review after alert | Review after risk indication |
| Signals observed | Broad, subjective | Usually one | Gaze, pose, phone, face count |
| Short-event filtering | Human judgement | Often limited | Timers, buffering, grace period |
| Explainability | Depends on examiner notes | Often limited | Event counts and weighted score |
| Session history | Manual | System-dependent | SQLite history and exports |
| Final authority | Human | May be automated | Human review recommended |

## 3.4 Main Contribution

The project’s main contribution is not a new neural-network architecture. It is the integration of landmark tracking, geometric pose estimation, object detection, temporal filtering, risk fusion, reporting, and web analytics into one understandable academic prototype.

---

# 4. Feasibility and Requirements

## 4.1 Technical Feasibility

The system uses widely available Python libraries and a normal webcam. OpenCV supplies image capture and geometric utilities, MediaPipe supplies facial landmarks, and Ultralytics YOLO performs object detection. CPU execution is supported, while CUDA is selected automatically when available for the YOLO model.

## 4.2 Economic Feasibility

The software stack is open source, SQLite requires no separate database server, and no specialised sensor is required. Therefore, the main cost is development, testing, and the computer already used for the examination.

## 4.3 Operational Feasibility

The desktop interface uses a familiar camera window, and the web interface provides Start, Pause, and Stop controls. A five-second pose calibration reduces setup complexity. However, users must be informed about camera permissions, monitoring purpose, and data handling.

## 4.4 Hardware Requirements

| Component | Minimum | Recommended |
|---|---|---|
| Processor | Modern dual-core CPU | Quad-core or better |
| Memory | 4 GB RAM | 8 GB or more |
| Camera | Integrated/USB webcam | 720p webcam |
| Storage | 1 GB free space | 2 GB or more |
| GPU | Not mandatory | CUDA-capable GPU for faster YOLO inference |
| Lighting | Visible face | Stable, front-facing illumination |

## 4.5 Software Requirements

| Item | Purpose |
|---|---|
| Python 3.10-compatible environment | Application runtime |
| Flask 3.0.0 | Web server and REST endpoints |
| Flask-CORS 4.0.0 | Cross-origin support |
| OpenCV 4.8.0.76 | Camera capture, drawing, and PnP operations |
| MediaPipe 0.10.8 | Face Mesh landmarks |
| Ultralytics 8.1.8 | YOLO inference |
| NumPy 1.24.3 | Numerical calculations |
| Pillow 10.0.0 | Image support |
| SQLite | Local session/event storage |

## 4.6 Functional Requirements

- FR-01: The system shall open the selected webcam.
- FR-02: The desktop mode shall calibrate the candidate’s neutral head pose.
- FR-03: The system shall classify gaze and head direction.
- FR-04: The system shall identify mobile phones above the confidence threshold.
- FR-05: The system shall count visible faces.
- FR-06: The desktop mode shall score sustained suspicious events once per continuous occurrence.
- FR-07: The system shall display current monitoring state.
- FR-08: The system shall generate or export session information.
- FR-09: The web mode shall store and retrieve session history.
- FR-10: The web mode shall provide analytics, filtering, and health information.

## 4.7 Non-Functional Requirements

- **Usability:** clear status labels and simple controls;
- **Maintainability:** separate modules for each detector and shared constants;
- **Performance:** continuous frame processing with optional GPU acceleration;
- **Reliability:** resource cleanup, exception handling, smoothing, and event timers;
- **Portability:** Python-based execution on common desktop operating systems;
- **Privacy:** local processing and controlled data retention are preferred;
- **Explainability:** verdicts are based on visible event counts and documented weights.

---

# 5. System Analysis and Design

## 5.1 High-Level Architecture

```mermaid
flowchart LR
    A[Webcam] --> B[OpenCV Frame Capture]
    B --> C[Eye Gaze Module]
    B --> D[Head Pose Module]
    B --> E[YOLO Mobile Detector]
    B --> F[Face Counter]
    C --> G[Temporal Event Tracking]
    D --> G
    E --> G
    F --> H[Face Buffer and Grace Period]
    H --> G
    G --> I[Weighted Suspicion Score]
    I --> J{Verdict Rules}
    J --> K[NORMAL]
    J --> L[WARNING]
    J --> M[SUSPICIOUS]
    I --> N[Desktop UI and Text Report]
    I --> O[Flask API]
    O --> P[SQLite History]
    O --> Q[Web Dashboard and Exports]
```

## 5.2 Processing Flow

```mermaid
flowchart TD
    S([Start]) --> I[Initialise models, state, and camera]
    I --> C[Five-second desktop calibration]
    C --> R[Read next frame]
    R --> V{Frame available?}
    V -- No --> X[Release resources]
    V -- Yes --> P[Run gaze, pose, mobile, and face analysis]
    P --> T[Apply smoothing and sustained-event timers]
    T --> U[Update counters and weighted score]
    U --> D[Determine verdict]
    D --> O[Display status]
    O --> Q{Quit requested?}
    Q -- No --> R
    Q -- Yes --> X
    X --> G[Generate report]
    G --> E([End])
```

## 5.3 Module Decomposition

| Module | File | Responsibility |
|---|---|---|
| Desktop coordinator | `main.py` | Calibration, capture loop, event scoring, UI, cleanup |
| Eye and face analysis | `eye_movement.py` | Face Mesh gaze features and face count |
| Head-pose analysis | `head_pose.py` | PnP angles, smoothing, calibrated classification |
| Mobile detection | `mobile_detection.py` | YOLO loading, inference, boxes, confidence filtering |
| Shared utilities | `utils.py` | Configuration, state, verdicts, event and face buffers |
| Report generator | `report_generator.py` | End-of-session text summary and recommendations |
| Web application | `app.py` | Session control, database, API, analytics, exports |
| Web interface | `templates/dashboard.html` | Dashboard layout and controls |
| Front-end logic | `static/js/app.js` | API calls, updates, filters, analytics, exports |
| Styling | `static/css/style.css` | Responsive dashboard appearance |

## 5.4 State Model

The central state dictionary begins with zero event counters, zero suspicion score, a `NORMAL` verdict, and a start timestamp. During monitoring, direction, face count, phone status, duration, and frame count are added or updated. Keeping one state structure simplifies display and reporting.

## 5.5 Use Cases

| Actor | Use case | Outcome |
|---|---|---|
| Candidate | Sit for monitored examination | Camera observations are processed |
| Examiner | Start, pause, or stop a session | Session lifecycle is controlled |
| Examiner | View current status | Directions, face count, phone state, and verdict are shown |
| Examiner | Review history | Previous session summaries are retrieved |
| Examiner | Filter or compare sessions | Higher-risk sessions can be prioritised |
| Examiner | Export data/report | Evidence summary can be retained for review |
| Administrator | Check configuration/health | Thresholds and database status are inspected |

---

# 6. Methodology and Algorithms

## 6.1 Frame Acquisition and Calibration

The desktop application opens camera index `0`, requests a resolution of 1280 × 720, and mirrors each frame for a natural user view. For the first five seconds, it estimates a neutral head orientation. Later measurements are compared with this candidate-specific baseline rather than with one rigid universal pose.

## 6.2 Eye-Gaze Estimation

MediaPipe Face Mesh is configured for refined landmarks and up to five faces. For the first detected face, selected points around each eye are converted from normalised coordinates to pixels. The implementation calculates a representative centre for each eye region and normalises its position inside the eye bounding rectangle.

For an eye rectangle with origin `(x₀, y₀)`, width `w`, height `h`, and estimated centre `(xᵢ, yᵢ)`:

```text
normalised_x = (xᵢ - x₀) / w
normalised_y = (yᵢ - y₀) / h
```

The left and right values are averaged. Classification uses the following thresholds:

| Condition | Gaze result |
|---|---|
| average x < 0.35 | Looking Left |
| average x > 0.65 | Looking Right |
| average y < 0.35 | Looking Up |
| average y > 0.65 | Looking Down |
| otherwise | Looking Center |

If MediaPipe is unavailable, the module falls back to an OpenCV Haar cascade for face count, while gaze defaults to centre rather than inventing an unreliable value.

## 6.3 Head-Pose Estimation

Six two-dimensional landmarks are used: nose tip, chin, both eye corners, and both mouth corners. These are matched with a simplified 3D face model. OpenCV’s `solvePnP` estimates the rotation vector and translation vector. Rodrigues conversion produces a rotation matrix from which pitch, yaw, and roll are derived.

To reduce frame-to-frame jitter, each angle is averaged over a history of ten measurements:

```text
smoothed_angle = (a₁ + a₂ + ... + aₙ) / n, where n ≤ 10
```

Offsets from the calibrated pose are compared with configured thresholds:

| Angle | Threshold | Meaning |
|---|---:|---|
| Pitch | 8° | Up/down movement |
| Yaw | 12° | Left/right movement |
| Roll | 5° | Neutral-pose tolerance |

An additional roll check can classify the state as tilted. The previous state is retained in an ambiguous region to improve stability.

## 6.4 Mobile-Phone Detection

The module loads `model/best.pt` using Ultralytics YOLO and moves it to CUDA when available, otherwise CPU. Every frame is passed to the model. A box is accepted only when its class is `0` and confidence is at least `0.60`. Accepted detections are annotated with a bounding box and confidence label.

## 6.5 Face-Presence Smoothing

Raw face counts can flicker when the candidate turns or lighting changes. `FaceDetectionBuffer` stores ten recent counts. At least six frames must contain a face to establish stable presence, and at least six must show multiple faces to establish that condition. A two-second grace period follows the most recent visible face before a no-face condition is reportable.

This creates two layers of protection against false alarms:

1. majority evidence across the recent frame buffer; and
2. a time grace period after detection loss.

## 6.6 Sustained-Event Tracking

`EventTracker` starts a timer when an event appears. The desktop system scores it only after it remains active for three seconds. A continuous occurrence is scored once; the tracker resets only after the condition disappears. This prevents a 30 FPS stream from adding approximately 30 penalties per second for one behaviour.

## 6.7 Suspicion Scoring

Let each event count be `nᵢ` and its severity weight be `wᵢ`. The total score is:

```text
Suspicion Score S = Σ(nᵢ × wᵢ)
```

| Event | Weight |
|---|---:|
| Gaze left/right/up | +1 |
| Gaze down | +2 |
| Head left/right/up | +1 |
| Head down | +2 |
| Mobile phone detected | +5 |
| No face detected | +5 |
| Multiple faces detected | +10 |

The verdict function is deterministic:

| Score | Verdict | Interpretation |
|---:|---|---|
| `S < 5` | NORMAL | No significant accumulated risk |
| `5 ≤ S < 15` | WARNING | Session requires attention |
| `S ≥ 15` | SUSPICIOUS | Priority human review recommended |

The weights reflect prototype severity assumptions and should be calibrated with institutional policy and validation data before real deployment.

---

# 7. Implementation

## 7.1 Desktop Application

`main.py` is the primary fully integrated monitoring path. It initialises state and trackers, performs five-second calibration, processes each frame, applies stability rules, increments event counters, calculates the verdict, displays annotated information, and safely releases the camera in a `finally` block. Pressing `Q` ends the session and generates a report.

## 7.2 Desktop Display

The OpenCV display contains:

- current verdict and suspicion score;
- face count and warnings;
- eye and head direction;
- mobile detection state;
- violation statistics; and
- calibration countdown.

Colours make the verdict readable: green for normal, yellow for warning, and red for suspicious.

## 7.3 Web Application

`app.py` implements a Flask server with a background camera-processing thread. It offers Start, Pause, and Stop operations, live status polling, session persistence, analytics, comparisons, filters, exports, and a database health check. The dashboard contains Live Monitor, History, Analytics, Export, and Configuration tabs.

## 7.4 Important Integration Status

The desktop workflow currently contains the complete temporal event scoring and calibrated pose logic. The web processing loop currently updates raw detector state and frame count, but does not yet apply the same `EventTracker`, `FaceDetectionBuffer`, score increments, or desktop calibration sequence. Therefore, the current web layer is best described as a dashboard and session-management prototype. A priority enhancement is to extract one shared `ProctoringEngine` used identically by both desktop and web modes.

Stating this boundary is important for technical accuracy and demonstrates awareness of verification and software integration quality.

## 7.5 Error Handling and Resource Management

- Camera-open and frame-read failures are checked.
- Detector exceptions return safe defaults where practical.
- The YOLO load failure is caught and reported.
- Camera resources and OpenCV windows are released at exit.
- Database queries use parameter placeholders for values.
- HTTP routes return appropriate error responses for missing sessions or invalid state.
- Logs are written to both a file and the console in web mode.

## 7.6 Project Structure

```text
project/
├── app.py
├── main.py
├── eye_movement.py
├── head_pose.py
├── mobile_detection.py
├── report_generator.py
├── utils.py
├── config_example.py
├── requirements.txt
├── model/
│   └── best.pt
├── templates/
│   └── dashboard.html
└── static/
    ├── css/style.css
    └── js/app.js
```

---

# 8. Database and API Design

## 8.1 Database Choice

SQLite was selected because it is serverless, simple to distribute, and adequate for a local prototype. Two related tables are created automatically.

## 8.2 Entity Relationship

```mermaid
erDiagram
    SESSIONS ||--o{ EVENTS : contains
    SESSIONS {
        text id PK
        text start_time
        text end_time
        integer duration
        text verdict
        real suspicion_score
        text report_path
        timestamp created_at
    }
    EVENTS {
        integer id PK
        text session_id FK
        text event_type
        real timestamp
        text description
    }
```

## 8.3 REST API Summary

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Render dashboard |
| GET | `/api/status` | Return live session state |
| POST | `/api/session/start` | Start camera session |
| POST | `/api/session/pause` | Toggle pause state |
| POST | `/api/session/stop` | Stop and save session |
| GET | `/api/sessions` | List saved sessions |
| GET | `/api/sessions/<id>` | Return one session and events |
| GET | `/api/config` | Return active score configuration |
| GET | `/api/analytics/summary` | Aggregate counts, time, and risk |
| GET | `/api/analytics/trends` | Return session trend information |
| GET | `/api/analytics/compare/<id1>/<id2>` | Compare two sessions |
| GET | `/api/export/csv` | Export session data as CSV |
| GET | `/api/export/json` | Export session data as JSON |
| GET | `/api/export/report/<id>` | Generate a session report |
| POST | `/api/sessions/filter` | Filter by verdict and score |
| GET | `/api/health` | Check database health |

## 8.4 Dashboard Features

The front end polls API endpoints using JavaScript `fetch`. It presents session duration, processed-frame count, session ID, verdict, score, gaze, head direction, phone status, face count, alerts, session history, aggregate analytics, score filtering, CSV/JSON export, report export, and system configuration.

---

# 9. Testing and Validation

## 9.1 Testing Strategy

Testing is divided into deterministic logic tests, integration tests, camera scenario tests, and non-functional evaluation. This separation avoids confusing code correctness with model accuracy.

## 9.2 Tests Executed During Report Preparation

The following deterministic checks were executed in the project’s Python environment on 24 June 2026:

| Test ID | Test | Expected | Result |
|---|---|---|---|
| T-01 | Compile all eight Python source files | No syntax error | PASS |
| T-02 | Scores 0 and 4 | NORMAL | PASS |
| T-03 | Scores 5 and 14 | WARNING | PASS |
| T-04 | Scores 15 and 30 | SUSPICIOUS | PASS |
| T-05 | Ten single-face samples | Stable count = 1 | PASS |
| T-06 | Ten multiple-face samples | Stable count = 2 | PASS |
| T-07 | Initialise system state | Score 0 and NORMAL | PASS |

## 9.3 Camera Scenario Test Plan

These tests should be executed on the final demonstration machine and recorded with screenshots. They are not marked as passed here without controlled observation.

| Test ID | Scenario | Expected behaviour |
|---|---|---|
| C-01 | Candidate faces screen during calibration | Neutral baseline captured |
| C-02 | Candidate looks left for more than 3 seconds | One eye event after timeout |
| C-03 | Candidate briefly glances left | No score if shorter than timeout |
| C-04 | Candidate turns head right | Right pose shown; sustained event scored |
| C-05 | Candidate displays a phone clearly | Box shown; phone event scored after timeout |
| C-06 | Candidate leaves camera view | No-face event after buffer/grace/timer logic |
| C-07 | Second person remains visible | Multiple-face event and +10 score |
| C-08 | Candidate returns to normal then repeats event | New occurrence can be scored |
| C-09 | Press `Q` | Camera closes and text report is generated |
| C-10 | Stop web session | Session record appears in history |

## 9.4 Boundary and Negative Tests

- Test exactly at confidence `0.60` and immediately below it.
- Test scores exactly at 5 and 15.
- Test face buffer with 5/10 and 6/10 positive frames.
- Test camera unavailable or already used by another program.
- Test missing/corrupt YOLO weights.
- Test low light, glasses, partial face occlusion, and side lighting.
- Test API calls when no session is running.
- Test an unknown session ID and malformed filter input.

## 9.5 Accuracy Evaluation Plan

A defensible accuracy claim requires a labelled test set. With informed consent, record scenarios across multiple participants, lighting conditions, skin tones, eyewear, camera angles, and device types. For each detector calculate:

```text
Precision = TP / (TP + FP)
Recall    = TP / (TP + FN)
F1-score  = 2 × Precision × Recall / (Precision + Recall)
```

Also report confusion matrices and event-level false alarms per hour. No numerical accuracy percentage should be presented until this experiment has been performed.

---

# 10. Results and Discussion

## 10.1 Achieved Results

The project achieves a modular end-to-end desktop monitoring pipeline and a substantial web/dashboard layer. The desktop application integrates multiple visual signals, calibration, temporal filtering, weighted scoring, a three-level verdict, annotated output, cleanup, and report generation. Deterministic score boundaries and face smoothing behave as designed in the executed tests.

The web implementation demonstrates session lifecycle management, SQLite persistence, history retrieval, analytics, filtering, comparison, export, and health monitoring. This provides a strong foundation for centralised review once the shared scoring engine is integrated.

## 10.2 Interpretation

The design’s strongest aspect is temporal reasoning. A single unusual frame is not immediately treated as an offence. Face counts use recent-frame voting and a grace period, while suspicious behaviours require continuous detection. Severity weighting also distinguishes an ordinary off-screen glance from multiple faces in the scene.

## 10.3 Expected Demonstration Output

During a successful desktop demonstration, the examiner should see a calibration countdown followed by real-time gaze, pose, phone, and face status. Sustained events increment counters and score. The colour-coded verdict changes at scores 5 and 15. Exiting writes a summary containing duration, violation counts, final score, verdict, and recommendations.

## 10.4 Screenshots to Add Before Submission

For higher presentation marks, replace the placeholders below with screenshots from the final machine:

1. **Figure 1:** Desktop calibration screen — `[Insert screenshot]`
2. **Figure 2:** Normal monitoring state — `[Insert screenshot]`
3. **Figure 3:** Mobile-phone bounding box — `[Insert screenshot]`
4. **Figure 4:** Warning or suspicious verdict — `[Insert screenshot]`
5. **Figure 5:** Web dashboard live tab — `[Insert screenshot]`
6. **Figure 6:** Analytics and session history — `[Insert screenshot]`
7. **Figure 7:** Generated session report — `[Insert screenshot]`

Each figure should have a number, caption, and one sentence explaining what it proves.

---

# 11. Security, Privacy, and Ethics

## 11.1 Privacy Principles

Webcam analysis involves personal and potentially biometric information. Deployment should follow purpose limitation, data minimisation, informed consent, access control, defined retention periods, and secure deletion. Local processing can reduce transmission risk, but local database and report files still require protection.

## 11.2 Fairness

Lighting, camera quality, facial features, eyewear, disability, cultural behaviour, and movement patterns may affect detector output. Thresholds must be evaluated on a diverse population. Candidates should have an accessible appeal and alternative assessment process.

## 11.3 Human Oversight

A high score is an indication for review, not proof of misconduct. A human should examine context and supporting records before making any decision. Legitimate causes include reading a permitted document, responding to a disturbance, camera failure, or accessibility needs.

## 11.4 Current Security Considerations

Before production deployment, the web application should disable debug mode, restrict CORS, add authentication and role-based authorisation, use CSRF protection where appropriate, validate all inputs, protect exports, encrypt sensitive data, and place the service behind HTTPS. The current Flask development server is suitable for local demonstration, not direct public exposure.

## 11.5 Model Loading

PyTorch model files can contain serialised objects. Only trusted, version-controlled model weights should be loaded. The current compatibility patch permits full model loading and therefore increases the importance of verifying the source and integrity of `best.pt`.

---

# 12. Limitations and Future Enhancements

## 12.1 Current Limitations

- Gaze uses the average of selected eye-region points rather than a dedicated pupil-centre estimator.
- Camera geometry is approximated rather than calibrated for each physical camera.
- Thresholds are hand configured and not yet validated on a labelled diverse dataset.
- Low light, occlusion, glasses, and extreme camera angles may reduce reliability.
- The web loop does not yet share the desktop scoring and calibration pipeline.
- If YOLO loading fails, the mobile function requires an explicit no-model guard before safe continued inference.
- SQLite and global in-memory session state suit one local process, not many concurrent users.
- Authentication, authorisation, HTTPS, and production data governance are not implemented.
- The current report is primarily an event summary and does not attach evidence frames.
- No identity verification, audio analysis, screen monitoring, or browser lockdown is included.

## 12.2 Future Enhancements

1. Extract a shared `ProctoringEngine` for desktop and web modes.
2. Add an explicit safe return when the YOLO model is unavailable.
3. Use true iris landmarks and per-user gaze calibration.
4. Perform camera calibration for improved pose geometry.
5. Store event timestamps and selected evidence frames with privacy controls.
6. Add authenticated examiner/candidate roles and audit logs.
7. Encrypt sensitive records and automate retention/deletion.
8. Replace the Flask development server with a production WSGI deployment.
9. Support multiple concurrent sessions with isolated state and a production database.
10. Build a labelled evaluation dataset and publish precision, recall, F1, and fairness results.
11. Add liveness and identity verification with explicit consent.
12. Add notification rules and institution-specific configuration through a validated admin interface.

---

# 13. Conclusion

The AI-Based Intelligent Online Proctoring System demonstrates how computer vision and web technologies can assist remote examination monitoring. It integrates gaze estimation, calibrated head pose, phone detection, face-count analysis, temporal filtering, weighted scoring, visual feedback, reporting, persistence, analytics, and export features in a modular Python project.

The project’s key design principle is that suspicious behaviour should be interpreted over time and across signals. This reduces the risk of reacting to isolated frames and makes the final score easier to explain. Deterministic logic tests confirm the verdict boundaries, initial state, and face-smoothing behaviour, while full accuracy evaluation remains a clearly defined next step.

With shared desktop/web scoring, rigorous dataset validation, production security, and privacy governance, this prototype can evolve into a more robust examination-support platform. Even then, human review should remain central because automated observations cannot independently establish intent or misconduct.

---

# 14. User Manual

## 14.1 Installation

From the repository root in PowerShell:

```powershell
cd project
..\venv310\Scripts\Activate.ps1
pip install -r requirements.txt
```

If a virtual environment has not been created:

```powershell
python -m venv ..\venv310
..\venv310\Scripts\Activate.ps1
pip install -r requirements.txt
```

Ensure `model/best.pt` exists and the webcam is not being used by another application.

## 14.2 Run Desktop Monitoring

```powershell
python main.py
```

Keep the head straight and look at the screen during the five-second calibration. Press `Q` to stop and generate the report.

## 14.3 Run Web Dashboard

```powershell
python app.py
```

Open `http://localhost:5000` in a browser. Use the dashboard to start, pause, and stop a session and to inspect history or exports. Run only one camera-based mode at a time.

## 14.4 Common Troubleshooting

| Problem | Suggested check |
|---|---|
| Camera does not open | Close video-call apps and verify camera permission |
| MediaPipe import fails | Activate the correct environment and reinstall requirements |
| Mobile detector unavailable | Verify `model/best.pt` and compatible PyTorch/Ultralytics versions |
| Low detection stability | Improve front lighting and camera position |
| Port 5000 unavailable | Stop the conflicting service or change the Flask port |
| Database is locked | Ensure only the intended application instance is writing |

---

# 15. Viva-Voce Preparation

## 15.1 One-Minute Project Explanation

“This project is an AI-assisted online proctoring prototype. It takes webcam frames and runs four forms of analysis: eye gaze, head pose, mobile-phone detection, and face counting. MediaPipe gives facial landmarks, OpenCV solves head orientation, and a YOLO model detects phones. To avoid scoring every frame, I use smoothing, a grace period, and three-second event timers. Each sustained event has a severity weight, and the total becomes Normal, Warning, or Suspicious. The desktop version performs the complete real-time scoring and generates a report. The Flask and SQLite layer provides session controls, history, analytics, filtering, and exports. The output supports human review; it does not independently prove cheating.”

## 15.2 Likely Questions and Strong Answers

**Q1. Why combine multiple detectors?**  
One signal is ambiguous. A glance can be harmless, while repeated gaze deviation combined with phone or multiple-face detection provides stronger context. Fusion also produces a more explainable risk profile.

**Q2. Why use MediaPipe?**  
It supplies efficient, dense facial landmarks suitable for real-time eye-region and head-pose calculations without training a landmark model from scratch.

**Q3. What is solvePnP?**  
It estimates camera-relative pose by finding rotation and translation that best align known 3D model points with observed 2D image points.

**Q4. How are false alarms reduced?**  
The system uses a ten-frame face buffer, six-frame majority, two-second face-loss grace period, ten-sample angle smoothing, calibrated head baseline, and three-second sustained-event timers.

**Q5. Why is multiple-face detection weighted more heavily?**  
It represents a higher-risk condition in the prototype policy, so it adds 10 points compared with minor directional events. These weights must still be validated and approved institutionally.

**Q6. Why SQLite?**  
It is lightweight, serverless, easy to distribute, and sufficient for a single-machine academic prototype.

**Q7. Does the system prove cheating?**  
No. It detects observable conditions and prioritises sessions for human review. Intent cannot be inferred reliably from these signals alone.

**Q8. What would you improve first?**  
I would create one shared scoring engine for desktop and web modes, add robust model-failure handling, and conduct labelled multi-user accuracy and fairness testing.

**Q9. Why not report an accuracy percentage?**  
An accuracy claim without a labelled, representative test dataset is not scientifically defensible. The report instead provides a proper precision/recall/F1 evaluation plan.

**Q10. What makes the project technically interesting?**  
It integrates neural inference, geometric pose estimation, temporal state machines, weighted decision logic, REST APIs, persistence, analytics, and ethical human oversight in one system.

---

# 16. References

1. OpenCV Documentation, *Open Source Computer Vision Library*, https://docs.opencv.org/
2. Google AI Edge, *MediaPipe Face Landmarker*, https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker
3. Ultralytics Documentation, *Ultralytics YOLO*, https://docs.ultralytics.com/
4. Pallets Projects, *Flask Documentation*, https://flask.palletsprojects.com/
5. SQLite Documentation, *SQLite Database Engine*, https://www.sqlite.org/docs.html
6. PyTorch Documentation, *PyTorch*, https://pytorch.org/docs/stable/index.html
7. NumPy Documentation, *NumPy User Guide*, https://numpy.org/doc/stable/
8. Project source files: `main.py`, `app.py`, `eye_movement.py`, `head_pose.py`, `mobile_detection.py`, `utils.py`, and `report_generator.py`.

---

## Appendix A: Configuration Summary

| Parameter | Current value |
|---|---:|
| Calibration time | 5 seconds |
| Sustained event timeout | 3 seconds |
| Mobile confidence | 0.60 |
| Face buffer | 10 frames |
| Minimum stable face evidence | 6 frames |
| Face-loss grace period | 2 seconds |
| Pitch threshold | 8° |
| Yaw threshold | 12° |
| Roll threshold | 5° |
| Warning score | 5 |
| Suspicious score | 15 |

## Appendix B: Submission Checklist

- [ ] Replace all bracketed student, institution, guide, and date fields.
- [ ] Add institution logo and required cover-page format.
- [ ] Capture and insert the seven suggested screenshots.
- [ ] Run all camera scenario tests and record actual observations.
- [ ] Add page numbers after exporting to PDF or DOCX.
- [ ] Check the department’s required font, margins, and citation style.
- [ ] Include source code/repository link if permitted.
- [ ] Demonstrate both a normal case and one sustained suspicious event.
- [ ] Be ready to explain limitations and human-review safeguards.

