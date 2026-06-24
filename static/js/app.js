/**
 * AI Proctoring System - Frontend Application
 * Handles real-time monitoring dashboard and user interactions
 */

// ============================================================================
// STATE
// ============================================================================

const state = {
    running: false,
    paused: false,
    sessionId: null,
    startTime: null,
    alerts: [],
    maxAlerts: 10,
};

// ============================================================================
// INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    loadSessions();
    loadConfig();
    startStatusUpdates();
});

// ============================================================================
// SESSION CONTROL
// ============================================================================

async function startSession() {
    try {
        const response = await fetch('/api/session/start', { method: 'POST' });
        const data = await response.json();
        
        if (response.ok) {
            state.running = true;
            state.sessionId = data.session_id;
            state.startTime = new Date(data.start_time);
            
            updateUI();
            addAlert('Session started', 'success');
        } else {
            showError(data.error);
        }
    } catch (error) {
        showError('Failed to start session: ' + error.message);
    }
}

async function stopSession() {
    try {
        const response = await fetch('/api/session/stop', { method: 'POST' });
        const data = await response.json();
        
        if (response.ok) {
            state.running = false;
            state.paused = false;
            state.sessionId = null;
            
            updateUI();
            addAlert(`Session ended - Verdict: ${data.verdict} (Score: ${data.score})`, 'info');
            
            // Reload sessions list
            setTimeout(loadSessions, 500);
        } else {
            showError(data.error);
        }
    } catch (error) {
        showError('Failed to stop session: ' + error.message);
    }
}

async function pauseSession() {
    try {
        const response = await fetch('/api/session/pause', { method: 'POST' });
        const data = await response.json();
        
        if (response.ok) {
            state.paused = data.paused;
            updateUI();
            addAlert(data.paused ? 'Session paused' : 'Session resumed', 'info');
        } else {
            showError('Failed to pause session');
        }
    } catch (error) {
        showError('Failed to pause session: ' + error.message);
    }
}

// ============================================================================
// STATUS UPDATES
// ============================================================================

function startStatusUpdates() {
    setInterval(updateStatus, 1000);
}

async function updateStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        if (data.running) {
            // Update verdict
            const verdictBox = document.getElementById('verdictBox');
            const verdictText = document.getElementById('verdictText');
            const scoreText = document.getElementById('scoreText');
            
            verdictBox.classList.remove('warning', 'suspicious');
            verdictText.textContent = data.state.verdict;
            scoreText.textContent = `Score: ${data.state.suspicion_score.toFixed(1)}`;
            
            if (data.state.verdict === 'WARNING') {
                verdictBox.classList.add('warning');
            } else if (data.state.verdict === 'SUSPICIOUS') {
                verdictBox.classList.add('suspicious');
            }
            
            // Update monitoring values
            updateMonitoringValues(data.state);
            
            // Update UI elements
            document.getElementById('statusText').textContent = state.paused ? 'Paused' : 'Running';
            document.getElementById('duration').textContent = formatDuration(data.duration);
            document.getElementById('frames').textContent = data.frame_count;
        }
    } catch (error) {
        console.error('Status update failed:', error);
    }
}

function updateMonitoringValues(state) {
    document.getElementById('gazeValue').textContent = state.gaze_direction;
    document.getElementById('headValue').textContent = state.head_direction;
    document.getElementById('mobileValue').textContent = 
        state.mobile_detected ? 'DETECTED ⚠️' : 'Not Detected ✓';
    document.getElementById('faceValue').textContent = state.face_count;
    
    // Change color based on detections
    const mobileEl = document.getElementById('mobileValue').parentElement;
    const faceEl = document.getElementById('faceValue').parentElement;
    
    mobileEl.style.color = state.mobile_detected ? 'var(--danger-color)' : 'var(--success-color)';
    faceEl.style.color = state.face_count === 1 ? 'var(--success-color)' : 'var(--warning-color)';
}

