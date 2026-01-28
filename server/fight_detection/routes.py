# import os
# os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"  # Low latency RTSP

# from flask import Blueprint, request, jsonify, Response
# import cv2
# import uuid
# import time
# import numpy as np
# import mysql.connector
# from mysql.connector import Error
# from ultralytics import YOLO

# fight_bp = Blueprint('fight_bp', __name__)

# # Global in-memory storage
# fight_cameras = {}        # metadata
# fight_captures = {}       # VideoCapture objects
# fight_live_data = {}      # live status

# # YOLO Pose Model for better fight detection (raised arms, aggressive posture)
# yolo_model = None

# def load_yolo_model():
#     global yolo_model
#     if yolo_model is None:
#         print("Loading YOLOv8 Pose for Advanced Fight Detection...")
#         yolo_model = YOLO('yolov8n-pose.pt')  # Pose model for keypoints
#         yolo_model.to('cuda')
#         print("YOLO Pose model loaded on GPU!")
#     return yolo_model

# # DB Config
# DB_CONFIG = {
#     'host': 'localhost',
#     'user': 'root',
#     'password': 'mysan#$@890',
#     'database': 'vision ai'
# }

# def get_db_connection():
#     try:
#         return mysql.connector.connect(**DB_CONFIG)
#     except Error as e:
#         print(f"DB Error: {e}")
#         return None

# # Cache for camera metadata
# camera_metadata_cache = {}
# cache_last_updated = 0
# CACHE_REFRESH_INTERVAL = 300

# def refresh_camera_cache(user_id=None):
#     global camera_metadata_cache, cache_last_updated
#     current_time = time.time()
#     if current_time - cache_last_updated < CACHE_REFRESH_INTERVAL:
#         return
    
#     try:
#         conn = get_db_connection()
#         if not conn:
#             return
        
#         cursor = conn.cursor(dictionary=True)
#         if user_id:
#             query = "SELECT id, camera_uuid, camera_name, rtsp_url, location, status, user_id FROM fight_cameras WHERE status = 'active' AND user_id = %s"
#             cursor.execute(query, (user_id,))
#         else:
#             query = "SELECT id, camera_uuid, camera_name, rtsp_url, location, status, user_id FROM fight_cameras WHERE status = 'active'"
#             cursor.execute(query)
        
#         rows = cursor.fetchall()
#         cursor.close()
#         conn.close()
        
#         camera_metadata_cache = {}
#         for row in rows:
#             cam_uuid = row['camera_uuid']
#             camera_metadata_cache[cam_uuid] = row.copy()
        
#         cache_last_updated = current_time
#         print(f"Camera cache refreshed: {len(camera_metadata_cache)} cameras")
#     except Error as e:
#         print(f"Cache refresh error: {e}")

# def log_fight_incident(cam_uuid, person_count):
#     metadata = fight_cameras.get(cam_uuid)
#     if not metadata:
#         return
    
#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             INSERT INTO fight_incidents 
#             (camera_id, user_id, camera_uuid, camera_name, location, person_count, incident_time)
#             VALUES (%s, %s, %s, %s, %s, %s, NOW())
#         """, (
#             metadata['db_id'],
#             metadata['user_id'],
#             cam_uuid,
#             metadata['name'],
#             metadata['location'],
#             person_count
#         ))
#         conn.commit()
#         cursor.close()
#         conn.close()
#         print(f"FIGHT INCIDENT LOGGED: {metadata['name']} - {person_count} people")
#     except Error as e:
#         print(f"Incident log error: {e}")

# @fight_bp.route('/add_camera', methods=['POST'])
# def add_camera():
#     data = request.json
#     name = data.get('name')
#     rtsp_url = data.get('rtsp_url')
#     location = data.get('location', 'Unknown')
#     user_id = data.get('user_id')

#     if not all([name, rtsp_url, user_id]):
#         return jsonify({"success": False, "message": "Name, URL and user_id required"}), 400

#     cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
#     ret, _ = cap.read()
#     if not ret:
#         cap.release()
#         return jsonify({"success": False, "message": "Cannot connect to RTSP"}), 400

