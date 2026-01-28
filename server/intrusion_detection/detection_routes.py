from flask import Blueprint, request, jsonify, send_file, send_from_directory
import cv2
import numpy as np
import base64
import os
from datetime import datetime
import time
from werkzeug.utils import secure_filename
from login.auth_middleware import authenticateToken
from database.db_manager import DatabaseManager

detection_bp = Blueprint('detection_bp', __name__)

# Store first frame per ROI
firstFrame_dict = {}

# Alarm & Intrusion Tracking
alarm_playing = False
alarm_start_time = None
person_in_restricted_area = False
continuous_intrusion_count = 0
INTRUSION_THRESHOLD = 3

# Recording Tracking
is_recording = False
recording_start_time = None
current_intrusion_id = None

# Video Save Folder
UPLOAD_FOLDER = 'static/intrusion_videos'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

intrusion_history = []


@detection_bp.route("/")
def home():
    return jsonify({"message": "Intrusion Detection API is running"})


@detection_bp.route('/alarm')
def get_alarm():
    return send_file('static/alarm.mp3', as_attachment=False)


@detection_bp.route("/detect", methods=["POST"])
@authenticateToken
def detect(current_user):  # ✅ current_user parameter add karein
    global firstFrame_dict, alarm_playing, alarm_start_time
    global person_in_restricted_area, continuous_intrusion_count
    global is_recording, recording_start_time, current_intrusion_id

    data = request.json["image"]
    img_bytes = base64.b64decode(data.split(",")[1])
    np_arr = np.frombuffer(img_bytes, np.uint8)

    if np_arr.size == 0:
        return jsonify({
            "intruder": False,
            "alarm": alarm_playing,
            "recording": is_recording
        })

    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify({
            "intruder": False,
            "alarm": alarm_playing,
            "recording": is_recording
        })

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (21, 21), 0)

    key = "roi"
    reset_frame = request.json.get("reset_frame", False)

    # Reset frame if needed
    if reset_frame or key not in firstFrame_dict or firstFrame_dict[key].shape != gray.shape:
        firstFrame_dict[key] = gray.copy()
        continuous_intrusion_count = 0
        person_in_restricted_area = False
        is_recording = False

        return jsonify({
            "intruder": False,
            "alarm": alarm_playing,
            "recording": is_recording,
            "frame_reset": True
        })

    frameDelta = cv2.absdiff(firstFrame_dict[key], gray)
    thresh = cv2.threshold(frameDelta, 25, 255, cv2.THRESH_BINARY)[1]
    thresh = cv2.dilate(thresh, None, iterations=2)

    contours, _ = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    intrusion = any(cv2.contourArea(c) > 500 for c in contours)

    if intrusion:
        continuous_intrusion_count += 1

        if continuous_intrusion_count >= INTRUSION_THRESHOLD and not person_in_restricted_area:
            person_in_restricted_area = True
            alarm_playing = True
            alarm_start_time = time.time()

            # Start recording
            is_recording = True
            recording_start_time = time.time()
            current_intrusion_id = f"intrusion_{int(time.time())}"

    else:
        continuous_intrusion_count = max(0, continuous_intrusion_count - 1)

        if continuous_intrusion_count == 0 and person_in_restricted_area:
            person_in_restricted_area = False
            alarm_playing = False

            is_recording = False
            recording_start_time = None
            current_intrusion_id = None

    return jsonify({
        "intruder": person_in_restricted_area,
        "alarm": alarm_playing,
        "recording": is_recording,
        "alarm_url": "/api/intrusion/alarm" if alarm_playing else None,
        "person_present": person_in_restricted_area,
        "continuous_count": continuous_intrusion_count
    })


@detection_bp.route("/reset_frame", methods=["POST"])
@authenticateToken
def reset_frame(current_user):  # ✅ current_user parameter add karein
    global firstFrame_dict, alarm_playing
    global person_in_restricted_area, continuous_intrusion_count
    global is_recording, recording_start_time, current_intrusion_id

    key = "roi"
    firstFrame_dict.pop(key, None)

    alarm_playing = False
    person_in_restricted_area = False
    continuous_intrusion_count = 0

    is_recording = False
    recording_start_time = None
    current_intrusion_id = None

    return jsonify({"status": "frame_reset"})


@detection_bp.route("/alarm/stop", methods=["POST"])
@authenticateToken
def stop_alarm(current_user):  # ✅ current_user parameter add karein
    global alarm_playing, alarm_start_time
    global person_in_restricted_area, continuous_intrusion_count
    global is_recording, recording_start_time, current_intrusion_id

    alarm_playing = False
    alarm_start_time = None
    person_in_restricted_area = False
    continuous_intrusion_count = 0

    is_recording = False
    recording_start_time = None
    current_intrusion_id = None

    return jsonify({"status": "alarm_stopped"})