function updateUI() {
    const startBtn = document.getElementById('startBtn');
    const pauseBtn = document.getElementById('pauseBtn');
    const stopBtn = document.getElementById('stopBtn');
    const statusLight = document.querySelector('.status-light');
    
    if (state.running) {
        startBtn.disabled = true;
        pauseBtn.disabled = false;
        stopBtn.disabled = false;
        statusLight.classList.add('active');
        document.getElementById('sessionId').textContent = state.sessionId;
    } else {
        startBtn.disabled = false;
        pauseBtn.disabled = true;
        stopBtn.disabled = true;
        statusLight.classList.remove('active', 'warning');
        document.getElementById('sessionId').textContent = '-';
        document.getElementById('duration').textContent = '00:00';
        document.getElementById('frames').textContent = '0';
    }
}

// ============================================================================
// TABS
// ============================================================================

function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName + 'Tab').classList.add('active');
    
    // Add active to clicked button
    event.target.classList.add('active');
    
    // Load content if needed
    if (tabName === 'history') {
        loadSessions();
    } else if (tabName === 'config') {
        loadConfig();
    }
}

// ============================================================================
// HISTORY & SESSIONS
// ============================================================================

async function loadSessions() {
    try {
        const response = await fetch('/api/sessions');
        const sessions = await response.json();
        
        const listEl = document.getElementById('sessionsList');
        
        if (sessions.length === 0) {
            listEl.innerHTML = '<p class="no-alerts">No sessions yet</p>';
            return;
        }
        
        listEl.innerHTML = sessions.map(session => `
            <div class="session-item" onclick="showSessionDetails('${session.id}')">
                <div class="session-header">
                    <span class="session-id">${session.id}</span>
                    <span class="session-verdict ${session.verdict}">${session.verdict}</span>
                </div>
                <div class="session-details">
                    <div><strong>Start:</strong> ${new Date(session.start_time).toLocaleString()}</div>
                    <div><strong>Duration:</strong> ${formatDuration(session.duration)}</div>
                    <div><strong>Score:</strong> ${session.suspicion_score.toFixed(1)}</div>
                    <div><strong>Status:</strong> Completed</div>
                </div>
            </div>
        `).join('');
    } catch (error) {
        console.error('Failed to load sessions:', error);
    }
}

function showSessionDetails(sessionId) {
    alert('Session Details: ' + sessionId + '\n(Detailed view coming soon)');
}

// ============================================================================
// CONFIGURATION
// ============================================================================

async function loadConfig() {
    try {
        const response = await fetch('/api/config');
        const config = await response.json();
        
        const configEl = document.getElementById('configContent');
        
        const html = `
            <div class="config-item">
                <div class="config-label">Calibration Time</div>
                <div class="config-value">${config.calibration_time}s</div>
            </div>
            <div class="config-item">
                <div class="config-label">Warning Threshold</div>
                <div class="config-value">${config.warning_threshold}</div>
            </div>
            <div class="config-item">
                <div class="config-label">Suspicious Threshold</div>
                <div class="config-value">${config.suspicious_threshold}</div>
            </div>
            <div class="config-item">
                <div class="config-label">Look Down Score</div>
                <div class="config-value">+${config.scores.look_down}</div>
            </div>
            <div class="config-item">
                <div class="config-label">Head Down Score</div>
                <div class="config-value">+${config.scores.head_down}</div>
            </div>
            <div class="config-item">
                <div class="config-label">Mobile Detection Score</div>
                <div class="config-value">+${config.scores.mobile_detected}</div>
            </div>
            <div class="config-item">
                <div class="config-label">No Face Score</div>
                <div class="config-value">+${config.scores.no_face}</div>
            </div>
            <div class="config-item">
                <div class="config-label">Multiple Faces Score</div>
                <div class="config-value">+${config.scores.multiple_faces}</div>
            </div>
        `;
        
        configEl.innerHTML = html;
    } catch (error) {
        console.error('Failed to load config:', error);
    }
}

// ============================================================================
// ALERTS
// ============================================================================

function addAlert(message, type = 'warning') {
    const alertsList = document.getElementById('alertsList');
    
    if (alertsList.querySelector('.no-alerts')) {
        alertsList.innerHTML = '';
    }
    
    const alertEl = document.createElement('div');
    alertEl.className = `alert-item ${type === 'error' || type === 'danger' ? 'danger' : ''}`;
    alertEl.textContent = `[${new Date().toLocaleTimeString()}] ${message}`;
    
    alertsList.insertBefore(alertEl, alertsList.firstChild);
    
    // Keep only last N alerts
    while (alertsList.children.length > state.maxAlerts) {
        alertsList.removeChild(alertsList.lastChild);
    }
}