#     cam_uuid = str(uuid.uuid4())
#     full_name = f"{name}_{cam_uuid[:8]}"

#     cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
#     cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
#     cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute("""
#             INSERT INTO fight_cameras 
#             (camera_uuid, camera_name, rtsp_url, location, status, user_id)
#             VALUES (%s, %s, %s, %s, 'active', %s)
#         """, (cam_uuid, full_name, rtsp_url, location, user_id))
#         db_id = cursor.lastrowid
#         conn.commit()
#         cursor.close()
#         conn.close()
#     except Error as e:
#         cap.release()
#         return jsonify({"success": False, "message": f"DB Error: {e}"}), 500

#     fight_cameras[cam_uuid] = {
#         'uuid': cam_uuid,
#         'name': full_name,
#         'rtsp_url': rtsp_url,
#         'location': location,
#         'user_id': user_id,
#         'streaming': True,
#         'db_id': db_id
#     }
#     fight_captures[cam_uuid] = cap
#     fight_live_data[cam_uuid] = {
#         'last_updated': time.time(),
#         'fight_detected': False,
#         'person_count': 0,
#         'fight_frames': 0,
#         'incident_logged': False
#     }

#     camera_metadata_cache[cam_uuid] = fight_cameras[cam_uuid].copy()

#     print(f"Fight camera added: {full_name}")
#     return jsonify({
#         "success": True,
#         "camera_id": cam_uuid,
#         "camera_name": full_name,
#         "message": "Camera added!"
#     })

# @fight_bp.route('/video_feed/<uuid>')
# def video_feed(uuid):
#     if uuid not in fight_cameras or uuid not in fight_captures:
#         return "Camera offline", 404

#     cap = fight_captures[uuid]
#     metadata = fight_cameras[uuid]
#     cam_name = metadata['name']
#     location = metadata['location']

#     model = load_yolo_model()

#     def generate():
#         fps_counter = 0
#         fps_start = time.time()
#         current_fps = 0

#         while uuid in fight_cameras and fight_cameras[uuid]['streaming']:
#             start_time = time.time()

#             ret, frame = cap.read()
#             if not ret:
#                 frame = np.zeros((480, 640, 3), np.uint8)
#                 cv2.putText(frame, "RECONNECTING...", (80, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 255), 4)
#                 annotated = frame
#             else:
#                 frame = cv2.resize(frame, (640, 480))

#                 fps_counter += 1
#                 if time.time() - fps_start >= 1:
#                     current_fps = fps_counter
#                     fps_counter = 0
#                     fps_start = time.time()

#                 try:
#                     # Pose estimation for accurate fight detection
#                     results = model(
#                         frame,
#                         conf=0.5,
#                         imgsz=320,
#                         half=True,
#                         device=0,
#                         verbose=False
#                     )[0]

#                     annotated = frame.copy()

#                     # Get keypoints (17 keypoints per person)
#                     keypoints = results.keypoints.xy.cpu().numpy() if results.keypoints is not None else np.array([])
#                     boxes = results.boxes.xyxy.cpu().numpy() if results.boxes is not None else np.array([])

#                     num_people = len(keypoints)
#                     fight_live_data[uuid]['person_count'] = num_people

#                     fight_frames = fight_live_data[uuid]['fight_frames']
#                     fight_detected = False
#                     aggressive_people = set()  # Indices of people showing aggression

#                     if num_people >= 2:
#                         # Proximity check
#                         centers = [((x1+x2)/2, (y1+y2)/2) for x1,y1,x2,y2 in boxes]
#                         close_pairs = []
#                         for i in range(num_people):
#                             for j in range(i+1, num_people):
#                                 dist = np.linalg.norm(np.array(centers[i]) - np.array(centers[j]))
#                                 if dist < 120:  # Close proximity
#                                     close_pairs.append((i, j))

#                         if close_pairs:
#                             # Check for aggressive posture (raised arms - wrists above shoulders)
#                             for person_idx in range(num_people):
#                                 kpts = keypoints[person_idx]
#                                 if len(kpts) < 17:
#                                     continue
                                
