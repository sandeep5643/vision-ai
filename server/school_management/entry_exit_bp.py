# server/api/entry_exit_bp.py
from flask import Blueprint, request, jsonify, Response
import cv2
import uuid
import time
import logging
from datetime import datetime, date
import mysql.connector
import base64
import face_recognition
import numpy as np
import pickle
import os

entry_exit_bp = Blueprint('entry_exit_bp', __name__)
logger = logging.getLogger(__name__)

# Global in-memory storage
ee_cameras = {}        # metadata only
ee_captures = {}       # VideoCapture objects
ee_last_detection = {}  # prevent duplicates: {f"{enrollment}_{type}_{date}": timestamp}

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Function to load user-specific model
def load_face_model(user_id):
    """Load user-specific or fallback to global face encodings model"""
    user_model_path = os.path.join(BASE_DIR, '..', 'school_management', f'face_encodings_user_{user_id}.pickle')
    
    if os.path.exists(user_model_path):
        model_path = user_model_path
        logger.info(f"Loading USER-SPECIFIC model: {user_model_path}")
    else:
        model_path = os.path.join(BASE_DIR, '..', 'school_management', 'face_encodings.pickle')
        logger.warning(f"User model not found, using GLOBAL model: {model_path}")
    
    if not os.path.exists(model_path):
        logger.error(f"Face model not found: {model_path}")
        return [], []
    
    try:
        with open(model_path, 'rb') as f:
            data = pickle.load(f)
        encodings = data.get("enc", [])
        enrollments = data.get("enrollments", [])
        logger.info(f"Loaded {len(encodings)} encodings for user {user_id}")
        return encodings, enrollments
    except Exception as e:
        logger.error(f"Error loading model for user {user_id}: {e}")
        return [], []

def recognize_faces(frame, user_id):
    """Recognize all faces in frame using user-specific model"""
    encodings, enrollments = load_face_model(user_id)
    if not encodings:
        return []
    
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Better detection for distant/small faces
    face_locations = face_recognition.face_locations(rgb_frame, number_of_times_to_upsample=1, model="hog")
    face_encodings_list = face_recognition.face_encodings(rgb_frame, face_locations)

    results = []
    for encoding in face_encodings_list:
        matches = face_recognition.compare_faces(encodings, encoding, tolerance=0.55)
        face_distances = face_recognition.face_distance(encodings, encoding)
        
        if True in matches:
            best_idx = np.argmin(face_distances)
            if face_distances[best_idx] < 0.55:
                enrollment = enrollments[best_idx]
                confidence = round((1 - face_distances[best_idx]) * 100, 2)
                results.append({"enrollment": enrollment, "confidence": confidence})
    
    return results

# ==================== FRAME GENERATOR WITH FACE DETECTION ====================
def generate_ee_frames(camera_uuid):
    if camera_uuid not in ee_cameras or not ee_cameras[camera_uuid].get('streaming', False):
        while True:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "ENTRY/EXIT CAMERA OFFLINE", (100, 240),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
            ret, buf = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buf.tobytes() + b'\r\n')
            time.sleep(1)

    cap = ee_captures.get(camera_uuid)
    metadata = ee_cameras[camera_uuid]
    user_id = metadata['user_id']
    cam_type = metadata['camera_type']  # 'entry' or 'exit'
    cam_name = metadata['name']
    db_camera_id = metadata.get('db_id')

    recognition_interval = 4  # seconds
    last_recognition = 0

    while metadata.get('streaming', False):
        success, frame = cap.read()
        if not success:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, "RECONNECTING...", (180, 240),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        else:
            frame = cv2.resize(frame, (640, 480))

        current_time = time.time()
        overlay_text = []

        # Run recognition every few seconds
        if current_time - last_recognition > recognition_interval:
            matches = recognize_faces(frame, user_id)  # ← user_id pass kiya
            now = datetime.now()
            today = now.date()

            for match in matches:
                enrollment = match['enrollment']
                confidence = match['confidence']

                # Duplicate prevention
                key = f"{enrollment}_{cam_type}_{today}"
                if key in ee_last_detection:
                    continue

                try:
                    conn = mysql.connector.connect(
                        host="localhost", user="root", password="mysan#$@890",
                        database="vision ai", port=3306
                    )
                    cur = conn.cursor(dictionary=True)

                    # Get student details
                    cur.execute("""
                        SELECT id, name, class_name, section, roll 
                        FROM students 
                        WHERE enrollment=%s AND user_id=%s AND is_active=1
                    """, (enrollment, user_id))
                    student = cur.fetchone()

                    if student:
                        if cam_type == 'entry':
                            action = "ENTRY"
                            symbol = "✅"  # Green tick
                            color = (0, 255, 0)
                            cur.execute("""
                                INSERT INTO entry_exit_logs 
                                (student_id, student_name, enrollment, class_name, section, roll_no,
                                entry_time, date, user_id, entry_camera_id, status)
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'present')
                                ON DUPLICATE KEY UPDATE
                                    entry_time=%s, exit_time=NULL, status='present', roll_no=%s,
                                    time_spent_minutes=0, updated_at=NOW()
                            """, (
                                student['id'], student['name'], enrollment,
                                student['class_name'], student['section'], student['roll'],
                                now, today, user_id, db_camera_id,
                                now, student['roll']
                            ))
                        else:  # exit
                            action = "EXIT"
                            symbol = "❌"  # Red cross
                            color = (0, 0, 255)
                            cur.execute("""
                                UPDATE entry_exit_logs 
                                SET exit_time=%s, status='left',
                                    time_spent_minutes=TIMESTAMPDIFF(MINUTE, entry_time, %s),
                                    updated_at=NOW()
                                WHERE student_id=%s AND date=%s AND user_id=%s AND status='present'
                            """, (now, now, student['id'], today, user_id))

                        conn.commit()
                        ee_last_detection[key] = now

                        overlay_text.append(f"{symbol} {student['name']} → {action} ({confidence}%)")
                        logger.info(f"[{cam_type.upper()}] {student['name']} ({enrollment}) - {confidence}%")

                    cur.close()
                    conn.close()
                except Exception as e:
                    logger.error(f"DB Error for {enrollment}: {e}")

            last_recognition = current_time

        # Overlay on video feed
        cv2.putText(frame, f"{cam_type.upper()} CAMERA: {cam_name}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        y = 70
        for text in overlay_text[-3:]:
            text_color = (0, 255, 0) if "✅" in text else (0, 0, 255)
            cv2.putText(frame, text, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.9, text_color, 3)
            y += 40

        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if ret:
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

        time.sleep(0.01)

# ==================== ROUTES ====================
@entry_exit_bp.route("/cameras/add", methods=["POST"])
def add_ee_camera():
    data = request.get_json()
    rtsp_url = data.get('rtsp_url', '').strip()
    name = data.get('name', '').strip()
    user_id = data.get('user_id')
    camera_type = data.get('camera_type')

    if not all([rtsp_url, name, user_id, camera_type in ['entry', 'exit']]):
        return jsonify({"success": False, "message": "Invalid data"}), 400

    uuid_str = str(uuid.uuid4())
    full_name = f"{name}_{uuid_str[:8]}"

    cap = cv2.VideoCapture(rtsp_url)
    success, _ = cap.read()
    if not success:
        cap.release()
        return jsonify({"success": False, "message": "Cannot connect to RTSP"}), 400

    try:
        conn = mysql.connector.connect(host="localhost", user="root", password="mysan#$@890", database="vision ai")
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO entry_exit_cameras 
            (user_id, camera_name, camera_url, uuid, camera_type)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, full_name, rtsp_url, uuid_str, camera_type))
        db_id = cur.lastrowid
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        cap.release()
        return jsonify({"success": False, "message": str(e)}), 500

    ee_cameras[uuid_str] = {
        'uuid': uuid_str, 'name': full_name, 'camera_type': camera_type,
        'user_id': user_id, 'streaming': True, 'db_id': db_id
    }
    ee_captures[uuid_str] = cap

    logger.info(f"Added {camera_type} camera: {full_name}")
    return jsonify({"success": True, "camera_id": uuid_str, "camera_name": full_name})