function showError(message) {
    addAlert(message, 'error');
    console.error(message);
}

// ============================================================================
// UTILITIES
// ============================================================================

function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

// ============================================================================
// ADVANCED ANALYTICS
// ============================================================================

async function loadAnalytics() {
    try {
        const response = await fetch('/api/analytics/summary');
        const data = await response.json();
        
        document.getElementById('totalSessions').textContent = data.total_sessions;
        document.getElementById('normalSessions').textContent = data.verdicts.NORMAL;
        document.getElementById('warningSessions').textContent = data.verdicts.WARNING;
        document.getElementById('suspiciousSessions').textContent = data.verdicts.SUSPICIOUS;
        document.getElementById('avgScore').textContent = data.average_score.toFixed(1);
        document.getElementById('totalTime').textContent = (data.total_monitoring_time / 3600).toFixed(1);
    } catch (error) {
        console.error('Failed to load analytics:', error);
    }
}

// ============================================================================
// EXPORT FUNCTIONS
// ============================================================================

async function exportCSV() {
    try {
        window.location.href = '/api/export/csv';
        addAlert('CSV export started', 'success');
    } catch (error) {
        showError('CSV export failed: ' + error.message);
    }
}

async function exportJSON() {
    try {
        window.location.href = '/api/export/json';
        addAlert('JSON export started', 'success');
    } catch (error) {
        showError('JSON export failed: ' + error.message);
    }
}

async function exportSessionReport() {
    const sessionSelect = document.getElementById('sessionSelect');
    const sessionId = sessionSelect.value;
    
    if (!sessionId) {
        showError('Please select a session');
        return;
    }
    
    try {
        window.location.href = `/api/export/report/${sessionId}`;
        addAlert('Report exported successfully', 'success');
    } catch (error) {
        showError('Report export failed: ' + error.message);
    }
}

async function showStatistics() {
    try {
        const response = await fetch('/api/analytics/summary');
        const data = await response.json();
        
        const stats = `
            <div class="statistics-content">
                <h3>System Statistics</h3>
                <table class="stats-table">
                    <tr>
                        <td class="stat-name">Total Sessions:</td>
                        <td class="stat-value">${data.total_sessions}</td>
                    </tr>
                    <tr>
                        <td class="stat-name">Normal Sessions:</td>
                        <td class="stat-value" style="color: var(--success-color);">${data.verdicts.NORMAL}</td>
                    </tr>
                    <tr>
                        <td class="stat-name">Warning Sessions:</td>
                        <td class="stat-value" style="color: var(--warning-color);">${data.verdicts.WARNING}</td>
                    </tr>
                    <tr>
                        <td class="stat-name">Suspicious Sessions:</td>
                        <td class="stat-value" style="color: var(--danger-color);">${data.verdicts.SUSPICIOUS}</td>
                    </tr>
                    <tr>
                        <td class="stat-name">Average Score:</td>
                        <td class="stat-value">${data.average_score.toFixed(2)}</td>
                    </tr>
                    <tr>
                        <td class="stat-name">Total Monitoring Time:</td>
                        <td class="stat-value">${formatDuration(data.total_monitoring_time)}</td>
                    </tr>
                </table>
            </div>
        `;
        
        document.getElementById('statisticsPanel').innerHTML = stats;
        document.getElementById('statisticsPanel').style.display = 'block';
    } catch (error) {
        showError('Failed to load statistics: ' + error.message);
    }
}

// ============================================================================
// FILTERING
// ============================================================================

