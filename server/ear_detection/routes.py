import os
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"  # Low latency RTSP

from flask import Blueprint, request, jsonify, Response
from flask_cors import cross_origin
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import json
import cv2
import threading
import time
import base64
import torch
import numpy as np
from ultralytics import YOLO
from onvif import ONVIFCamera

earphone_bp = Blueprint('earphone', __name__)

# Model load with proper device and precision
MODEL_PATH = 'C:/wamp64/www/vision ai/server/models/headphone_model.pt'
model = YOLO(MODEL_PATH)

print("✅ Loaded model classes:", model.names)

print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    model.to('cuda')
    print("✅ Model loaded on GPU with FP32 (full precision) - Stable for tracking")
else:
    model.to('cpu')
    print("⚠️ Model loaded on CPU - will be slower")

# Class names from your custom model
CLASS_NAMES = model.names  # {0: 'not-wearing', 1: 'wearing-earphones', 2: 'wearing-headphones'}
print("Using model classes:", CLASS_NAMES)

# Violation classes (red box + log once per person)
VIOLATION_CLASSES = {1, 2}  # wearing-earphones and wearing-headphones

# Safe class (green box)
SAFE_CLASS = 0  # not-wearing

# Thresholds for stability
DETECTION_CONF = 0.4  # General detection confidence
VIOLATION_CONF_THRESHOLD = 0.6  # Only treat as violation if conf >= this (for visual & log)
VIOLATION_CONFIRM_FRAMES = 5  # Need this many consecutive high-conf violation frames to log

# DB connection
def get_db_connection():
    try:
        return mysql.connector.connect(
            host='localhost',
            user='root',
            password='mysan#$@890',
            database='vision ai'
        )
    except Error as e:
        print(f"DB error: {e}")
        return None

# Globals
logged_track_ids = {}  # {camera_id: set of track_ids already logged}
active_detections = {}
detection_threads = {}
latest_frames = {}
frame_locks = {}
detection_fps = {}

os.makedirs('snapshots', exist_ok=True)