#                                 # Keypoints: 5=left shoulder, 6=right shoulder, 7=left elbow, 8=right elbow, 9=left wrist, 10=right wrist
#                                 left_shoulder_y = kpts[5][1] if kpts[5][0] > 0 else float('inf')
#                                 right_shoulder_y = kpts[6][1] if kpts[6][0] > 0 else float('inf')
#                                 left_wrist_y = kpts[9][1] if kpts[9][0] > 0 else float('inf')
#                                 right_wrist_y = kpts[10][1] if kpts[10][0] > 0 else float('inf')
                                
#                                 shoulder_y = min(left_shoulder_y, right_shoulder_y)
#                                 wrist_y = min(left_wrist_y, right_wrist_y)
                                
#                                 # Raised arms if wrists significantly above shoulders
#                                 if wrist_y < shoulder_y - 50:  # Wrist higher than shoulder (raised)
#                                     aggressive_people.add(person_idx)

#                             # If close people and at least one has raised arms → potential fight
#                             if aggressive_people:
#                                 fight_frames += 1
#                                 if fight_frames >= 8:
#                                     fight_detected = True
#                                     fight_live_data[uuid]['fight_detected'] = True
                                    
#                                     if not fight_live_data[uuid]['incident_logged']:
#                                         log_fight_incident(uuid, num_people)
#                                         fight_live_data[uuid]['incident_logged'] = True
#                                 else:
#                                     fight_live_data[uuid]['incident_logged'] = False
#                             else:
#                                 fight_frames = max(0, fight_frames - 1)
#                         else:
#                             fight_frames = max(0, fight_frames - 1)
#                             fight_live_data[uuid]['incident_logged'] = False
#                     else:
#                         fight_frames = max(0, fight_frames - 1)
#                         fight_live_data[uuid]['incident_logged'] = False

#                     fight_live_data[uuid]['fight_frames'] = fight_frames

#                     # Draw boxes: RED for aggressive/fighting people, GREEN for normal
#                     for idx, box in enumerate(boxes):
#                         x1, y1, x2, y2 = map(int, box)
#                         color = (0, 0, 255) if idx in aggressive_people or fight_detected else (0, 255, 0)
#                         thickness = 5 if idx in aggressive_people or fight_detected else 2
#                         cv2.rectangle(annotated, (x1, y1), (x2, y2), color, thickness)
#                         cv2.putText(annotated, "PERSON", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

#                     # Draw keypoints for aggressive people
#                     for idx in aggressive_people:
#                         kpts = keypoints[idx]
#                         for pt in kpts:
#                             if pt[0] > 0:
#                                 cv2.circle(annotated, (int(pt[0]), int(pt[1])), 5, (0, 0, 255), -1)

#                     # Big alert
#                     if fight_detected:
#                         cv2.putText(annotated, "FIGHT DETECTED!", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0,0,255), 5)
#                         cv2.rectangle(annotated, (30, 40), (610, 140), (0,0,255), 5)

#                     # Overlay
#                     cv2.putText(annotated, f"{cam_name} - {location}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
#                     cv2.putText(annotated, f"People: {num_people}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
#                     cv2.putText(annotated, f"FPS: {current_fps}", (10, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200,200,200), 2)

#                 except Exception as e:
#                     print(f"Detection error: {e}")
#                     annotated = frame

#             ret, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 65])
#             frame_bytes = buffer.tobytes()

#             yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

#             processing_time = time.time() - start_time
#             if processing_time < 0.02:
#                 time.sleep(0.02 - processing_time)

#     return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

# # Remaining routes unchanged (get_cameras, delete_camera, get_incidents)
# @fight_bp.route('/get_cameras', methods=['GET'])
# def get_cameras():
#     user_id = request.args.get('user_id')
#     if not user_id:
#         return jsonify({"success": False, "message": "user_id required"}), 400

#     refresh_camera_cache(user_id)

