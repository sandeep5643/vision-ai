from flask import Blueprint, request, jsonify, Response
import cv2
import uuid
import time
import logging
import mysql.connector
import numpy as np
from mysql.connector import Error
from ultralytics import YOLO
from login.auth_middleware import authenticateToken

ppe_bp = Blueprint('ppe_bp', __name__)
logger = logging.getLogger(__name__)

# ================= GLOBAL STORAGE =================
ppe_cameras = {}
ppe_captures = {}
ppe_live_reports = {}  # Store live reports for each camera

# ================= MODELS =================
VEST_MODEL_PATH = 'C:/wamp64/www/vision ai/server/ppe_detection/models/vest_best.pt'
GLOVES_MODEL_PATH = 'C:/wamp64/www/vision ai/server/ppe_detection/models/gloves_best.pt'

try:
    vest_model = YOLO(VEST_MODEL_PATH)
    gloves_model = YOLO(GLOVES_MODEL_PATH)
    
    # Move to GPU with optimized settings for GTX 1650 (4GB VRAM)
    vest_model.to('cuda')
    gloves_model.to('cuda')
    
    logger.info("✅ PPE Models loaded successfully for GTX 1650!")
    logger.info(f"Vest Model Classes: {vest_model.names}")
    logger.info(f"Gloves Model Classes: {gloves_model.names}")
except Exception as e:
    logger.error(f"❌ Failed to load models: {e}")
    raise e

# ================= DB CONFIG =================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'mysan#$@890',
    'database': 'vision ai',
    'port': 3306
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        conn.autocommit = True
        return conn
    except Error as e:
        logger.error(f"DB Connection Error: {e}")
        return None

# ================= VISIBILITY HELPER FUNCTIONS =================
def is_body_part_visible(person_box, frame_shape, part_type):
    """
    Check if specific body part is visible in frame
    """
    x1, y1, x2, y2 = person_box
    frame_height, frame_width = frame_shape
    
    if part_type == 'head':
        return y1 < 0.35 * frame_height
    elif part_type == 'chest':
        person_mid_y = (y1 + y2) / 2
        return 0.3 * frame_height < person_mid_y < 0.7 * frame_height
    elif part_type == 'hands':
        return y2 > 0.65 * frame_height
    return False

def get_visible_parts_for_person(person_box, frame_shape):
    """
    Get list of visible body parts for a person
    """
    visible_parts = []
    if is_body_part_visible(person_box, frame_shape, 'head'):
        visible_parts.append('head')
    if is_body_part_visible(person_box, frame_shape, 'chest'):
        visible_parts.append('chest')
    if is_body_part_visible(person_box, frame_shape, 'hands'):
        visible_parts.append('hands')
    return visible_parts

# ================= NEW HELPER FUNCTIONS =================
def count_persons_in_frame(detections):
    """Frame mein persons ki counting kare"""
    person_count = 0
    person_boxes = []
    
    for x1, y1, x2, y2, label, conf, source in detections:
        if 'person' in label:
            width = x2 - x1
            height = y2 - y1
            area = width * height
            if area > 10000:  # Minimum size threshold
                person_count += 1
                person_boxes.append({
                    'id': person_count,
                    'box': (x1, y1, x2, y2),
                    'confidence': conf
                })
    
    return person_count, person_boxes

def identify_safety_violations_for_person(person_box, detections, visible_parts):
    """Har person ke liye safety violations identify kare"""
    violations = []
    
    px1, py1, px2, py2 = person_box
    
    # Flags for PPE items
    has_helmet = False
    has_vest = False
    has_gloves = False
    
    # Check all detections for overlap with this person
    for dx1, dy1, dx2, dy2, dlabel, dconf, source in detections:
        # Calculate overlap
        overlap_x = max(0, min(px2, dx2) - max(px1, dx1))
        overlap_y = max(0, min(py2, dy2) - max(py1, dy1))
        overlap_area = overlap_x * overlap_y
        
        if overlap_area > 1000:  # Minimum overlap threshold
            # Positive PPE detections
            if 'hardhat' in dlabel and 'no' not in dlabel and source == 'vest':
                has_helmet = True
            if 'vest' in dlabel and 'no' not in dlabel and source == 'vest':
                has_vest = True
            if 'glove' in dlabel and 'no' not in dlabel and source == 'gloves':
                has_gloves = True
            
            # Negative detections (PPE missing) - Screenshot format ke liye
            if ('hardhat' in dlabel and 'no' in dlabel and source == 'vest') or \
               ('helmet' in dlabel and 'no' in dlabel and source == 'gloves'):
                violations.append("hot")  # "No safety hot" ke liye
            
            if 'vest' in dlabel and 'no' in dlabel and source == 'vest':
                violations.append("jacket")  # "No safety jacket" ke liye
            
            if 'glove' in dlabel and 'no' in dlabel and source == 'gloves':
                violations.append("gloves")  # "No safety gloves" ke liye
    
    # Business logic based on visible body parts
    if 'head' in visible_parts and not has_helmet:
        violations.append("hot")
    if 'chest' in visible_parts and not has_vest:
        violations.append("jacket")
    if 'hands' in visible_parts and not has_gloves:
        violations.append("gloves")
    
    return list(set(violations))  # Remove duplicates

