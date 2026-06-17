"""
Report generator module.

Generates a comprehensive proctoring report with statistics when the program exits.
"""

import os
from datetime import datetime
from typing import Dict


def generate_report(system_state: Dict, duration_string: str, output_file: str = "report.txt"):
    """
    Generate a comprehensive proctoring report based on system state.
    
    Creates a formatted report file containing all metrics collected during
    the proctoring session.
    
    Args:
        system_state (Dict): System state dictionary containing all counters and metrics.
        duration_string (str): Duration string in "MM:SS" format.
        output_file (str): Output filename for the report (default: "report.txt").
    """
    report_content = f"""
================================================================================
                         AI PROCTORING REPORT
                    Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
================================================================================

SESSION DURATION:           {duration_string} minutes

================================================================================
                             VIOLATION SUMMARY
================================================================================

Eye Movement Violations:    {system_state['eye_events']}
Head Movement Violations:   {system_state['head_events']}
Mobile Phone Detections:    {system_state['mobile_events']}
No Face Detected Events:    {system_state['no_face_events']}
Multiple Face Detected:     {system_state['multiple_face_events']}

================================================================================
                            SUSPICION ANALYSIS
================================================================================

Final Suspicion Score:      {system_state['suspicion_score']}
Final Verdict:              {system_state['verdict']}

Score Breakdown:
  - NORMAL    (Score < 5):        Green status ✓
  - WARNING   (5 ≤ Score < 15):   Yellow status ⚠
  - SUSPICIOUS (Score ≥ 15):     Red status ✗

================================================================================
                             RECOMMENDATIONS
================================================================================

"""
    
    # Add recommendations based on verdict
    if system_state['verdict'] == "NORMAL":
        report_content += "[OK] Proctoring session shows normal behavior.\n"
        report_content += "No suspicious activity detected.\n"
    elif system_state['verdict'] == "WARNING":
        report_content += "[WARNING] Proctoring session shows warning signs.\n"
        report_content += "Review the following violations:\n"
        if system_state['eye_events'] > 0:
            report_content += f"  - Eye movement violations: {system_state['eye_events']}\n"
        if system_state['head_events'] > 0:
            report_content += f"  - Head movement violations: {system_state['head_events']}\n"
        if system_state['mobile_events'] > 0:
            report_content += f"  - Mobile devices detected: {system_state['mobile_events']}\n"
        if system_state['no_face_events'] > 0:
            report_content += f"  - No face detected: {system_state['no_face_events']} times\n"
        if system_state['multiple_face_events'] > 0:
            report_content += f"  - Multiple faces detected: {system_state['multiple_face_events']} times\n"
    else:  # SUSPICIOUS
        report_content += "[ERROR] Proctoring session shows SUSPICIOUS behavior!\n"
        report_content += "Immediate review recommended.\n"
        report_content += "Violations detected:\n"
        if system_state['eye_events'] > 0:
            report_content += f"  - Eye movement violations: {system_state['eye_events']}\n"
        if system_state['head_events'] > 0:
            report_content += f"  - Head movement violations: {system_state['head_events']}\n"
        if system_state['mobile_events'] > 0:
            report_content += f"  - Mobile devices detected: {system_state['mobile_events']}\n"
        if system_state['no_face_events'] > 0:
            report_content += f"  - No face detected: {system_state['no_face_events']} times\n"
        if system_state['multiple_face_events'] > 0:
            report_content += f"  - Multiple faces detected: {system_state['multiple_face_events']} times\n"
    
    report_content += """
================================================================================
                            END OF REPORT
================================================================================
"""
    
    # Write report to file with UTF-8 encoding for Windows compatibility
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report_content)
        print(f"\n[OK] Report generated successfully: {output_file}")
    except IOError as e:
        print(f"\n[ERROR] Error generating report: {e}")
    
    # Also print to console
    print(report_content)