#     user_cameras = []
#     for cam_uuid, cam_data in fight_cameras.items():
#         if str(cam_data['user_id']) == str(user_id):
#             live = fight_live_data.get(cam_uuid, {})
#             user_cameras.append({
#                 'camera_uuid': cam_uuid,
#                 'camera_name': cam_data['name'],
#                 'location': cam_data['location'],
#                 'status': 'active',
#                 'fight_detected': live.get('fight_detected', False),
#                 'person_count': live.get('person_count', 0)
#             })

#     return jsonify({
#         "success": True,
#         "cameras": user_cameras,
#         "count": len(user_cameras)
#     })

# @fight_bp.route('/delete_camera/<cam_uuid>', methods=['DELETE'])
# def delete_camera(cam_uuid):
#     user_id = request.args.get('user_id')
#     if not user_id:
#         return jsonify({"success": False, "message": "user_id required"}), 400

#     if cam_uuid in fight_cameras and str(fight_cameras[cam_uuid]['user_id']) == str(user_id):
#         fight_cameras[cam_uuid]['streaming'] = False
#         if cam_uuid in fight_captures:
#             fight_captures[cam_uuid].release()
#             del fight_captures[cam_uuid]
#         del fight_cameras[cam_uuid]
#         if cam_uuid in fight_live_data:
#             del fight_live_data[cam_uuid]
#         if cam_uuid in camera_metadata_cache:
#             del camera_metadata_cache[cam_uuid]

#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()
#         cursor.execute("DELETE FROM fight_cameras WHERE camera_uuid = %s AND user_id = %s", (cam_uuid, user_id))
#         conn.commit()
#         cursor.close()
#         conn.close()
#     except Error as e:
#         print(f"DB Delete error: {e}")

#     return jsonify({"success": True, "message": "Camera deleted"})

# @fight_bp.route('/get_incidents', methods=['GET'])
# def get_incidents():
#     user_id = request.args.get('user_id')
#     if not user_id:
#         return jsonify({"success": False, "message": "user_id required"}), 400

#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor(dictionary=True)
#         cursor.execute("""
#             SELECT fi.*, fc.camera_name, fc.location 
#             FROM fight_incidents fi
#             JOIN fight_cameras fc ON fi.camera_id = fc.id
#             WHERE fi.user_id = %s
#             ORDER BY fi.incident_time DESC
#             LIMIT 50
#         """, (user_id,))
#         incidents = cursor.fetchall()
#         cursor.close()
#         conn.close()

#         return jsonify({
#             "success": True,
#             "incidents": incidents,
#             "count": len(incidents)
#         })
#     except Error as e:
#         print(f"DB error: {e}")
#         return jsonify({"success": False, "message": "Failed to fetch incidents"}), 500



import os
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"  # Low latency RTSP

from flask import Blueprint, request, jsonify, Response
import cv2
import uuid
import time
import numpy as np
import mysql.connector
from mysql.connector import Error
from ultralytics import YOLO

fight_bp = Blueprint('fight_bp', __name__)

# Global in-memory storage
fight_cameras = {}        # metadata
fight_captures = {}       # VideoCapture objects
fight_live_data = {}      # live status

# YOLO Pose Model for better fight detection (raised arms, aggressive posture)
yolo_model = None

def load_yolo_model():
    global yolo_model
    if yolo_model is None:
        print("Loading YOLOv8 Pose for Advanced Fight Detection...")
        yolo_model = YOLO('yolov8n-pose.pt')  # Pose model for keypoints
        yolo_model.to('cuda')
        print("YOLO Pose model loaded on GPU!")
    return yolo_model

# DB Config
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'mysan#$@890',
    'database': 'vision ai'
}

def get_db_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        print(f"DB Error: {e}")
        return None

# Cache for camera metadata
camera_metadata_cache = {}
cache_last_updated = 0
CACHE_REFRESH_INTERVAL = 300