@detection_bp.route("/status")
def get_status():
    return jsonify({
        "alarm_playing": alarm_playing,
        "person_in_restricted_area": person_in_restricted_area,
        "continuous_intrusion_count": continuous_intrusion_count,
        "recording": is_recording
    })


@detection_bp.route("/save-video", methods=["POST"])
@authenticateToken
def save_intrusion_video(current_user):
    global intrusion_history

    if 'video' not in request.files:
        return jsonify({"error": "No video file"}), 400

    file = request.files['video']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    ext = file.filename.rsplit('.', 1)[-1] if '.' in file.filename else 'webm'
    original_name = f"INTRUSION_{timestamp}.{ext}"
    filename = secure_filename(original_name)

    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # Save to DB WITH CURRENT USER'S ID
    try:
        db = DatabaseManager()
        connection = db.get_connection()
        if connection:
            cursor = connection.cursor()
            db_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S.000000")
            
            # ✅ CURRENT USER ID SAVE KAREIN
            cursor.execute(
                "INSERT INTO intrusions (safe_filename, timestamp, user_id) VALUES (%s, %s, %s)",
                (filename, db_timestamp, current_user["user_id"])
            )
            connection.commit()
            cursor.close()
            connection.close()
            print(f"Video saved by user: {current_user['username']} (ID: {current_user['user_id']})")
    except Exception as e:
        print(f"Database save error: {e}")

    video_entry = {
        "id": len(intrusion_history) + 1,
        "filename": original_name,
        "safe_filename": filename,
        "url": f"/static/intrusion_videos/{filename}",
        "full_url": f"http://localhost:5000/static/intrusion_videos/{filename}",
        "timestamp": datetime.now().isoformat(),
        "date": datetime.now().strftime("%b %d, %Y"),
        "time": datetime.now().strftime("%I:%M %p"),
        "recorded_by": current_user["username"],
        "user_id": current_user["user_id"]
    }

    intrusion_history.append(video_entry)

    return jsonify({"status": "saved", "video": video_entry})

@detection_bp.route("/history", methods=["GET"])
@authenticateToken
def get_intrusion_history(current_user):
    try:
        # Database connection
        db = DatabaseManager()
        connection = db.get_connection()
        if not connection:
            return jsonify({"error": "Database connection failed"}), 500

        cursor = connection.cursor(dictionary=True)
        
        # ✅ ONLY GET CURRENT USER'S RECORDS
        cursor.execute("""
            SELECT i.*, u.username, u.email 
            FROM intrusions i 
            LEFT JOIN users u ON i.user_id = u.id 
            WHERE i.user_id = %s
            ORDER BY i.timestamp DESC
        """, (current_user["user_id"],))
        
        records = cursor.fetchall()
        cursor.close()
        connection.close()

        # Format data properly with user info
        sorted_history = []
        for record in records:
            entry = {
                "id": record['id'],
                "filename": record['safe_filename'],
                "safe_filename": record['safe_filename'],
                "url": f"/static/intrusion_videos/{record['safe_filename']}",
                "full_url": f"http://localhost:5000/static/intrusion_videos/{record['safe_filename']}",
                "timestamp": record['timestamp'],
                "date": datetime.strptime(record['timestamp'], "%Y-%m-%dT%H:%M:%S.%f").strftime("%b %d, %Y"),
                "time": datetime.strptime(record['timestamp'], "%Y-%m-%dT%H:%M:%S.%f").strftime("%I:%M %p"),
                "recorded_by": record['username'] or current_user['username'],
                "user_id": record['user_id'],
                "user_email": record.get('email', '')
            }
            sorted_history.append(entry)

        return jsonify({
            "success": True,
            "data": sorted_history,
            "message": f"Found {len(sorted_history)} records for user {current_user['username']}"
        })

    except Exception as e:
        print(f"Database error: {e}")
        return jsonify({
            "success": False, 
            "message": str(e)
        }), 500
    
@detection_bp.route("/recording-status")
def get_recording_status():
    return jsonify({
        "is_recording": is_recording,
        "recording_start_time": recording_start_time,
        "current_intrusion_id": current_intrusion_id
    })


@detection_bp.route("/download/<filename>")
@authenticateToken
def download_video(current_user, filename):  # ✅ current_user parameter add karein
    try:
        safe_filename = secure_filename(filename)
        filepath = os.path.join(UPLOAD_FOLDER, safe_filename)

        if not os.path.exists(filepath):
            return jsonify({"error": "File not found"}), 404

        return send_from_directory(
            UPLOAD_FOLDER,
            safe_filename,
            as_attachment=True,
            download_name=safe_filename
        )

    except Exception as e:
        print(f"Download error: {e}")
        return jsonify({"error": "Download failed"}), 500