@entry_exit_bp.route("/cameras", methods=["GET"])
def get_ee_cameras():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400

    cams = [v for v in ee_cameras.values() if str(v['user_id']) == str(user_id)]
    return jsonify({"success": True, "cameras": cams, "total": len(cams)})

@entry_exit_bp.route("/video_feed/<uuid>", methods=["GET"])
def ee_video_feed(uuid):
    if uuid not in ee_cameras:
        return "Not Found", 404
    return Response(generate_ee_frames(uuid), mimetype='multipart/x-mixed-replace; boundary=frame')

@entry_exit_bp.route("/cameras/<uuid>", methods=["DELETE"])
def delete_ee_camera(uuid):
    if uuid in ee_cameras:
        ee_cameras[uuid]['streaming'] = False
        if uuid in ee_captures:
            ee_captures[uuid].release()
            del ee_captures[uuid]
        del ee_cameras[uuid]
    return jsonify({"success": True})

@entry_exit_bp.route("/logs", methods=["GET"])
def get_logs():
    user_id = request.args.get('user_id')
    date_str = request.args.get('date')
    
    if not user_id or not date_str:
        return jsonify({"success": False, "message": "user_id and date required"}), 400

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mysan#$@890",
            database="vision ai",
            port=3306
        )
        cur = conn.cursor(dictionary=True)
        
        query = """
            SELECT 
                el.student_name,
                el.enrollment,
                el.class_name,
                el.section,
                s.roll AS roll_no,
                DATE_FORMAT(el.entry_time, %s) AS entry_time,
                DATE_FORMAT(el.exit_time, %s) AS exit_time,
                el.time_spent_minutes,
                COALESCE(el.status, 'present') AS status
            FROM entry_exit_logs el
            LEFT JOIN students s ON el.student_id = s.id AND s.is_active = 1
            WHERE el.date = %s AND el.user_id = %s
            ORDER BY el.entry_time DESC
        """
        
        time_format = '%H:%i:%s'
        
        cur.execute(query, (time_format, time_format, date_str, user_id))
        
        logs = cur.fetchall()
        
        for log in logs:
            if log['time_spent_minutes'] is not None and float(log['time_spent_minutes']) > 0:
                log['time_spent'] = f"{float(log['time_spent_minutes']):.1f} min"
            else:
                log['time_spent'] = '-'
            
            log['exit_time'] = log['exit_time'] or '-'
            log['roll_no'] = log['roll_no'] or '-'
            log['student_name'] = log['student_name'] or 'Unknown'
            log['enrollment'] = log['enrollment'] or '-'

        cur.close()
        conn.close()

        return jsonify({
            "success": True,
            "logs": logs,
            "count": len(logs)
        })
        
    except Exception as e:
        logger.error(f"Entry/Exit logs error: {str(e)}")
        return jsonify({"success": False, "message": "Database error"}), 500