def refresh_camera_cache(user_id=None):
    global camera_metadata_cache, cache_last_updated
    current_time = time.time()
    if current_time - cache_last_updated < CACHE_REFRESH_INTERVAL:
        return
    
    try:
        conn = get_db_connection()
        if not conn:
            return
        
        cursor = conn.cursor(dictionary=True)
        if user_id:
            query = "SELECT id, camera_uuid, camera_name, rtsp_url, location, status, user_id FROM fight_cameras WHERE status = 'active' AND user_id = %s"
            cursor.execute(query, (user_id,))
        else:
            query = "SELECT id, camera_uuid, camera_name, rtsp_url, location, status, user_id FROM fight_cameras WHERE status = 'active'"
            cursor.execute(query)
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        
        camera_metadata_cache = {}
        for row in rows:
            cam_uuid = row['camera_uuid']
            camera_metadata_cache[cam_uuid] = row.copy()
        
        cache_last_updated = current_time
        print(f"Camera cache refreshed: {len(camera_metadata_cache)} cameras")
    except Error as e:
        print(f"Cache refresh error: {e}")

def log_fight_incident(cam_uuid, person_count):
    metadata = fight_cameras.get(cam_uuid)
    if not metadata:
        return
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO fight_incidents 
            (camera_id, user_id, camera_uuid, camera_name, location, person_count, incident_time)
            VALUES (%s, %s, %s, %s, %s, %s, NOW())
        """, (
            metadata['db_id'],
            metadata['user_id'],
            cam_uuid,
            metadata['name'],
            metadata['location'],
            person_count
        ))
        conn.commit()
        cursor.close()
        conn.close()
        print(f"FIGHT INCIDENT LOGGED: {metadata['name']} - {person_count} people")
    except Error as e:
        print(f"Incident log error: {e}")

@fight_bp.route('/add_camera', methods=['POST'])
def add_camera():
    data = request.json
    name = data.get('name')
    rtsp_url = data.get('rtsp_url')
    location = data.get('location', 'Unknown')
    user_id = data.get('user_id')

    if not all([name, rtsp_url, user_id]):
        return jsonify({"success": False, "message": "Name, URL and user_id required"}), 400

    cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
    ret, _ = cap.read()
    if not ret:
        cap.release()
        return jsonify({"success": False, "message": "Cannot connect to RTSP"}), 400

    cam_uuid = str(uuid.uuid4())
    full_name = f"{name}_{cam_uuid[:8]}"

    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO fight_cameras 
            (camera_uuid, camera_name, rtsp_url, location, status, user_id)
            VALUES (%s, %s, %s, %s, 'active', %s)
        """, (cam_uuid, full_name, rtsp_url, location, user_id))
        db_id = cursor.lastrowid
        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        cap.release()
        return jsonify({"success": False, "message": f"DB Error: {e}"}), 500

    fight_cameras[cam_uuid] = {
        'uuid': cam_uuid,
        'name': full_name,
        'rtsp_url': rtsp_url,
        'location': location,
        'user_id': user_id,
        'streaming': True,
        'db_id': db_id
    }
    fight_captures[cam_uuid] = cap
    fight_live_data[cam_uuid] = {
        'last_updated': time.time(),
        'fight_detected': False,
        'person_count': 0,
        'fight_frames': 0,
        'incident_logged': False
    }

    camera_metadata_cache[cam_uuid] = fight_cameras[cam_uuid].copy()

    print(f"Fight camera added: {full_name}")
    return jsonify({
        "success": True,
        "camera_id": cam_uuid,
        "camera_name": full_name,
        "message": "Camera added!"
    })