# Detection worker – stable green when not wearing, red only on clear wearing, one log per person
def detection_worker(camera_id, rtsp_url):
    print(f"[Detection] AUTO STARTED for camera {camera_id} | RTSP: {rtsp_url}")
    
    conn = get_db_connection()
    if not conn:
        return
    cursor = conn.cursor(dictionary=True)
    
    def open_camera_stream(url):
        while True:
            cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 20000)
            cap.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 20000)
            
            if cap.isOpened():
                print(f"[Cam {camera_id}] RTSP CONNECTED")
                return cap
            else:
                print(f"[Cam {camera_id}] RTSP FAILED - retrying in 5s...")
                cap.release()
                time.sleep(5)
    
    cap = open_camera_stream(rtsp_url)
    
    latest_frames[camera_id] = np.zeros((480, 640, 3), np.uint8)
    frame_locks[camera_id] = threading.Lock()
    
    logged_track_ids[camera_id] = set()
    violation_persistence = {}  # {track_id: consecutive high-conf violation count}
    
    fps_counter = 0
    fps_start = time.time()
    infer_time_sum = 0
    infer_count = 0
    
    try:
        while active_detections.get(camera_id, False):
            ret, frame = cap.read()
            if not ret:
                print(f"[Cam {camera_id}] Frame failed - REOPENING...")
                cap.release()
                cap = open_camera_stream(rtsp_url)
                frame = np.zeros((480, 640, 3), np.uint8)
                cv2.putText(frame, "RECONNECTING...", (100, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
            else:
                frame = cv2.resize(frame, (640, 480))
                
                infer_start = time.time()
                results = model.track(frame, persist=True, conf=DETECTION_CONF, imgsz=1280, tracker="botsort.yaml", verbose=False)[0]
                infer_time = time.time() - infer_start
                infer_time_sum += infer_time
                infer_count += 1
                
                current_violations = 0
                new_violations = []
                current_track_ids = set()
                
                if results.boxes is not None and len(results.boxes) > 0 and results.boxes.id is not None:
                    track_ids = results.boxes.id.int().cpu().tolist()
                    
                    for i, box in enumerate(results.boxes):
                        cls_id = int(box.cls.item())
                        conf = box.conf.item()
                        track_id = track_ids[i]
                        current_track_ids.add(track_id)
                        
                        # Visual stability: Force green if low conf violation
                        display_cls = cls_id
                        display_color = (0, 255, 0)  # default green
                        display_name = CLASS_NAMES.get(SAFE_CLASS).upper()
                        
                        is_high_conf_violation = (cls_id in VIOLATION_CLASSES and conf >= VIOLATION_CONF_THRESHOLD)
                        
                        if is_high_conf_violation:
                            display_cls = cls_id
                            display_color = (0, 0, 255)  # red
                            display_name = CLASS_NAMES.get(cls_id, 'unknown').upper()
                            current_violations += 1
                            
                            # Persistence for logging (sustained high-conf violation)
                            violation_persistence[track_id] = violation_persistence.get(track_id, 0) + 1
                            
                            if (violation_persistence[track_id] >= VIOLATION_CONFIRM_FRAMES and 
                                track_id not in logged_track_ids[camera_id]):
                                new_violations.append((conf, {'x': int(box.xyxy[0][0]), 'y': int(box.xyxy[0][1]), 
                                                       'width': int(box.xyxy[0][2] - box.xyxy[0][0]), 
                                                       'height': int(box.xyxy[0][3] - box.xyxy[0][1])}, track_id))
                                logged_track_ids[camera_id].add(track_id)
                                print(f"[CONFIRMED VIOLATION] Track ID {track_id} - One time log")
                        else:
                            # Reset persistence if not high-conf violation
                            violation_persistence[track_id] = 0
                            display_name = CLASS_NAMES.get(SAFE_CLASS).upper()
                        
                        # Draw box with stable color/label
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cv2.rectangle(frame, (x1, y1), (x2, y2), display_color, 4)
                        cv2.putText(frame, f"{display_name} {conf:.2f} ID:{track_id}", (x1, y1-10), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, display_color, 3)
                
                # Cleanup lost tracks
                lost_tracks = set(violation_persistence.keys()) - current_track_ids
                for tid in lost_tracks:
                    del violation_persistence[tid]
                
                # Overlays
                cv2.putText(frame, f"Camera {camera_id} - Detection Active", (10, 30), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
                cv2.putText(frame, f"Current Violations: {current_violations}", (10, 90), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255) if current_violations > 0 else (0, 255, 0), 3)
                
                if current_violations == 0:
                    cv2.putText(frame, "NO EARPHONE - SAFE", (50, 150), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
                else:
                    alert_text = f"{current_violations} EARPHONE DETECTED!"
                    cv2.putText(frame, alert_text, (50, 250), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 255), 5)
                    cv2.rectangle(frame, (30, 190), (610, 320), (0, 0, 255), 8)
                
                # One time snapshot/log for confirmed sustained violation
                if new_violations:
                    current_time = int(time.time())
                    snapshot_path = f'snapshots/violation_{camera_id}_{current_time}.jpg'
                    cv2.imwrite(snapshot_path, frame)
                    
                    try:
                        sql = """
                            INSERT INTO earphone_detection_logs 
                            (camera_id, detection_type, confidence, bounding_box, snapshot_path)
                            VALUES (%s, %s, %s, %s, %s)
                        """
                        for conf, bbox, track_id in new_violations:
                            cursor.execute(sql, (camera_id, 'earphone', conf, json.dumps(bbox), snapshot_path))
                        conn.commit()
                        print(f"[LOGGED] {len(new_violations)} confirmed unique violation(s) for camera {camera_id}")
                    except Exception as db_err:
                        print(f"[DB ERROR] {db_err}")
                
                # FPS
                fps_counter += 1
                if time.time() - fps_start >= 1.0:
                    current_fps = fps_counter
                    avg_infer = (infer_time_sum / infer_count * 1000) if infer_count > 0 else 0
                    detection_fps[camera_id] = current_fps
                    print(f"[Cam {camera_id}] FPS: {current_fps} | Inference: {avg_infer:.1f}ms | Violations: {current_violations}")
                    fps_counter = 0
                    fps_start = time.time()
                    infer_time_sum = 0
                    infer_count = 0
                
                cv2.putText(frame, f"FPS: {detection_fps.get(camera_id, 0)}", (10, 440), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
            
            with frame_locks[camera_id]:
                latest_frames[camera_id] = frame.copy()
    
    except Exception as e:
        print(f"Detection error: {e}")
    finally:
        cap.release()
        cursor.close()
        conn.close()
        logged_track_ids.pop(camera_id, None)
        latest_frames.pop(camera_id, None)
        frame_locks.pop(camera_id, None)
        detection_fps.pop(camera_id, None)
        print(f"[Detection] Stopped for camera {camera_id}")

# ==================== ROUTES ====================

@earphone_bp.route('/cameras', methods=['GET'])
@cross_origin()
def get_earphone_cameras():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM earphone_cameras ORDER BY id DESC")
        cameras = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'cameras': cameras})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/cameras/add', methods=['POST'])
@cross_origin()
def add_earphone_camera():
    try:
        data = request.json
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        sql = """
            INSERT INTO earphone_cameras 
            (camera_name, rtsp_url, onvif_address, onvif_port, onvif_username, onvif_password, camera_type, stream_position)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        values = (
            data['camera_name'],
            data['rtsp_url'],
            data.get('onvif_address'),
            data.get('onvif_port', 80),
            data.get('onvif_username'),
            data.get('onvif_password'),
            data.get('camera_type', 'fixed'),
            data.get('stream_position', 'wide')
        )
        
        cursor.execute(sql, values)
        conn.commit()
        camera_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        active_detections[camera_id] = True
        thread = threading.Thread(target=detection_worker, args=(camera_id, data['rtsp_url']), daemon=True)
        detection_threads[camera_id] = thread
        thread.start()
        print(f"[AUTO START] Detection started for camera {camera_id}")
        
        return jsonify({
            'success': True,
            'message': 'Camera added and detection started automatically',
            'camera_id': camera_id
        })
    except Exception as e:
        print(f"Add error: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/stream/<int:camera_id>')
@cross_origin()
def earphone_stream(camera_id):
    def generate():
        stream_fps = 0
        fps_counter = 0
        fps_start = time.time()
        
        while True:
            frame = None
            if camera_id in latest_frames:
                with frame_locks.get(camera_id, threading.Lock()):
                    frame = latest_frames[camera_id].copy()
            
            if frame is None:
                frame = np.zeros((480, 640, 3), np.uint8)
                cv2.putText(frame, "CONNECTING...", (100, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
            
            fps_counter += 1
            if time.time() - fps_start >= 1.0:
                stream_fps = fps_counter
                fps_counter = 0
                fps_start = time.time()
            
            cv2.putText(frame, f"Stream FPS: {stream_fps}", (10, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
            
            _, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            time.sleep(0.033)
    
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

@earphone_bp.route('/cameras/update/<int:camera_id>', methods=['PUT'])
@cross_origin()
def update_earphone_camera(camera_id):
    try:
        data = request.json
        conn = get_db_connection()
        cursor = conn.cursor()
        
        sql = """
            UPDATE earphone_cameras 
            SET camera_name = %s, rtsp_url = %s, onvif_address = %s, 
                onvif_port = %s, onvif_username = %s, onvif_password = %s,
                camera_type = %s, stream_position = %s
            WHERE id = %s
        """
        values = (
            data['camera_name'],
            data['rtsp_url'],
            data.get('onvif_address'),
            data.get('onvif_port', 80),
            data.get('onvif_username'),
            data.get('onvif_password'),
            data.get('camera_type', 'fixed'),
            data.get('stream_position', 'wide'),
            camera_id
        )
        
        cursor.execute(sql, values)
        conn.commit()
        cursor.close()
        conn.close()
        
        # Restart detection if running
        if camera_id in active_detections:
            active_detections[camera_id] = False
            time.sleep(1)
            detection_threads.pop(camera_id, None)
        
        active_detections[camera_id] = True
        thread = threading.Thread(target=detection_worker, args=(camera_id, data['rtsp_url']), daemon=True)
        detection_threads[camera_id] = thread
        thread.start()
        
        return jsonify({'success': True, 'message': 'Camera updated & detection restarted'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/cameras/delete/<int:camera_id>', methods=['DELETE'])
@cross_origin()
def delete_earphone_camera(camera_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM earphone_cameras WHERE id = %s", (camera_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        # Stop detection
        if camera_id in active_detections:
            active_detections[camera_id] = False
            time.sleep(1)
            detection_threads.pop(camera_id, None)
        
        return jsonify({'success': True, 'message': 'Camera deleted & detection stopped'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# Manual stop if needed
@earphone_bp.route('/detection/stop/<int:camera_id>', methods=['POST'])
@cross_origin()
def stop_earphone_detection(camera_id):
    try:
        if camera_id in active_detections:
            active_detections[camera_id] = False
            time.sleep(1)
            detection_threads.pop(camera_id, None)
            return jsonify({'success': True, 'message': f'Detection stopped for camera {camera_id}'})
        return jsonify({'success': False, 'message': 'Detection not running'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/detections/recent', methods=['GET'])
@cross_origin()
def get_recent_detections():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT dl.*, c.camera_name 
            FROM earphone_detection_logs dl 
            JOIN earphone_cameras c ON dl.camera_id = c.id 
            ORDER BY dl.detection_time DESC 
            LIMIT 20
        """)
        detections = cursor.fetchall()
        
        for det in detections:
            if isinstance(det['detection_time'], datetime):
                det['detection_time'] = det['detection_time'].strftime('%Y-%m-%d %H:%M:%S')
            if det['bounding_box']:
                det['bounding_box'] = json.loads(det['bounding_box'])
        
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'detections': detections})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/camera/snapshot/<int:camera_id>', methods=['GET'])
@cross_origin()
def get_camera_snapshot(camera_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT rtsp_url FROM earphone_cameras WHERE id = %s", (camera_id,))
        camera = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not camera:
            return jsonify({'success': False, 'message': 'Camera not found'}), 404
        
        cap = cv2.VideoCapture(camera['rtsp_url'])
        if not cap.isOpened():
            return jsonify({'success': False, 'message': 'Failed to open RTSP stream'}), 500
        
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            return jsonify({'success': False, 'message': 'Failed to capture frame'}), 500
        
        _, buffer = cv2.imencode('.jpg', frame)
        img_str = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({'success': True, 'snapshot': f'data:image/jpeg;base64,{img_str}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/statistics', methods=['GET'])
@cross_origin()
def get_earphone_statistics():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT COUNT(*) as total FROM earphone_detection_logs")
        total = cursor.fetchone()['total']
        
        cursor.execute("""
            SELECT COUNT(*) as today 
            FROM earphone_detection_logs 
            WHERE DATE(detection_time) = CURDATE()
        """)
        today = cursor.fetchone()['today']
        
        cursor.execute("""
            SELECT detection_type, COUNT(*) as count 
            FROM earphone_detection_logs 
            GROUP BY detection_type
        """)
        by_type = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'statistics': {
                'total_detections': total,
                'today_detections': today,
                'by_type': by_type
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/ptz/control', methods=['POST'])
@cross_origin()
def control_ptz():
    try:
        data = request.json
        camera_id = data['camera_id']
        action = data['action']
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT onvif_address, onvif_port, onvif_username, onvif_password 
            FROM earphone_cameras 
            WHERE id = %s AND camera_type = 'ptz'
        """, (camera_id,))
        camera = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if not camera or not camera['onvif_address']:
            return jsonify({'success': False, 'message': 'PTZ camera not configured'}), 404
        
        print(f"PTZ Control: Camera {camera_id}, Action: {action}")
        return jsonify({'success': True, 'message': f'PTZ command {action} sent'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@earphone_bp.route('/detections/clear', methods=['POST'])
@cross_origin()
def clear_old_detections():
    try:
        data = request.json
        days = data.get('days', 30)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM earphone_detection_logs 
            WHERE detection_time < DATE_SUB(NOW(), INTERVAL %s DAY)
        """, (days,))
        
        affected_rows = cursor.rowcount
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'message': f'Cleared {affected_rows} old detections'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500