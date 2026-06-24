"""
Flask web application for the AI-Based Intelligent Online Proctoring System.

Advanced Features:
- Starting/stopping proctoring sessions
- Real-time monitoring dashboard with analytics
- Historical session analytics with statistics
- Configuration management
- Session comparison and reporting
- Advanced filtering and export
- Performance monitoring
- Event logging and analysis

Author: Proctoring System v2.0
Version: 2.0.1
License: MIT
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import cv2
import threading
import json
import os
import logging
import csv
from datetime import datetime, timedelta
import sqlite3
from pathlib import Path
from functools import wraps
import time

# Import proctoring modules
from eye_movement import process_eye_movement, get_face_count
from head_pose import process_head_pose
from mobile_detection import process_mobile_detection
from report_generator import generate_report
from utils import (
    initialize_system_state,
    get_verdict,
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

app = Flask(__name__)
CORS(app)

# Configuration
DATABASE_PATH = Path("sessions.db")
OUTPUT_DIR = Path("reports")
EXPORT_DIR = Path("exports")
OUTPUT_DIR.mkdir(exist_ok=True)
EXPORT_DIR.mkdir(exist_ok=True)

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('proctoring.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Global state
class ProctoringSession:
    def __init__(self):
        self.is_running = False
        self.is_paused = False
        self.session_id = None
        self.start_time = None
        self.system_state = None
        self.video_capture = None
        self.thread = None
        self.frame_count = 0
        self.events = []
        self.detection_counts = {
            'mobile': 0,
            'no_face': 0,
            'multiple_faces': 0,
            'suspicious_movements': 0
        }
        
    def reset(self):
        self.is_running = False
        self.is_paused = False
        self.session_id = None
        self.start_time = None
        self.system_state = None
        self.video_capture = None
        self.thread = None
        self.frame_count = 0
        self.events = []
        self.detection_counts = {
            'mobile': 0,
            'no_face': 0,
            'multiple_faces': 0,
            'suspicious_movements': 0
        }

proctoring_session = ProctoringSession()

# ==============================================================================
# DATABASE FUNCTIONS
# ==============================================================================

def init_db():
    """Initialize the SQLite database."""
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS sessions (
            id TEXT PRIMARY KEY,
            start_time TEXT,
            end_time TEXT,
            duration INTEGER,
            verdict TEXT,
            suspicion_score REAL,
            report_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            event_type TEXT,
            timestamp REAL,
            description TEXT,
            FOREIGN KEY(session_id) REFERENCES sessions(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def save_session(session_id, start_time, end_time, duration, verdict, score, report_path=None):
    """Save session to database."""
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO sessions (id, start_time, end_time, duration, verdict, suspicion_score, report_path)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (session_id, start_time, end_time, duration, verdict, score, report_path))
    
    conn.commit()
    conn.close()

def save_event(session_id, event_type, timestamp, description):
    """Save event to database."""
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO events (session_id, event_type, timestamp, description)
        VALUES (?, ?, ?, ?)
    ''', (session_id, event_type, timestamp, description))
    
    conn.commit()
    conn.close()

def get_sessions():
    """Get all sessions from database."""
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    
    c.execute('SELECT * FROM sessions ORDER BY created_at DESC')
    sessions = c.fetchall()
    conn.close()
    
    return [
        {
            'id': s[0],
            'start_time': s[1],
            'end_time': s[2],
            'duration': s[3],
            'verdict': s[4],
            'suspicion_score': s[5],
            'report_path': s[6],
            'created_at': s[7]
        } for s in sessions
    ]

# ==============================================================================
# PROCTORING LOGIC
# ==============================================================================

def process_video_stream():
    """Main video processing loop."""
    try:
        while proctoring_session.is_running:
            if proctoring_session.is_paused:
                continue
                
            ret, frame = proctoring_session.video_capture.read()
            if not ret:
                break
            
            # Process frame for all detections
            frame, gaze_direction = process_eye_movement(frame)
            frame, head_direction = process_head_pose(frame)
            frame, mobile_detected = process_mobile_detection(frame)
            face_count = get_face_count(frame)
            
            # Update system state
            duration = time.time() - proctoring_session.start_time
            proctoring_session.system_state['current_duration'] = duration
            proctoring_session.system_state['gaze_direction'] = gaze_direction
            proctoring_session.system_state['head_direction'] = head_direction
            proctoring_session.system_state['mobile_detected'] = mobile_detected
            proctoring_session.system_state['face_count'] = face_count
            
            proctoring_session.frame_count += 1
            
    except Exception as e:
        print(f"Error in video processing: {e}")
        proctoring_session.is_running = False

# ==============================================================================
# ROUTES - Dashboard
# ==============================================================================

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    """Get current session status."""
    if not proctoring_session.is_running:
        return jsonify({
            'running': False,
            'paused': False,
            'session_id': None
        })
    
    duration = time.time() - proctoring_session.start_time if proctoring_session.start_time else 0
    
    return jsonify({
        'running': True,
        'paused': proctoring_session.is_paused,
        'session_id': proctoring_session.session_id,
        'duration': int(duration),
        'frame_count': proctoring_session.frame_count,
        'state': {
            'verdict': proctoring_session.system_state.get('verdict', 'NORMAL') if proctoring_session.system_state else 'NORMAL',
            'suspicion_score': proctoring_session.system_state.get('suspicion_score', 0) if proctoring_session.system_state else 0,
            'gaze_direction': proctoring_session.system_state.get('gaze_direction', 'CENTER') if proctoring_session.system_state else 'CENTER',
            'head_direction': proctoring_session.system_state.get('head_direction', 'FORWARD') if proctoring_session.system_state else 'FORWARD',
            'mobile_detected': proctoring_session.system_state.get('mobile_detected', False) if proctoring_session.system_state else False,
            'face_count': proctoring_session.system_state.get('face_count', 0) if proctoring_session.system_state else 0,
        }
    })

# ==============================================================================
# ROUTES - Session Control
# ==============================================================================

@app.route('/api/session/start', methods=['POST'])
def start_session():
    """Start a new proctoring session."""
    if proctoring_session.is_running:
        return jsonify({'error': 'Session already running'}), 400
    
    try:
        # Generate session ID
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        proctoring_session.session_id = session_id
        proctoring_session.start_time = time.time()
        proctoring_session.is_running = True
        proctoring_session.system_state = initialize_system_state()
        
        # Initialize video capture
        proctoring_session.video_capture = cv2.VideoCapture(0)
        proctoring_session.video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        proctoring_session.video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Start video processing thread
        proctoring_session.thread = threading.Thread(target=process_video_stream, daemon=True)
        proctoring_session.thread.start()
        
        save_event(session_id, 'session_start', 0, 'Proctoring session started')
        
        return jsonify({
            'session_id': session_id,
            'start_time': datetime.fromtimestamp(proctoring_session.start_time).isoformat()
        })
    
    except Exception as e:
        proctoring_session.reset()
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/stop', methods=['POST'])
def stop_session():
    """Stop current proctoring session."""
    if not proctoring_session.is_running:
        return jsonify({'error': 'No session running'}), 400
    
    try:
        proctoring_session.is_running = False
        
        if proctoring_session.video_capture:
            proctoring_session.video_capture.release()
        
        if proctoring_session.thread:
            proctoring_session.thread.join(timeout=5)
        
        # Generate report
        end_time = time.time()
        duration = int(end_time - proctoring_session.start_time)
        
        verdict = proctoring_session.system_state.get('verdict', 'NORMAL')
        score = proctoring_session.system_state.get('suspicion_score', 0)
        
        # Save session to database
        save_session(
            proctoring_session.session_id,
            datetime.fromtimestamp(proctoring_session.start_time).isoformat(),
            datetime.fromtimestamp(end_time).isoformat(),
            duration,
            verdict,
            score
        )
        
        session_id = proctoring_session.session_id
        proctoring_session.reset()
        
        return jsonify({
            'session_id': session_id,
            'duration': duration,
            'verdict': verdict,
            'score': score
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/session/pause', methods=['POST'])
def pause_session():
    """Pause current session."""
    if not proctoring_session.is_running:
        return jsonify({'error': 'No session running'}), 400
    
    proctoring_session.is_paused = not proctoring_session.is_paused
    
    return jsonify({'paused': proctoring_session.is_paused})

# ==============================================================================
# ROUTES - History
# ==============================================================================

@app.route('/api/sessions')
def list_sessions():
    """Get list of all sessions."""
    sessions = get_sessions()
    return jsonify(sessions)

@app.route('/api/sessions/<session_id>')
def get_session_details(session_id):
    """Get details of specific session."""
    conn = sqlite3.connect(DATABASE_PATH)
    c = conn.cursor()
    
    c.execute('SELECT * FROM sessions WHERE id = ?', (session_id,))
    session = c.fetchone()
    
    c.execute('SELECT * FROM events WHERE session_id = ? ORDER BY timestamp', (session_id,))
    events = c.fetchall()
    
    conn.close()
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    return jsonify({
        'session': {
            'id': session[0],
            'start_time': session[1],
            'end_time': session[2],
            'duration': session[3],
            'verdict': session[4],
            'suspicion_score': session[5],
            'report_path': session[6],
        },
        'events': [
            {
                'id': e[0],
                'event_type': e[2],
                'timestamp': e[3],
                'description': e[4]
            } for e in events
        ]
    })

# ==============================================================================
# ROUTES - Configuration
# ==============================================================================

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current system configuration."""
    return jsonify({
        'calibration_time': CALIBRATION_TIME,
        'warning_threshold': WARNING_THRESHOLD,
        'suspicious_threshold': SUSPICIOUS_THRESHOLD,
        'scores': {
            'look_left': SCORE_LOOK_LEFT,
            'look_right': SCORE_LOOK_RIGHT,
            'look_up': SCORE_LOOK_UP,
            'look_down': SCORE_LOOK_DOWN,
            'head_left': SCORE_HEAD_LEFT,
            'head_right': SCORE_HEAD_RIGHT,
            'head_up': SCORE_HEAD_UP,
            'head_down': SCORE_HEAD_DOWN,
            'mobile_detected': SCORE_MOBILE_DETECTED,
            'no_face': SCORE_NO_FACE,
            'multiple_faces': SCORE_MULTIPLE_FACES,
        }
    })