@fight_bp.route('/video_feed/<uuid>')
def video_feed(uuid):
    if uuid not in fight_cameras or uuid not in fight_captures:
        return "Camera offline", 404

    cap = fight_captures[uuid]
    metadata = fight_cameras[uuid]
    cam_name = metadata['name']
    location = metadata['location']

    model = load_yolo_model()

    def generate():
        fps_counter = 0
        fps_start = time.time()
        current_fps = 0

        while uuid in fight_cameras and fight_cameras[uuid]['streaming']:
            start_time = time.time()

            ret, frame = cap.read()
            if not ret:
                frame = np.zeros((480, 640, 3), np.uint8)
                cv2.putText(frame, "RECONNECTING...", (80, 240), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 255), 4)
                annotated = frame
            else:
                frame = cv2.resize(frame, (640, 480))

                fps_counter += 1
                if time.time() - fps_start >= 1:
                    current_fps = fps_counter
                    fps_counter = 0
                    fps_start = time.time()

                try:
                    # Pose estimation for accurate fight detection
                    results = model(
                        frame,
                        conf=0.5,
                        imgsz=320,
                        half=True,
                        device=0,
                        verbose=False
                    )[0]

                    annotated = frame.copy()

                    # Get keypoints (17 keypoints per person)
                    keypoints = results.keypoints.xy.cpu().numpy() if results.keypoints is not None else np.array([])
                    boxes = results.boxes.xyxy.cpu().numpy() if results.boxes is not None else np.array([])

                    num_people = len(keypoints)
                    fight_live_data[uuid]['person_count'] = num_people

                    fight_frames = fight_live_data[uuid]['fight_frames']
                    fight_detected = False
                    aggressive_people = set()  # Indices of people showing aggression

                    if num_people >= 2:
                        # Proximity check
                        centers = [((x1+x2)/2, (y1+y2)/2) for x1,y1,x2,y2 in boxes]
                        close_pairs = []
                        for i in range(num_people):
                            for j in range(i+1, num_people):
                                dist = np.linalg.norm(np.array(centers[i]) - np.array(centers[j]))
                                if dist < 120:  # Close proximity
                                    close_pairs.append((i, j))

                        if close_pairs:
                            # Check for aggressive posture (raised arms - wrists above shoulders)
                            for person_idx in range(num_people):
                                kpts = keypoints[person_idx]
                                if len(kpts) < 17:
                                    continue
                                
                                # Keypoints: 5=left shoulder, 6=right shoulder, 9=left wrist, 10=right wrist
                                left_shoulder_y = kpts[5][1] if kpts[5][0] > 0 else float('inf')
                                right_shoulder_y = kpts[6][1] if kpts[6][0] > 0 else float('inf')
                                left_wrist_y = kpts[9][1] if kpts[9][0] > 0 else float('inf')
                                right_wrist_y = kpts[10][1] if kpts[10][0] > 0 else float('inf')
                                
                                shoulder_y = min(left_shoulder_y, right_shoulder_y)
                                wrist_y = min(left_wrist_y, right_wrist_y)
                                
                                # Raised arms if wrists significantly above shoulders
                                if wrist_y < shoulder_y - 50:  # Wrist higher than shoulder (raised)
                                    aggressive_people.add(person_idx)

                            # If close people and at least one has raised arms → potential fight
                            if aggressive_people:
                                fight_frames += 1
                                if fight_frames >= 8:
                                    fight_detected = True
                                    fight_live_data[uuid]['fight_detected'] = True
                                    
                                    if not fight_live_data[uuid]['incident_logged']:
                                        log_fight_incident(uuid, num_people)
                                        fight_live_data[uuid]['incident_logged'] = True
                                else:
                                    fight_live_data[uuid]['incident_logged'] = False
                            else:
                                fight_frames = max(0, fight_frames - 1)
                        else:
                            fight_frames = max(0, fight_frames - 1)
                            fight_live_data[uuid]['incident_logged'] = False
                    else:
                        fight_frames = max(0, fight_frames - 1)
                        fight_live_data[uuid]['incident_logged'] = False

                    fight_live_data[uuid]['fight_frames'] = fight_frames

                    # Draw boxes: RED for aggressive/fighting people, GREEN for normal
                    for idx, box in enumerate(boxes):
                        x1, y1, x2, y2 = map(int, box)
                        color = (0, 0, 255) if idx in aggressive_people or fight_detected else (0, 255, 0)
                        thickness = 5 if idx in aggressive_people or fight_detected else 2
                        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, thickness)
                        cv2.putText(annotated, "PERSON", (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

                    # Draw keypoints for aggressive people
                    for idx in aggressive_people:
                        kpts = keypoints[idx]
                        for pt in kpts:
                            if pt[0] > 0:
                                cv2.circle(annotated, (int(pt[0]), int(pt[1])), 5, (0, 0, 255), -1)

                    # Big alert ONLY if current fight_detected
                    if fight_detected:
                        cv2.putText(annotated, "FIGHT DETECTED!", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0,0,255), 5)
                        cv2.rectangle(annotated, (30, 40), (610, 140), (0,0,255), 5)

                    # Overlay
                    cv2.putText(annotated, f"{cam_name} - {location}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
                    cv2.putText(annotated, f"People: {num_people}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
                    cv2.putText(annotated, f"FPS: {current_fps}", (10, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200,200,200), 2)

                except Exception as e:
                    print(f"Detection error: {e}")
                    annotated = frame

            ret, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 65])
            frame_bytes = buffer.tobytes()

            yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

            processing_time = time.time() - start_time
            if processing_time < 0.02:
                time.sleep(0.02 - processing_time)

    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

# NEW ROUTE: Manually resolve/clear fight alert
@fight_bp.route('/resolve_fight/<uuid>', methods=['POST'])
def resolve_fight(uuid):
    data = request.json or {}
    user_id = data.get('user_id') or request.args.get('user_id')
    
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400
    
    if uuid not in fight_cameras or str(fight_cameras[uuid]['user_id']) != str(user_id):
        return jsonify({"success": False, "message": "Camera not found or unauthorized"}), 404
    
    # Reset fight status
    if uuid in fight_live_data:
        fight_live_data[uuid]['fight_detected'] = False
        fight_live_data[uuid]['fight_frames'] = 0
        fight_live_data[uuid]['incident_logged'] = False  # Allow new incident if fight restarts
    
    print(f"Fight alert resolved manually for camera {uuid}")
    return jsonify({"success": True, "message": "Fight alert cleared - monitoring resumed"})

# Remaining routes unchanged
@fight_bp.route('/get_cameras', methods=['GET'])
def get_cameras():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400

    refresh_camera_cache(user_id)

    user_cameras = []
    for cam_uuid, cam_data in fight_cameras.items():
        if str(cam_data['user_id']) == str(user_id):
            live = fight_live_data.get(cam_uuid, {})
            user_cameras.append({
                'camera_uuid': cam_uuid,
                'camera_name': cam_data['name'],
                'location': cam_data['location'],
                'status': 'active',
                'fight_detected': live.get('fight_detected', False),
                'person_count': live.get('person_count', 0)
            })

    return jsonify({
        "success": True,
        "cameras": user_cameras,
        "count": len(user_cameras)
    })

@fight_bp.route('/delete_camera/<cam_uuid>', methods=['DELETE'])
def delete_camera(cam_uuid):
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400

    if cam_uuid in fight_cameras and str(fight_cameras[cam_uuid]['user_id']) == str(user_id):
        fight_cameras[cam_uuid]['streaming'] = False
        if cam_uuid in fight_captures:
            fight_captures[cam_uuid].release()
            del fight_captures[cam_uuid]
        del fight_cameras[cam_uuid]
        if cam_uuid in fight_live_data:
            del fight_live_data[cam_uuid]
        if cam_uuid in camera_metadata_cache:
            del camera_metadata_cache[cam_uuid]

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM fight_cameras WHERE camera_uuid = %s AND user_id = %s", (cam_uuid, user_id))
        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        print(f"DB Delete error: {e}")

    return jsonify({"success": True, "message": "Camera deleted"})

@fight_bp.route('/get_incidents', methods=['GET'])
def get_incidents():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT fi.*, fc.camera_name, fc.location 
            FROM fight_incidents fi
            JOIN fight_cameras fc ON fi.camera_id = fc.id
            WHERE fi.user_id = %s
            ORDER BY fi.incident_time DESC
            LIMIT 50
        """, (user_id,))
        incidents = cursor.fetchall()
        cursor.close()
        conn.close()

        return jsonify({
            "success": True,
            "incidents": incidents,
            "count": len(incidents)
        })
    except Error as e:
        print(f"DB error: {e}")
        return jsonify({"success": False, "message": "Failed to fetch incidents"}), 500