def format_report_for_screenshot(person_data_list):
    """
    Screenshot format mein report generate kare
    Format:
    Person 1
    Person 2
    No safety hot
    No safety jacket
    No safety gloves
    Person 3
    """
    report_lines = []
    
    for person_data in person_data_list:
        # Person line add kare
        report_lines.append(f"Person {person_data['id']}")
        
        # Us person ke violations add kare
        for violation in person_data['violations']:
            if violation == "hot":
                report_lines.append("No safety hot")
            elif violation == "jacket":
                report_lines.append("No safety jacket")
            elif violation == "gloves":
                report_lines.append("No safety gloves")
    
    return "\n".join(report_lines)

# ================= ADD CAMERA =================
@ppe_bp.route('/add_camera', methods=['POST'])
@authenticateToken
def add_ppe_camera(current_user):
    try:
        data = request.get_json()
        rtsp_url = data.get('rtsp_url', '').strip()
        name = data.get('name', '').strip()

        if not rtsp_url or not name:
            return jsonify({'success': False, 'message': 'Name aur URL chahiye'}), 400

        user_id = current_user["user_id"]

        cap = cv2.VideoCapture(rtsp_url)
        success, _ = cap.read()
        if not success:
            cap.release()
            return jsonify({'success': False, 'message': 'Camera se connect nahi ho paya'}), 400

        camera_uuid = str(uuid.uuid4())
        full_name = f"{name}_{camera_uuid[:8]}"

        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 20)

        conn = get_db_connection()
        if conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO ppe_cameras (user_id, camera_name, camera_url, uuid, is_active, auto_start)
                VALUES (%s, %s, %s, %s, 1, 1)
            """, (user_id, full_name, rtsp_url, camera_uuid))
            cur.close()
            conn.close()

        ppe_cameras[camera_uuid] = {
            'uuid': camera_uuid,
            'name': full_name,
            'rtsp_url': rtsp_url,
            'user_id': user_id,
            'streaming': True
        }
        ppe_captures[camera_uuid] = cap
        ppe_live_reports[camera_uuid] = {
            'last_updated': time.time(),
            'report': "No detection yet",
            'person_count': 0,
            'violations': []
        }

        return jsonify({
            'success': True,
            'message': 'Camera add ho gaya aur live feed shuru!',
            'camera_id': camera_uuid,
            'camera_name': full_name
        })

    except Exception as e:
        logger.error(f"Add PPE camera error: {e}", exc_info=True)
        return jsonify({'success': False, 'message': 'Server error'}), 500

# ================= VIDEO FEED - OPTIMIZED FOR GTX 1650 =================
@ppe_bp.route('/video_feed/<uuid>')
def ppe_video_feed(uuid):
    if uuid not in ppe_cameras or uuid not in ppe_captures:
        return "Camera Not Found or Offline", 404

    cap = ppe_captures[uuid]
    cam_name = ppe_cameras[uuid]['name']
    user_id = ppe_cameras[uuid]['user_id']
    last_log_time = 0

    def draw_label_box(frame, text, position, bg_color, text_color):
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.8
        thickness = 2
        (tw, th), baseline = cv2.getTextSize(text, font, font_scale, thickness)
        x, y = position
        cv2.rectangle(frame, (x - 5, y - th - 5), (x + tw + 5, y + baseline), bg_color, -1)
        cv2.putText(frame, text, (x, y), font, font_scale, text_color, thickness)

    def draw_text_with_shadow(frame, text, position, font_scale, color, thickness):
        x, y = position
        cv2.putText(frame, text, (x+2, y+2), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), thickness+2)
        cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, color, thickness)

    def generate():
        nonlocal last_log_time
        frame_count = 0
        detection_interval = 3
        last_detection_time = 0
        fps_counter = 0
        fps_start_time = time.time()
        current_fps = 0
        
        # Store last valid detections for skipping frames
        last_valid_detections = []
        last_person_data_list = []
        
        while uuid in ppe_cameras and ppe_cameras[uuid].get('streaming', False):
            start_time = time.time()
            
            success, frame = cap.read()
            if not success:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                draw_text_with_shadow(frame, "RECONNECTING...", (80, 240), 1.4, (0, 255, 255), 4)
                last_valid_detections = []
                last_person_data_list = []
            else:
                frame = cv2.resize(frame, (640, 480))
                
                # Calculate FPS
                fps_counter += 1
                if time.time() - fps_start_time >= 1.0:
                    current_fps = fps_counter
                    fps_counter = 0
                    fps_start_time = time.time()
                
                # Run detection only every Nth frame for performance
                frame_count += 1
                should_detect = (frame_count % detection_interval == 0)
                
                if should_detect:
                    try:
                        # OPTIMIZED: Run models with lower resolution for GTX 1650
                        vest_results = vest_model(frame, conf=0.5, imgsz=480, iou=0.4, device=0, verbose=False, half=True)[0]
                        gloves_results = gloves_model(frame, conf=0.35, imgsz=480, device=0, verbose=False, half=True)[0]
                        
                        detections = []
                        
                        # Process vest model detections
                        if vest_results.boxes is not None:
                            for box in vest_results.boxes:
                                label_idx = int(box.cls[0])
                                label = vest_model.names[label_idx]
                                label_lower = label.lower()
                                conf = float(box.conf[0])
                                x1, y1, x2, y2 = map(int, box.xyxy[0])
                                detections.append((x1, y1, x2, y2, label_lower, conf, 'vest'))
                        
                        # Process gloves model detections
                        if gloves_results.boxes is not None:
                            for box in gloves_results.boxes:
                                label_idx = int(box.cls[0])
                                label = gloves_model.names[label_idx]
                                label_lower = label.lower()
                                conf = float(box.conf[0])
                                x1, y1, x2, y2 = map(int, box.xyxy[0])
                                detections.append((x1, y1, x2, y2, label_lower, conf, 'gloves'))
                        
                        # Store for non-detection frames
                        last_valid_detections = detections
                        last_detection_time = time.time()
                        
                        # ✅ NAYA CODE: Screenshot format detection
                        # 1. Persons count karen
                        person_count, person_boxes = count_persons_in_frame(detections)
                        
                        # 2. Har person ke liye violations check karen
                        person_data_list = []
                        all_violations = []
                        
                        for i, person in enumerate(person_boxes):
                            person_id = i + 1
                            box = person['box']
                            
                            # Get visible parts for this person
                            visible_parts = get_visible_parts_for_person(box, frame.shape[:2])
                            
                            # Check for this person's violations
                            violations = identify_safety_violations_for_person(box, detections, visible_parts)
                            
                            if violations:
                                all_violations.extend(violations)
                            
                            person_data_list.append({
                                'id': person_id,
                                'box': box,
                                'violations': violations,
                                'visible_parts': visible_parts
                            })
                        
                        # Store for non-detection frames
                        last_person_data_list = person_data_list
                        
                        # 3. Screenshot format mein report generate kare
                        screenshot_report = format_report_for_screenshot(person_data_list)
                        
                        # 4. Live report update kare
                        ppe_live_reports[uuid] = {
                            'last_updated': time.time(),
                            'report': screenshot_report,
                            'person_count': person_count,
                            'violations': all_violations,
                            'person_data': person_data_list
                        }
                        
                        # 5. Database mein log karen (only if violations exist)
                        if all_violations and (time.time() - last_log_time > 30):
                            conn = get_db_connection()
                            if conn:
                                cur = conn.cursor()
                                violations_str = ", ".join(set(all_violations))
                                
                                cur.execute("""
                                    INSERT INTO ppe_violation_logs 
                                    (user_id, camera_uuid, camera_name, violation_type, 
                                     missing_items, person_count, detection_time)
                                    VALUES (%s, %s, %s, %s, %s, %s, NOW())
                                """, (user_id, uuid, cam_name, 'safety_violation', 
                                      violations_str, person_count))
                                cur.close()
                                conn.close()
                                last_log_time = time.time()
                                logger.info(f"Logged violation to DB: {violations_str}")
                        
                    except Exception as e:
                        logger.error(f"Detection error: {e}")
                        # Use last valid data if available
                        if len(last_person_data_list) > 0:
                            person_data_list = last_person_data_list
                        else:
                            person_data_list = []
                else:
                    # Use last valid data for skipped frames
                    person_data_list = last_person_data_list if len(last_person_data_list) > 0 else []
                    detections = last_valid_detections if len(last_valid_detections) > 0 else []
                
                # ✅ VISUAL DISPLAY: Frame par boxes aur text draw karen
                # Draw person boxes and info
                for person_data in person_data_list:
                    person_id = person_data['id']
                    box = person_data['box']
                    violations = person_data['violations']
                    visible_parts = person_data['visible_parts']
                    
                    px1, py1, px2, py2 = box
                    
                    # Determine box color based on violations
                    if len(violations) > 0:
                        box_color = (0, 0, 255)  # Red for violation
                        box_thickness = 3
                    else:
                        box_color = (0, 255, 0)  # Green for safe
                        box_thickness = 2
                    
                    # Draw person bounding box
                    cv2.rectangle(frame, (px1, py1), (px2, py2), box_color, box_thickness)
                    
                    # Draw person label
                    label_text = f"Person {person_id}"
                    cv2.putText(frame, label_text, (px1 + 5, py1 - 10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    
                    # Draw visible parts info
                    visible_text = ""
                    if 'head' in visible_parts:
                        visible_text += "H"
                    if 'chest' in visible_parts:
                        visible_text += "C"
                    if 'hands' in visible_parts:
                        visible_text += "G"
                    
                    if visible_text:
                        cv2.putText(frame, f"[{visible_text}]", (px1 + 5, py2 + 20), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                    
                    # Draw violations near person
                    if violations:
                        for i, violation in enumerate(violations[:2]):  # Max 2 violations per person
                            if violation == "hot":
                                violation_text = "No helmet"
                            elif violation == "jacket":
                                violation_text = "No vest"
                            elif violation == "gloves":
                                violation_text = "No gloves"
                            else:
                                violation_text = violation
                            
                            cv2.putText(frame, f"⚠ {violation_text}", 
                                       (px1 + 5, py2 + 40 + i*20),
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                
                # ✅ Status bar at top
                cv2.rectangle(frame, (0, 0), (640, 80), (40, 40, 40), -1)
                
                # Camera name
                draw_text_with_shadow(frame, f"📹 {cam_name}", (10, 30), 0.8, (255, 255, 255), 2)
                
                # Person count
                current_person_count = len(person_data_list)
                status_text = f"👥 Persons: {current_person_count}"
                status_color = (0, 255, 0) if current_person_count > 0 else (200, 200, 200)
                draw_text_with_shadow(frame, status_text, (10, 60), 0.8, status_color, 2)
                
                # FPS and detection info
                info_text = f"🎮 FPS: {current_fps} | 🔍 Every {detection_interval} frames"
                draw_text_with_shadow(frame, info_text, (350, 30), 0.6, (200, 200, 200), 1)
                
                # Violation summary if any
                total_violations = sum(len(p['violations']) for p in person_data_list)
                if total_violations > 0:
                    violation_text = f"⚠ Violations: {total_violations}"
                    draw_text_with_shadow(frame, violation_text, (350, 60), 0.7, (0, 0, 255), 2)
                else:
                    safe_text = "✅ All Safe"
                    draw_text_with_shadow(frame, safe_text, (350, 60), 0.7, (0, 255, 0), 2)
            
            # Calculate processing time and adjust if needed
            processing_time = time.time() - start_time
            if processing_time < 0.033:  # ~30 FPS target
                time.sleep(0.033 - processing_time)
            
            # Encode frame to JPEG
            ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
            if ret:
                yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

# ================= GET SCREENSHOT FORMAT REPORT =================
@ppe_bp.route('/get_report/<uuid>', methods=['GET'])
@authenticateToken
def get_ppe_report(current_user, uuid):
    """Live screenshot format report provide kare"""
    try:
        if uuid not in ppe_cameras:
            return jsonify({'success': False, 'message': 'Camera not found'}), 404
        
        # Check if user owns this camera
        if ppe_cameras[uuid]['user_id'] != current_user["user_id"]:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        # Get live report
        if uuid in ppe_live_reports:
            report_data = ppe_live_reports[uuid]
            
            # Format for response
            report_lines = report_data['report'].split('\n')
            
            return jsonify({
                'success': True,
                'camera_name': ppe_cameras[uuid]['name'],
                'report': report_data['report'],
                'formatted_report': report_lines,
                'person_count': report_data['person_count'],
                'violation_count': len(report_data['violations']),
                'last_updated': report_data['last_updated'],
                'timestamp': time.time()
            })
        else:
            return jsonify({
                'success': True,
                'camera_name': ppe_cameras[uuid]['name'],
                'report': "No detection data available yet",
                'formatted_report': ["No detection data available yet"],
                'person_count': 0,
                'violation_count': 0,
                'last_updated': 0,
                'timestamp': time.time()
            })
        
    except Exception as e:
        logger.error(f"Get report error: {e}")
        return jsonify({'success': False, 'message': 'Server error'}), 500

# ================= GET HISTORICAL REPORT =================
@ppe_bp.route('/get_historical_report/<uuid>', methods=['GET'])
@authenticateToken
def get_historical_ppe_report(current_user, uuid):
    """Time period ke liye complete PPE report generate kare"""
    try:
        if uuid not in ppe_cameras:
            return jsonify({'success': False, 'message': 'Camera not found'}), 404
        
        # Check if user owns this camera
        if ppe_cameras[uuid]['user_id'] != current_user["user_id"]:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        # Get time parameters
        hours = request.args.get('hours', 1, type=int)
        limit = request.args.get('limit', 100, type=int)
        
        conn = get_db_connection()
        report_lines = []
        
        if conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT 
                    DATE_FORMAT(detection_time, '%Y-%m-%d %H:%i:%s') as timestamp,
                    person_count,
                    missing_items
                FROM ppe_violation_logs 
                WHERE camera_uuid = %s 
                AND detection_time >= DATE_SUB(NOW(), INTERVAL %s HOUR)
                ORDER BY detection_time DESC
                LIMIT %s
            """, (uuid, hours, limit))
            
            rows = cur.fetchall()
            
            # Format report like screenshot
            person_counter = 0
            for row in rows:
                if row['person_count'] > 0:
                    for i in range(row['person_count']):
                        person_counter += 1
                        report_lines.append(f"Person {person_counter}")
                
                if row['missing_items'] and row['missing_items'] != 'None':
                    items = row['missing_items'].split(', ')
                    for item in items:
                        if item == "hot":
                            report_lines.append("No safety hot")
                        elif item == "jacket":
                            report_lines.append("No safety jacket")
                        elif item == "gloves":
                            report_lines.append("No safety gloves")
                        else:
                            report_lines.append(f"No safety {item}")
            
            cur.close()
            conn.close()
        
        report_text = "\n".join(report_lines) if report_lines else "No violations in specified time period"
        
        return jsonify({
            'success': True,
            'camera_name': ppe_cameras[uuid]['name'],
            'report': report_text,
            'formatted_report': report_lines,
            'time_period_hours': hours,
            'total_entries': len(report_lines),
            'timestamp': time.time()
        })
        
    except Exception as e:
        logger.error(f"Historical report error: {e}")
        return jsonify({'success': False, 'message': 'Server error'}), 500