# ==============================================================================
# ROUTES - Advanced Analytics
# ==============================================================================

@app.route('/api/analytics/summary', methods=['GET'])
def get_analytics_summary():
    """Get comprehensive analytics summary."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        # Total sessions
        c.execute('SELECT COUNT(*) FROM sessions')
        total_sessions = c.fetchone()[0]
        
        # Sessions by verdict
        verdicts = {}
        for verdict in ['NORMAL', 'WARNING', 'SUSPICIOUS']:
            c.execute('SELECT COUNT(*) FROM sessions WHERE verdict = ?', (verdict,))
            verdicts[verdict] = c.fetchone()[0]
        
        # Average score
        c.execute('SELECT AVG(suspicion_score) FROM sessions')
        avg_score = c.fetchone()[0] or 0
        
        # Total monitoring time
        c.execute('SELECT SUM(duration) FROM sessions')
        total_time = c.fetchone()[0] or 0
        
        # Highest risk session
        c.execute('SELECT id, suspicion_score, verdict FROM sessions ORDER BY suspicion_score DESC LIMIT 1')
        high_risk = c.fetchone()
        
        conn.close()
        
        return jsonify({
            'total_sessions': total_sessions,
            'verdicts': verdicts,
            'average_score': round(avg_score, 2),
            'total_monitoring_time': int(total_time),
            'high_risk_session': {
                'id': high_risk[0] if high_risk else None,
                'score': high_risk[1] if high_risk else None,
                'verdict': high_risk[2] if high_risk else None
            },
            'generated_at': datetime.now().isoformat()
        })
    except Exception as e:
        logger.error(f"Analytics error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/trends', methods=['GET'])
def get_trends():
    """Get session trends over time."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        # Sessions per day (last 30 days)
        query = """
        SELECT DATE(start_time) as day, COUNT(*) as count, 
               AVG(suspicion_score) as avg_score
        FROM sessions
        WHERE start_time > datetime('now', '-30 days')
        GROUP BY DATE(start_time)
        ORDER BY day
        """
        c.execute(query)
        trends = [{'date': row[0], 'count': row[1], 'avg_score': row[2]} 
                  for row in c.fetchall()]
        
        conn.close()
        return jsonify(trends)
    except Exception as e:
        logger.error(f"Trends error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/analytics/compare/<session1>/<session2>', methods=['GET'])
def compare_sessions(session1, session2):
    """Compare two sessions."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        sessions = {}
        for sid in [session1, session2]:
            c.execute('SELECT * FROM sessions WHERE id = ?', (sid,))
            row = c.fetchone()
            if row:
                sessions[sid] = {
                    'duration': row[3],
                    'verdict': row[4],
                    'score': row[5]
                }
        
        conn.close()
        
        return jsonify({
            'session1': sessions.get(session1),
            'session2': sessions.get(session2),
            'difference': {
                'score_diff': abs(sessions.get(session1, {}).get('score', 0) - 
                                sessions.get(session2, {}).get('score', 0))
            }
        })
    except Exception as e:
        logger.error(f"Compare error: {e}")
        return jsonify({'error': str(e)}), 500

# ==============================================================================
# ROUTES - Export & Reporting
# ==============================================================================

@app.route('/api/export/csv', methods=['GET'])
def export_csv():
    """Export all sessions to CSV."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        c.execute('SELECT * FROM sessions ORDER BY created_at DESC')
        sessions = c.fetchall()
        
        # Create CSV file
        filename = f"sessions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        filepath = EXPORT_DIR / filename
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Start Time', 'End Time', 'Duration (s)', 
                           'Verdict', 'Score', 'Created At'])
            writer.writerows(sessions)
        
        conn.close()
        
        logger.info(f"CSV exported: {filename}")
        return send_file(filepath, as_attachment=True, download_name=filename)
    except Exception as e:
        logger.error(f"Export error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/json', methods=['GET'])
def export_json():
    """Export all sessions to JSON."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        c.execute('SELECT * FROM sessions ORDER BY created_at DESC')
        sessions = c.fetchall()
        
        data = {
            'exported_at': datetime.now().isoformat(),
            'total_sessions': len(sessions),
            'sessions': [
                {
                    'id': s[0],
                    'start_time': s[1],
                    'end_time': s[2],
                    'duration': s[3],
                    'verdict': s[4],
                    'score': s[5]
                } for s in sessions
            ]
        }
        
        # Save to file
        filename = f"sessions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = EXPORT_DIR / filename
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        conn.close()
        
        logger.info(f"JSON exported: {filename}")
        return send_file(filepath, as_attachment=True, download_name=filename)
    except Exception as e:
        logger.error(f"Export error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/export/report/<session_id>', methods=['GET'])
def export_session_report(session_id):
    """Export detailed session report."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        
        c.execute('SELECT * FROM sessions WHERE id = ?', (session_id,))
        session = c.fetchone()
        
        if not session:
            return jsonify({'error': 'Session not found'}), 404
        
        c.execute('SELECT * FROM events WHERE session_id = ? ORDER BY timestamp', (session_id,))
        events = c.fetchall()
        
        # Generate text report
        report = f"""
PROCTORING SESSION REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Session ID: {session[0]}
Start Time: {session[1]}
End Time: {session[2]}
Duration: {session[3]} seconds
Verdict: {session[4]}
Suspicion Score: {session[5]}

Event Log:
{'='*50}
"""
        
        for event in events:
            report += f"\nTime: {event[3]:.1f}s | Type: {event[2]} | {event[4]}\n"
        
        # Save report
        filename = f"report_{session_id}.txt"
        filepath = EXPORT_DIR / filename
        
        with open(filepath, 'w') as f:
            f.write(report)
        
        conn.close()
        
        logger.info(f"Report exported: {filename}")
        return send_file(filepath, as_attachment=True, download_name=filename)
    except Exception as e:
        logger.error(f"Report export error: {e}")
        return jsonify({'error': str(e)}), 500

# ==============================================================================
# ROUTES - Advanced Filtering
# ==============================================================================

@app.route('/api/sessions/filter', methods=['POST'])
def filter_sessions():
    """Filter sessions by criteria."""
    try:
        filters = request.json or {}
        
        query = 'SELECT * FROM sessions WHERE 1=1'
        params = []
        
        # Filter by verdict
        if 'verdict' in filters and filters['verdict']:
            query += ' AND verdict = ?'
            params.append(filters['verdict'])
        
        # Filter by score range
        if 'min_score' in filters and filters['min_score'] is not None:
            query += ' AND suspicion_score >= ?'
            params.append(filters['min_score'])
        
        if 'max_score' in filters and filters['max_score'] is not None:
            query += ' AND suspicion_score <= ?'
            params.append(filters['max_score'])
        
        # Filter by date range
        if 'start_date' in filters and filters['start_date']:
            query += ' AND start_time >= ?'
            params.append(filters['start_date'])
        
        if 'end_date' in filters and filters['end_date']:
            query += ' AND start_time <= ?'
            params.append(filters['end_date'])
        
        # Filter by duration
        if 'min_duration' in filters and filters['min_duration']:
            query += ' AND duration >= ?'
            params.append(filters['min_duration'])
        
        query += ' ORDER BY created_at DESC'
        
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        c.execute(query, params)
        sessions = c.fetchall()
        conn.close()
        
        return jsonify([
            {
                'id': s[0],
                'start_time': s[1],
                'end_time': s[2],
                'duration': s[3],
                'verdict': s[4],
                'suspicion_score': s[5]
            } for s in sessions
        ])
    except Exception as e:
        logger.error(f"Filter error: {e}")
        return jsonify({'error': str(e)}), 500

# ==============================================================================
# ROUTES - System Health
# ==============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """System health check."""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        c = conn.cursor()
        c.execute('SELECT COUNT(*) FROM sessions')
        count = c.fetchone()[0]
        conn.close()
        
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'sessions_stored': count,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500

# ==============================================================================
# Error Handlers
# ==============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    logger.warning(f"404 error: {request.path}")
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    logger.error(f"500 error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

# ==============================================================================
# Initialize
# ==============================================================================

import time

if __name__ == '__main__':
    init_db()
    logger.info("Starting AI Proctoring System Web Server")
    logger.info("Access the dashboard at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