async function applyFilters() {
    try {
        const filters = {
            verdict: document.getElementById('verdictFilter').value || null,
            min_score: document.getElementById('minScoreFilter').value || null,
            max_score: document.getElementById('maxScoreFilter').value || null
        };
        
        const response = await fetch('/api/sessions/filter', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(filters)
        });
        
        const sessions = await response.json();
        
        // Display filtered results
        const listEl = document.getElementById('sessionsList');
        if (sessions.length === 0) {
            listEl.innerHTML = '<p class="no-alerts">No sessions match filters</p>';
            return;
        }
        
        listEl.innerHTML = sessions.map(session => `
            <div class="session-item" onclick="showSessionDetails('${session.id}')">
                <div class="session-header">
                    <span class="session-id">${session.id}</span>
                    <span class="session-verdict ${session.verdict}">${session.verdict}</span>
                </div>
                <div class="session-details">
                    <div><strong>Start:</strong> ${new Date(session.start_time).toLocaleString()}</div>
                    <div><strong>Duration:</strong> ${formatDuration(session.duration)}</div>
                    <div><strong>Score:</strong> ${session.suspicion_score.toFixed(1)}</div>
                </div>
            </div>
        `).join('');
        
        addAlert(`Found ${sessions.length} matching sessions`, 'success');
    } catch (error) {
        showError('Filtering failed: ' + error.message);
    }
}

function clearFilters() {
    document.getElementById('verdictFilter').value = '';
    document.getElementById('minScoreFilter').value = '';
    document.getElementById('maxScoreFilter').value = '';
    loadSessions();
    addAlert('Filters cleared', 'info');
}

// ============================================================================
// SESSION COMPARISON (NEW)
// ============================================================================

async function compareSessions() {
    const sessionSelect = document.getElementById('sessionSelect');
    if (sessionSelect.value) {
        const report = await generateDetailedReport(sessionSelect.value);
        alert('Session Report:\n' + report);
    }
}

async function generateDetailedReport(sessionId) {
    try {
        const response = await fetch(`/api/sessions/${sessionId}`);
        const data = await response.json();
        
        const session = data.session;
        const events = data.events;
        
        let report = `
SESSION REPORT
==============
ID: ${session.id}
Duration: ${formatDuration(session.duration)}
Verdict: ${session.verdict}
Score: ${session.suspicion_score.toFixed(2)}

EVENTS (${events.length})
--------
`;
        
        events.forEach((event, idx) => {
            report += `${idx + 1}. [${event.event_type}] ${event.description}\n`;
        });
        
        return report;
    } catch (error) {
        console.error('Report generation failed:', error);
        return 'Failed to generate report';
    }
}

// ============================================================================
// ENHANCED SESSION LOADING
// ============================================================================

async function loadSessionsForSelect() {
    try {
        const response = await fetch('/api/sessions');
        const sessions = await response.json();
        
        const select = document.getElementById('sessionSelect');
        select.innerHTML = '<option value="">Select a session...</option>';
        
        sessions.forEach(session => {
            const option = document.createElement('option');
            option.value = session.id;
            option.textContent = `${session.id} - ${session.verdict} (${session.suspicion_score.toFixed(1)})`;
            select.appendChild(option);
        });
        
        // Enable export button when session selected
        select.onchange = () => {
            document.getElementById('exportReportBtn').disabled = !select.value;
        };
    } catch (error) {
        console.error('Failed to load sessions for select:', error);
    }
}

// ============================================================================
// ENHANCED TABS
// ============================================================================

function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active from all buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Show selected tab
    const tabElement = document.getElementById(tabName + 'Tab');
    if (tabElement) {
        tabElement.classList.add('active');
    }
    
    // Add active to clicked button
    event.target.classList.add('active');
    
    // Load content if needed
    if (tabName === 'history') {
        loadSessions();
    } else if (tabName === 'analytics') {
        loadAnalytics();
    } else if (tabName === 'export') {
        loadSessionsForSelect();
    } else if (tabName === 'config') {
        loadConfig();
    }
}

// ============================================================================
// SYSTEM HEALTH CHECK
// ============================================================================

async function checkSystemHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        if (data.status === 'healthy') {
            console.log('✓ System healthy');
            return true;
        } else {
            console.warn('⚠ System issue detected');
            return false;
        }
    } catch (error) {
        console.error('Health check failed:', error);
        return false;
    }
}

// ============================================================================
// ENHANCED INITIALIZATION
// ============================================================================

document.addEventListener('DOMContentLoaded', () => {
    loadSessions();
    loadConfig();
    startStatusUpdates();
    checkSystemHealth();
    
    // Periodic health check
    setInterval(checkSystemHealth, 30000);
});