# ================= GET CAMERAS =================
@ppe_bp.route('/cameras', methods=['GET'])
@authenticateToken
def get_ppe_cameras(current_user):
    try:
        user_id = current_user["user_id"]
        conn = get_db_connection()
        cameras = []
        
        if conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT uuid, camera_name, camera_url, is_active, created_at 
                FROM ppe_cameras 
                WHERE user_id = %s AND is_active = 1
                ORDER BY created_at DESC
            """, (user_id,))
            cameras = cur.fetchall()
            cur.close()
            conn.close()
        
        return jsonify({
            'success': True,
            'cameras': cameras,
            'count': len(cameras)
        })
    except Exception as e:
        logger.error(f"Get cameras error: {e}")
        return jsonify({'success': False, 'message': 'Server error'}), 500

# ================= DELETE CAMERA =================
@ppe_bp.route('/cameras/<uuid>', methods=['DELETE'])
@authenticateToken
def delete_ppe_camera(current_user, uuid):
    try:
        if uuid not in ppe_cameras or ppe_cameras[uuid]['user_id'] != current_user["user_id"]:
            return jsonify({'success': False, 'message': 'Camera not found'}), 404
        
        # Stop streaming
        ppe_cameras[uuid]['streaming'] = False
        
        # Release capture
        if uuid in ppe_captures:
            ppe_captures[uuid].release()
            del ppe_captures[uuid]
        
        # Remove from live reports
        if uuid in ppe_live_reports:
            del ppe_live_reports[uuid]
        
        # Update database
        conn = get_db_connection()
        if conn:
            cur = conn.cursor()
            cur.execute("UPDATE ppe_cameras SET is_active = 0 WHERE uuid = %s", (uuid,))
            cur.close()
            conn.close()
        
        # Remove from memory
        del ppe_cameras[uuid]
        
        return jsonify({
            'success': True,
            'message': 'Camera deleted successfully'
        })
    except Exception as e:
        logger.error(f"Delete camera error: {e}")
        return jsonify({'success': False, 'message': 'Server error'}), 500

# ================= GET VIOLATION LOGS =================
@ppe_bp.route('/violation_logs', methods=['GET'])
@authenticateToken
def get_violation_logs(current_user):
    try:
        user_id = current_user["user_id"]
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 50, type=int)
        offset = (page - 1) * limit
        
        conn = get_db_connection()
        logs = []
        total = 0
        
        if conn:
            cur = conn.cursor(dictionary=True)
            
            # Get total count
            cur.execute("""
                SELECT COUNT(*) as total 
                FROM ppe_violation_logs 
                WHERE user_id = %s
            """, (user_id,))
            total = cur.fetchone()['total']
            
            # Get logs with pagination
            cur.execute("""
                SELECT id, camera_uuid, camera_name, violation_type, 
                       missing_items, person_count, detection_time, created_at
                FROM ppe_violation_logs 
                WHERE user_id = %s
                ORDER BY detection_time DESC
                LIMIT %s OFFSET %s
            """, (user_id, limit, offset))
            logs = cur.fetchall()
            cur.close()
            conn.close()
        
        return jsonify({
            'success': True,
            'logs': logs,
            'total': total,
            'page': page,
            'limit': limit,
            'pages': (total + limit - 1) // limit
        })
    except Exception as e:
        logger.error(f"Get violation logs error: {e}")
        return jsonify({'success': False, 'message': 'Server error'}), 500

# ================= HEALTH CHECK =================
@ppe_bp.route('/health', methods=['GET'])
def health_check():
    try:
        # Check model loading
        models_loaded = vest_model is not None and gloves_model is not None
        
        # Check DB connection
        conn = get_db_connection()
        db_connected = conn is not None
        if conn:
            conn.close()
        
        return jsonify({
            'success': True,
            'status': 'healthy',
            'models_loaded': models_loaded,
            'db_connected': db_connected,
            'active_cameras': len(ppe_cameras),
            'live_reports': len(ppe_live_reports),
            'timestamp': time.time()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'unhealthy',
            'error': str(e)
        }), 500

# ================= INITIALIZATION =================
def initialize_ppe_system():
    """Initialize PPE system on startup"""
    try:
        # Test model inference with dummy image
        test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        _ = vest_model(test_frame, verbose=False)
        _ = gloves_model(test_frame, verbose=False)
        
        logger.info("✅ PPE System Initialized Successfully!")
        logger.info(f"  Models: Vest + Gloves")
        logger.info(f"  GPU: GTX 1650 Optimized")
        logger.info(f"  Detection Interval: Every 3rd frame")
        logger.info(f"  Screenshot Format: Enabled")
        logger.info(f"  Live Reports: Enabled")
        
    except Exception as e:
        logger.error(f"❌ PPE System Initialization Failed: {e}")
        raise e

# Run initialization when module is loaded
if __name__ == "__main__":
    initialize_ppe_system()
else:
    # Initialize when imported as module
    initialize_ppe_system()