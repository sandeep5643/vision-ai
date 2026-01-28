import threading
from flask import Blueprint, request, jsonify, Response
import cv2
import numpy as np
import time
import uuid
from datetime import datetime, timedelta
import logging
import base64
import os
import mysql.connector
from mysql.connector import Error
import pickle
import face_recognition
import tempfile

camera_bp = Blueprint('camera_bp', __name__)

# ============ LOGGING SETUP ============
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============ GLOBAL VARIABLES ============
cameras = {}
restricted_areas = {}
area_masks = {}
alarm_status = {}
motion_detected_flags = {}
alarm_sustained_time = {}
detectors = {}

# NEW: Track if face recognition should continue
face_recognition_active = {}  # Format: {camera_id: True/False}
attendance_marked_students = {}  # Format: {camera_id: [enrollment1, enrollment2, ...]}

ALARM_COOLDOWN = 2
# ==========================================

# ============ STANDALONE FACE RECOGNITION FUNCTIONS ============

def recognize_faces_standalone(image_base64, user_id):
    """Standalone face recognition without Flask context dependency"""
    try:
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        
        # Load user-specific model
        face_encodings_file = os.path.join(BASE_DIR, f'face_encodings_user_{user_id}.pickle')
        if not os.path.exists(face_encodings_file):
            # Fallback to global model
            face_encodings_file = os.path.join(BASE_DIR, 'face_encodings.pickle')
        
        if not os.path.exists(face_encodings_file):
            logger.error(f"❌ Model file not found: {face_encodings_file}")
            return [], "Model not trained"
        
        logger.info(f"📦 Loading model from: {face_encodings_file}")
        
        # Load trained encodings
        with open(face_encodings_file, 'rb') as f:
            data = pickle.load(f)
        
        known_encodings = data.get("enc", [])
        known_names = data.get("names", [])
        known_enrollments = data.get("enrollments", [])
        
        if not known_encodings:
            logger.error("❌ No face encodings found in model")
            return [], "Model empty"
        
        logger.info(f"✅ Loaded {len(known_encodings)} face encodings")
        logger.info(f"👥 Unique students: {len(set(known_names))}")
        
        # Decode base64 image
        if ',' in image_base64:
            image_data = image_base64.split(',')[1]
        else:
            image_data = image_base64
        
        # Save temporary image
        temp_file = None
        try:
            image_bytes = base64.b64decode(image_data)
            
            with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
                temp_file = f.name
                f.write(image_bytes)
            
            logger.info(f"📸 Saved temporary image: {temp_file} ({len(image_bytes)} bytes)")
            
            # Load and process image
            unknown_image = face_recognition.load_image_file(temp_file)
            
            # Find ALL face locations and encodings
            logger.info("🔍 Detecting faces in image...")
            face_locations = face_recognition.face_locations(unknown_image)
            face_encodings = face_recognition.face_encodings(unknown_image, face_locations)
            
            logger.info(f"👤 Found {len(face_encodings)} faces in image")
            
            recognized_students = []
            
            for i, face_encoding in enumerate(face_encodings):
                # Compare with known faces
                matches = face_recognition.compare_faces(known_encodings, face_encoding, tolerance=0.6)
                face_distances = face_recognition.face_distance(known_encodings, face_encoding)
                
                # Find best match for THIS face
                if True in matches:
                    best_match_index = np.argmin(face_distances)
                    if face_distances[best_match_index] < 0.6:  # Confidence threshold
                        name = known_names[best_match_index]
                        enrollment = known_enrollments[best_match_index]
                        confidence = round((1 - face_distances[best_match_index]) * 100, 2)
                        
                        recognized_students.append({
                            "name": name,
                            "enrollment": enrollment,
                            "confidence": confidence,
                            "face_number": i + 1
                        })
                        
                        logger.info(f"✅ Recognized Face {i+1}: {name} (Enrollment: {enrollment}, Confidence: {confidence}%)")
                    else:
                        logger.info(f"❌ Face {i+1}: Low confidence {face_distances[best_match_index]}")
                else:
                    logger.info(f"❌ Face {i+1}: No match found")
            
            return recognized_students, f"Found {len(recognized_students)} students"
            
        except Exception as e:
            logger.error(f"❌ Image processing error: {str(e)}")
            return [], f"Image processing failed: {str(e)}"
            
        finally:
            # Clean up temp file
            if temp_file and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                    logger.info(f"🧹 Cleaned up temp file: {temp_file}")
                except Exception as e:
                    logger.warning(f"⚠️ Could not delete temp file: {e}")
                
    except Exception as e:
        logger.error(f"❌ Standalone recognition error: {str(e)}")
        return [], f"Recognition error: {str(e)}"

# ============ INTRUSION DETECTOR CLASS ============

class IntrusionDetector:
    def __init__(self, camera_id):
        self.camera_id = camera_id
        self.background = None
        self.sensitivity = 50
        self.motion_history = []
        self.last_motion_time = 0
        self.motion_active = False
        self.no_motion_frames = 0
        self.MAX_NO_MOTION_FRAMES = 15
        self.area_mask = None
        
    def set_restricted_area(self, points_list):
        """Set irregular restricted area from list of points"""
        global restricted_areas, area_masks
        
        restricted_areas[self.camera_id] = points_list
        self.area_mask = None
        area_masks[self.camera_id] = None
        
        logger.info(f"✅ Camera {self.camera_id}: Irregular restricted area set with {len(points_list)} points")
        
    def create_mask_from_points(self, frame_shape, points):
        """Create binary mask from polygon points"""
        if not points or len(points) < 3:
            return None
            
        mask = np.zeros(frame_shape[:2], dtype=np.uint8)
        pts = np.array(points, dtype=np.int32)
        cv2.fillPoly(mask, [pts], 255)
        
        return mask
        
    def detect_motion_in_area(self, frame):
        global alarm_status, motion_detected_flags, alarm_sustained_time
        
        camera_id = self.camera_id
        
        if camera_id not in restricted_areas or not restricted_areas[camera_id]:
            return False
        
        points = restricted_areas[camera_id]
        if len(points) < 3:
            return False
        
        if self.area_mask is None:
            self.area_mask = self.create_mask_from_points(frame.shape, points)
            if self.area_mask is None:
                return False
        
        masked_frame = cv2.bitwise_and(frame, frame, mask=self.area_mask)
        y_indices, x_indices = np.where(self.area_mask > 0)
        
        if len(y_indices) == 0:
            return False
        
        y_min, y_max = y_indices.min(), y_indices.max()
        x_min, x_max = x_indices.min(), x_indices.max()
        roi = masked_frame[y_min:y_max, x_min:x_max]
        
        if roi.size == 0:
            return False
        
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21, 21), 0)
        
        if self.background is None:
            self.background = gray
            return False
        
        frame_delta = cv2.absdiff(self.background, gray)
        thresh = cv2.threshold(frame_delta, 25, 255, cv2.THRESH_BINARY)[1]
        thresh = cv2.dilate(thresh, None, iterations=2)
        self.background = cv2.addWeighted(self.background, 0.95, gray, 0.05, 0)
        
        motion_pixels = np.sum(thresh)
        threshold_value = 500 + (100 - self.sensitivity) * 10
        current_time = time.time()
        
        if motion_pixels > threshold_value:
            self.motion_active = True
            self.last_motion_time = current_time
            self.no_motion_frames = 0
            motion_detected_flags[camera_id] = True
            
            if camera_id not in alarm_status:
                alarm_status[camera_id] = {'alarm': False, 'motion': False, 'last_alarm': 0}
                alarm_sustained_time[camera_id] = 0
            
            if not alarm_status[camera_id]['alarm']:
                alarm_status[camera_id]['alarm'] = True
                alarm_status[camera_id]['last_alarm'] = current_time
                alarm_status[camera_id]['motion'] = True
                alarm_sustained_time[camera_id] = current_time
                logger.info(f"🚨 Camera {camera_id}: ALARM TRIGGERED! Motion pixels: {motion_pixels}")
            else:
                alarm_status[camera_id]['motion'] = True
                alarm_sustained_time[camera_id] = current_time
            
            return True
        else:
            self.no_motion_frames += 1
            
            if self.no_motion_frames >= self.MAX_NO_MOTION_FRAMES:
                self.motion_active = False
                motion_detected_flags[camera_id] = False
                
                if camera_id in alarm_status and alarm_status[camera_id]['alarm']:
                    time_since_last_motion = current_time - self.last_motion_time
                    if time_since_last_motion > 1.0:
                        alarm_status[camera_id]['alarm'] = False
                        alarm_status[camera_id]['motion'] = False
                        logger.info(f"🔄 Camera {camera_id}: Alarm reset")
            
            return False

# ============ GENERATE FRAMES FUNCTION - MODIFIED ============

def generate_frames(camera_id):
    """Generate frames for streaming - STOP FACE RECOGNITION AFTER ATTENDANCE"""
    if camera_id not in cameras or not cameras[camera_id]['streaming']:
        while True:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(frame, f"Camera {camera_id[:8]}...", (100, 200), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            cv2.putText(frame, "NOT CONNECTED", (100, 240), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + 
                   frame_bytes + b'\r\n')
            time.sleep(1)
    
    capture = cameras[camera_id]['capture']
    user_id = cameras[camera_id]['user_id']
    
    # Initialize face recognition tracking
    last_recognition_time = 0
    RECOGNITION_INTERVAL = 5  # Every 5 seconds
    recognized_students_display = []
    display_duration = 8
    camera_name = cameras[camera_id].get('name', f'Camera {camera_id[:8]}')
    
    # Initialize face recognition status for this camera
    if camera_id not in face_recognition_active:
        face_recognition_active[camera_id] = True  # Start as active
    if camera_id not in attendance_marked_students:
        attendance_marked_students[camera_id] = []
    
    detection_count = 0
    
    while cameras[camera_id]['streaming']:
        try:
            success, frame = capture.read()
            
            if not success:
                logger.warning(f"⚠ Camera {camera_id}: Frame read failed")
                time.sleep(1)
                continue
            
            frame = cv2.resize(frame, (640, 480))
            display_frame = frame.copy()
            current_time = time.time()
            
            # 🔥 CRITICAL CHANGE: Check if face recognition should still be active
            if face_recognition_active[camera_id]:
                # Face recognition is ACTIVE - perform recognition
                if current_time - last_recognition_time > RECOGNITION_INTERVAL:
                    try:
                        logger.info(f"🎯 [{camera_name}] Starting face recognition...")
                        
                        camera_info = get_camera_info_from_db(camera_id, user_id)
                        
                        if camera_info:
                            marked_students = detect_and_mark_attendance(camera_id, frame, user_id)
                            detection_count += 1
                            
                            if marked_students:
                                logger.info(f"✅ [{camera_name}] Recognized {len(marked_students)} students")
                                
                                # Store for display
                                recognized_students_display = marked_students[:3]
                                last_recognition_time = current_time
                                
                                # Log each recognized student
                                for student in marked_students:
                                    logger.info(f"   👤 {student['name']} ({student['confidence']}%)")
                                    
                                    # Add to marked students list
                                    if student['enrollment'] not in attendance_marked_students[camera_id]:
                                        attendance_marked_students[camera_id].append(student['enrollment'])
                                
                                # 🛑 STOP FACE RECOGNITION AFTER FIRST SUCCESSFUL DETECTION
                                face_recognition_active[camera_id] = False
                                logger.info(f"⏹️ [{camera_name}] Face recognition STOPPED after attendance marked")
                            else:
                                logger.info(f"ℹ️ [{camera_name}] No faces detected")
                                recognized_students_display = []
                            
                            last_recognition_time = current_time
                            logger.info(f"📸 {camera_name}: Face recognition #{detection_count}")
                            
                        else:
                            logger.warning(f"⚠️ [{camera_name}] Camera info not found")
                            
                    except Exception as e:
                        logger.error(f"❌ [{camera_name}] Face recognition error: {str(e)}")
                        recognized_students_display = []
            else:
                # Face recognition is INACTIVE - just show status
                if current_time - last_recognition_time > RECOGNITION_INTERVAL:
                    # Still update last recognition time to avoid spamming
                    last_recognition_time = current_time
            
            # 🔥 DISPLAY STATUS
            status_y = 400
            status_color = (0, 255, 0)  # Green for active
            
            if face_recognition_active[camera_id]:
                cv2.putText(display_frame, "FACE RECOGNITION: ACTIVE", 
                          (10, status_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
                
                # Show countdown to next scan
                time_since_last = current_time - last_recognition_time
                if time_since_last < RECOGNITION_INTERVAL:
                    time_left = RECOGNITION_INTERVAL - time_since_last
                    cv2.putText(display_frame, f"Next scan: {int(time_left)}s", 
                              (10, status_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            else:
                status_color = (0, 0, 255)  # Red for stopped
                cv2.putText(display_frame, "FACE RECOGNITION: STOPPED", 
                          (10, status_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
                cv2.putText(display_frame, "Attendance already marked", 
                          (10, status_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
            
            # Show recently recognized students
            if recognized_students_display and (current_time - last_recognition_time) < display_duration:
                y_pos = 430
                for i, student in enumerate(recognized_students_display[:3]):
                    cv2.putText(display_frame, 
                              f"✅ {student['name']} ({student['confidence']}%)",
                              (10, y_pos), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    y_pos += 25
            
            # 🔥 Show attendance stats
            try:
                config = {
                    "host": "localhost",
                    "user": "root",
                    "password": "mysan#$@890",
                    "database": "vision ai",
                    "port": 3306
                }
                connection = mysql.connector.connect(**config)
                cursor = connection.cursor(dictionary=True)
                
                today = datetime.now().strftime("%Y-%m-%d")
                
                cursor.execute("""
                    SELECT COUNT(DISTINCT enrollment) as marked 
                    FROM attendance 
                    WHERE date = %s AND is_auto = 1 AND user_id = %s
                """, (today, user_id))
                
                result = cursor.fetchone()
                auto_count = result['marked'] if result else 0
                
                # Get total students
                cursor.execute("""
                    SELECT COUNT(*) as total FROM students 
                    WHERE user_id = %s AND is_active = 1
                """, (user_id,))
                
                total_result = cursor.fetchone()
                total_students = total_result['total'] if total_result else 0
                
                cv2.putText(display_frame, f"AUTO ATTENDANCE: {auto_count}/{total_students}", 
                          (350, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                
                # Show face recognition status
                if not face_recognition_active[camera_id]:
                    cv2.putText(display_frame, "✅ DONE", 
                              (350, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    cv2.putText(display_frame, f"Marked: {len(attendance_marked_students[camera_id])}", 
                              (350, 85), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                
                cursor.close()
                connection.close()
                
            except Exception as e:
                logger.error(f"Stats display error: {e}")
                cv2.putText(display_frame, "AUTO ATTENDANCE: --", 
                          (350, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Draw camera info
            cv2.putText(display_frame, f"📹 {camera_name}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Show timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cv2.putText(display_frame, timestamp, (10, 470), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Motion detection status
            if camera_id in alarm_status and alarm_status[camera_id]['alarm']:
                cv2.putText(display_frame, "🚨 INTRUSION", (10, 60), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            else:
                cv2.putText(display_frame, "Intrusion: OFF", (10, 60), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Model status
            model_color = (0, 255, 0) if face_recognition_active[camera_id] else (0, 0, 255)
            model_status = "MODEL: ACTIVE" if face_recognition_active[camera_id] else "MODEL: STOPPED"
            cv2.putText(display_frame, model_status, (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, model_color, 1)
            
            # Encode and yield frame
            ret, buffer = cv2.imencode('.jpg', display_frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            
            if not ret:
                logger.error(f"❌ Camera {camera_id}: Failed to encode frame")
                continue
                
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + 
                   frame_bytes + b'\r\n')
            
        except Exception as e:
            logger.error(f"🚨 Camera {camera_id}: Error in frame generation: {str(e)}")
            time.sleep(1)
            continue

# ============ FACE RECOGNITION ATTENDANCE FUNCTIONS ============

def get_camera_info_from_db(camera_uuid, user_id):
    """Get camera details from database"""
    try:
        if camera_uuid in cameras:
            camera_data = cameras[camera_uuid]
            return {
                'id': camera_data.get('db_id', 1),
                'camera_name': camera_data.get('name', f'Camera_{camera_uuid[:8]}'),
                'camera_url': camera_data.get('url', ''),
                'user_id': camera_data.get('user_id', user_id),
                'uuid': camera_uuid
            }
        
        config = {
            "host": "localhost",
            "user": "root",
            "password": "mysan#$@890",
            "database": "vision ai",
            "port": 3306
        }
        
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor(dictionary=True)
        
        search_uuid_part = camera_uuid[:8]
        cursor.execute("""
            SELECT id, camera_name, camera_url, user_id 
            FROM cameras 
            WHERE user_id = %s AND is_active = 1
            AND (camera_name LIKE %s OR camera_name LIKE %s)
            ORDER BY created_at DESC
            LIMIT 1
        """, (user_id, f"%{search_uuid_part}%", f"%Camera%"))
        
        camera = cursor.fetchone()
        
        if not camera:
            cursor.execute("""
                SELECT id, camera_name, camera_url, user_id 
                FROM cameras 
                WHERE user_id = %s AND is_active = 1
                ORDER BY created_at DESC
                LIMIT 1
            """, (user_id,))
            camera = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if camera:
            camera['uuid'] = camera_uuid
            logger.info(f"✅ Found camera: {camera['camera_name']} (DB ID: {camera['id']})")
            return camera
        else:
            logger.warning(f"⚠️ No camera in DB for user {user_id}, creating dummy")
            return {
                'id': 999,
                'camera_name': f'Auto-Camera_{camera_uuid[:8]}',
                'camera_url': '',
                'user_id': user_id,
                'uuid': camera_uuid
            }
        
    except Exception as e:
        logger.error(f"Database error in get_camera_info: {str(e)}")
        return {
            'id': 999,
            'camera_name': f'Camera_{camera_uuid[:8]}',
            'camera_url': '',
            'user_id': user_id,
            'uuid': camera_uuid
        }

def detect_and_mark_attendance(camera_uuid, frame, user_id):
    """Detect faces in frame and mark attendance automatically"""
    try:
        logger.info(f"🎯 [ATTENDANCE] Starting face detection for camera {camera_uuid}, user {user_id}")
        
        camera_info = get_camera_info_from_db(camera_uuid, user_id)
        if not camera_info:
            logger.error(f"❌ Camera not found in database: {camera_uuid} for user {user_id}")
            return []
        
        camera_id = camera_info['id']
        camera_name = camera_info['camera_name']
        
        logger.info(f"📷 Using camera: {camera_name} (DB ID: {camera_id})")
        
        # Convert frame to base64
        _, buffer = cv2.imencode('.jpg', frame)
        image_base64 = base64.b64encode(buffer).decode('utf-8')
        
        logger.info("🔍 Calling recognize_faces_standalone...")
        recognized_students, message = recognize_faces_standalone(
            f"data:image/jpeg;base64,{image_base64}", 
            user_id
        )
        
        logger.info(f"📊 Recognition results: {len(recognized_students)} students found")
        logger.info(f"📝 Message: {message}")
        
        if not recognized_students:
            logger.info("ℹ️ No students recognized in this frame")
            return []
        
        config = {
            "host": "localhost",
            "user": "root",
            "password": "mysan#$@890",
            "database": "vision ai",
            "port": 3306
        }
        
        connection = None
        cursor = None
        marked_students = []
        
        try:
            connection = mysql.connector.connect(**config)
            cursor = connection.cursor(dictionary=True)
            
            today = datetime.now().strftime("%Y-%m-%d")
            current_time = datetime.now().strftime("%H:%M:%S")
            
            for student in recognized_students:
                enrollment = student.get('enrollment')
                confidence = student.get('confidence', 0)
                
                if not enrollment:
                    continue
                
                logger.info(f"👤 Processing student: {student.get('name')} ({enrollment})")
                
                # Log detection
                cursor.execute("""
                    INSERT INTO camera_face_detections 
                    (camera_id, enrollment, detection_time, confidence, 
                     user_id, camera_name, processed)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (camera_id, enrollment, datetime.now(), confidence, 
                      user_id, camera_name, 0))
                
                logger.info(f"📝 Logged detection for {enrollment}")
                
                # Get student details
                cursor.execute("""
                    SELECT id, name, roll, class_name, section 
                    FROM students 
                    WHERE enrollment = %s AND user_id = %s AND is_active = 1
                """, (enrollment, user_id))
                
                db_student = cursor.fetchone()
                
                if not db_student:
                    logger.warning(f"Student not found in database: {enrollment}")
                    continue
                
                logger.info(f"✅ Found student in DB: {db_student['name']}")
                
                # Check if attendance already marked today
                cursor.execute("""
                    SELECT id FROM attendance 
                    WHERE student_id = %s AND date = %s AND user_id = %s
                    AND (is_manual = 1 OR is_auto = 1)
                """, (db_student['id'], today, user_id))
                
                existing_attendance = cursor.fetchone()
                
                if not existing_attendance:
                    # Mark attendance
                    cursor.execute("""
                        INSERT INTO attendance 
                        (student_id, student_name, roll_number, class_name, section, 
                         enrollment, subject, marked_by, marked_at, date, time, 
                         confidence, is_manual, is_auto, user_id)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        db_student['id'],
                        db_student['name'],
                        db_student['roll'],
                        db_student['class_name'],
                        db_student['section'],
                        enrollment,
                        'Auto (Camera)',
                        'Auto-System',
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        today,
                        current_time,
                        confidence,
                        0,
                        1,
                        user_id
                    ))
                    
                    marked_students.append({
                        'name': db_student['name'],
                        'enrollment': enrollment,
                        'class': db_student['class_name'],
                        'section': db_student['section'],
                        'confidence': confidence,
                        'time': current_time,
                        'camera': camera_name
                    })
                    
                    logger.info(f"🎉 AUTO ATTENDANCE MARKED: {db_student['name']} via {camera_name}")
                    
                    # Update detection as processed
                    cursor.execute("""
                        UPDATE camera_face_detections 
                        SET processed = 1, student_id = %s 
                        WHERE enrollment = %s AND camera_id = %s 
                        AND DATE(detection_time) = %s
                        ORDER BY detection_time DESC LIMIT 1
                    """, (db_student['id'], enrollment, camera_id, today))
                else:
                    logger.info(f"ℹ️ Attendance already marked for {db_student['name']} today")
            
            connection.commit()
            logger.info(f"🎯 Face detection completed: {len(marked_students)} new attendance marked")
            
            return marked_students
            
        except Exception as e:
            logger.error(f"❌ Database error in mark_attendance: {str(e)}")
            if connection:
                connection.rollback()
            return []
            
        finally:
            if cursor:
                cursor.close()
            if connection and connection.is_connected():
                connection.close()
                
    except Exception as e:
        logger.error(f"❌ Face detection failed: {str(e)}")
        return []




# ============ CONTROL FACE RECOGNITION API ============

@camera_bp.route("/cameras/<string:camera_id>/face_recognition", methods=["POST"])
def control_face_recognition(camera_id):
    """Control face recognition (start/stop)"""
    try:
        data = request.get_json()
        action = data.get('action')  # 'start' or 'stop'
        user_id = data.get('user_id')
        
        if not action or not user_id:
            return jsonify({"success": False, "message": "Missing parameters"}), 400
        
        if camera_id not in cameras:
            return jsonify({"success": False, "message": "Camera not found"}), 404
        
        if str(cameras[camera_id].get('user_id', '')) != str(user_id):
            return jsonify({"success": False, "message": "Unauthorized"}), 403
        
        if action == 'start':
            face_recognition_active[camera_id] = True
            logger.info(f"▶️ Face recognition STARTED for camera {camera_id}")
            return jsonify({
                "success": True,
                "message": "Face recognition started",
                "status": "active"
            })
        
        elif action == 'stop':
            face_recognition_active[camera_id] = False
            logger.info(f"⏹️ Face recognition STOPPED for camera {camera_id}")
            return jsonify({
                "success": True,
                "message": "Face recognition stopped",
                "status": "stopped"
            })
        
        else:
            return jsonify({"success": False, "message": "Invalid action. Use 'start' or 'stop'"}), 400
            
    except Exception as e:
        logger.error(f"Control face recognition error: {str(e)}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

@camera_bp.route("/cameras/<string:camera_id>/face_recognition/status", methods=["GET"])
def get_face_recognition_status(camera_id):
    """Get face recognition status"""
    try:
        user_id = request.args.get('user_id')
        
        if not user_id:
            return jsonify({"success": False, "message": "User ID required"}), 400
        
        if camera_id not in cameras:
            return jsonify({"success": False, "message": "Camera not found"}), 404
        
        if str(cameras[camera_id].get('user_id', '')) != str(user_id):
            return jsonify({"success": False, "message": "Unauthorized"}), 403
        
        is_active = face_recognition_active.get(camera_id, True)
        marked_students = attendance_marked_students.get(camera_id, [])
        
        return jsonify({
            "success": True,
            "is_active": is_active,
            "marked_students_count": len(marked_students),
            "marked_students": marked_students,
            "camera_id": camera_id,
            "camera_name": cameras[camera_id].get('name', 'Unknown')
        })
        
    except Exception as e:
        logger.error(f"Get face recognition status error: {str(e)}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

# ============ API ROUTES ============

@camera_bp.route("/test-standalone-recognition", methods=["POST"])
def test_standalone_recognition_api():
    """Test endpoint for standalone face recognition"""
    try:
        data = request.get_json()
        image_base64 = data.get('image')
        user_id = data.get('user_id', 4)
        
        if not image_base64:
            return jsonify({"success": False, "message": "No image provided"}), 400
        
        logger.info(f"🧪 Testing standalone recognition for user {user_id}")
        
        recognized_students, message = recognize_faces_standalone(image_base64, user_id)
        
        return jsonify({
            "success": True,
            "recognized_students": recognized_students,
            "message": message,
            "count": len(recognized_students),
            "user_id": user_id
        })
        
    except Exception as e:
        logger.error(f"❌ Test endpoint error: {str(e)}")
        return jsonify({"success": False, "message": str(e)}), 500

@camera_bp.route("/cameras/test", methods=["POST"])
def test_camera_connection():
    """Test RTSP connection"""
    try:
        data = request.get_json()
        rtsp_url = data.get('rtsp_url', '').strip()
        
        if not rtsp_url:
            return jsonify({"success": False, "message": "RTSP URL is required"})
        
        logger.info(f"🔗 Testing RTSP connection: {rtsp_url}")
        
        try:
            capture = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
            capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            capture.set(cv2.CAP_PROP_FPS, 15)
        except:
            capture = cv2.VideoCapture(rtsp_url)
        
        success = False
        for i in range(5):
            success, test_frame = capture.read()
            if success and test_frame is not None:
                logger.info(f"✅ Connection successful (attempt {i+1})")
                break
            time.sleep(0.5)
        
        if capture is not None:
            capture.release()
        
        if success:
            return jsonify({
                "success": True,
                "message": "✅ RTSP connection successful!"
            })
        else:
            error_msg = "Failed to connect to camera. Please check:"
            error_msg += "\n1. RTSP URL format"
            error_msg += "\n2. Camera credentials"
            error_msg += "\n3. Network connection"
            error_msg += "\n4. Camera is powered on"
            
            return jsonify({
                "success": False,
                "message": error_msg
            })
            
    except Exception as e:
        logger.error(f"🚨 Test connection error: {str(e)}")
        return jsonify({
            "success": False, 
            "message": f"Connection error: {str(e)}"
        })

@camera_bp.route("/cameras/add", methods=["POST"])
def add_camera():
    """Add new camera"""
    try:
        data = request.get_json()
        rtsp_url = data.get('rtsp_url', '').strip()
        camera_name = data.get('name', f'Camera {len(cameras)+1}').strip()
        user_id = data.get('user_id', '')
        
        if not rtsp_url:
            return jsonify({"success": False, "message": "RTSP URL is required"})
        
        if not user_id:
            return jsonify({"success": False, "message": "User ID is required"})
        
        logger.info(f"🔗 Attempting to connect to: {rtsp_url}")
        
        camera_uuid = str(uuid.uuid4())
        camera_name_with_uuid = f"{camera_name}_{camera_uuid[:8]}"
        
        try:
            capture = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
            capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            capture.set(cv2.CAP_PROP_FPS, 15)
        except:
            capture = cv2.VideoCapture(rtsp_url)
        
        success = False
        test_frame = None
        for i in range(5):
            success, test_frame = capture.read()
            if success and test_frame is not None:
                logger.info(f"✅ Camera {camera_uuid}: Frame captured (attempt {i+1})")
                break
            time.sleep(0.5)
        
        if success and test_frame is not None:
            db_camera_id = None
            try:
                config = {
                    "host": "localhost",
                    "user": "root",
                    "password": "mysan#$@890",
                    "database": "vision ai",
                    "port": 3306
                }
                
                connection = mysql.connector.connect(**config)
                cursor = connection.cursor()
                
                cursor.execute("SHOW COLUMNS FROM cameras LIKE 'uuid'")
                has_uuid_column = cursor.fetchone()
                
                if has_uuid_column:
                    cursor.execute("""
                        INSERT INTO cameras 
                        (user_id, camera_name, camera_url, uuid, is_active, created_at)
                        VALUES (%s, %s, %s, %s, %s, NOW())
                    """, (user_id, camera_name_with_uuid, rtsp_url, camera_uuid, 1))
                else:
                    cursor.execute("""
                        INSERT INTO cameras 
                        (user_id, camera_name, camera_url, is_active, created_at)
                        VALUES (%s, %s, %s, %s, NOW())
                    """, (user_id, camera_name_with_uuid, rtsp_url, 1))
                
                db_camera_id = cursor.lastrowid
                connection.commit()
                
                logger.info(f"💾 Camera saved to DB with ID: {db_camera_id}")
                
                cursor.close()
                connection.close()
                
            except Exception as db_error:
                logger.error(f"❌ Database error: {str(db_error)}")
        
            cameras[camera_uuid] = {
                'capture': capture,
                'streaming': True,
                'url': rtsp_url,
                'name': camera_name_with_uuid,
                'user_id': user_id,
                'frame_size': test_frame.shape,
                'last_frame_time': time.time(),
                'frame_count': 0,
                'db_id': db_camera_id,
                'uuid': camera_uuid
            }
            
            detectors[camera_uuid] = IntrusionDetector(camera_uuid)
            alarm_status[camera_uuid] = {'alarm': False, 'motion': False, 'last_alarm': 0}
            motion_detected_flags[camera_uuid] = False
            restricted_areas[camera_uuid] = None
            alarm_sustained_time[camera_uuid] = 0
            
            # Initialize face recognition tracking
            face_recognition_active[camera_uuid] = True
            attendance_marked_students[camera_uuid] = []
            
            logger.info(f"✅ Camera added successfully!")
            logger.info(f"   🆔 UUID: {camera_uuid}")
            logger.info(f"   📛 Name: {camera_name_with_uuid}")
            logger.info(f"   💾 DB ID: {db_camera_id}")
            
            return jsonify({
                "success": True,
                "message": "Camera added successfully!",
                "camera_id": camera_uuid,
                "camera_name": camera_name_with_uuid,
                "db_camera_id": db_camera_id,
                "camera": {
                    'id': camera_uuid,
                    'name': camera_name_with_uuid,
                    'url': rtsp_url,
                    'user_id': user_id,
                    'streaming': True
                }
            })
        else:
            if capture is not None:
                capture.release()
            return jsonify({
                "success": False,
                "message": "Failed to connect to camera"
            })
            
    except Exception as e:
        logger.error(f"Error adding camera: {str(e)}")
        return jsonify({
            "success": False, 
            "message": f"Error: {str(e)}"
        })

@camera_bp.route("/cameras", methods=["GET"])
def get_cameras():
    """Get all cameras for user"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"success": False, "message": "User ID required"}), 400
        
        camera_list = []
        
        for cam_id, cam_data in cameras.items():
            if str(cam_data.get('user_id', '')) == str(user_id):
                camera_list.append({
                    'id': cam_id,
                    'name': cam_data.get('name', f'Camera {cam_id[:8]}'),
                    'url': cam_data.get('url', ''),
                    'user_id': cam_data.get('user_id', ''),
                    'streaming': cam_data.get('streaming', False),
                    'has_restricted_area': cam_id in restricted_areas and restricted_areas[cam_id] is not None,
                    'alarm': alarm_status.get(cam_id, {}).get('alarm', False) if cam_id in alarm_status else False,
                    'restricted_area_points': restricted_areas.get(cam_id),
                    'face_recognition_active': face_recognition_active.get(cam_id, True),
                    'marked_students_count': len(attendance_marked_students.get(cam_id, []))
                })
        
        return jsonify({
            "success": True,
            "cameras": camera_list,
            "total": len(camera_list)
        })
        
    except Exception as e:
        logger.error(f"Get cameras error: {str(e)}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500



@camera_bp.route("/video_feed/<string:camera_id>")
def video_feed(camera_id):
    """Stream video feed"""
    return Response(generate_frames(camera_id),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@camera_bp.route("/cameras/<string:camera_id>/preview", methods=["GET"])
def get_camera_preview(camera_id):
    """Get single frame preview"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"success": False, "message": "User ID required"}), 400
        
        if camera_id not in cameras:
            return jsonify({
                "success": False,
                "preview": None,
                "message": "Camera not found",
                "timestamp": datetime.now().isoformat()
            }), 404
        
        camera = cameras[camera_id]
        
        if str(camera.get('user_id', '')) != str(user_id):
            return jsonify({"success": False, "message": "Unauthorized"}), 403
        
        if not camera.get('streaming', False) or 'capture' not in camera:
            return jsonify({
                "success": False,
                "preview": None,
                "message": "Camera not streaming"
            })
        
        capture = camera['capture']
        
        for attempt in range(3):
            success, frame = capture.read()
            if success and frame is not None:
                frame = cv2.resize(frame, (320, 240))
                ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
                
                if ret:
                    jpg_as_text = base64.b64encode(buffer).decode('utf-8')
                    return jsonify({
                        "success": True,
                        "preview": f"data:image/jpeg;base64,{jpg_as_text}",
                        "timestamp": datetime.now().isoformat(),
                        "message": "Preview successful"
                    })
                break
            time.sleep(0.1)
        
        return jsonify({
            "success": False,
            "preview": None,
            "message": "Unable to get preview",
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Get preview error: {str(e)}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

@camera_bp.route("/cameras/<string:camera_id>", methods=["DELETE"])
def remove_camera(camera_id):
    """Remove camera"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"success": False, "message": "User ID required"}), 400
        
        if camera_id not in cameras:
            return jsonify({"success": False, "message": "Camera not found"}), 404
        
        if str(cameras[camera_id].get('user_id', '')) != str(user_id):
            return jsonify({"success": False, "message": "Unauthorized"}), 403
        
        cameras[camera_id]['streaming'] = False
        
        if cameras[camera_id]['capture'] is not None:
            cameras[camera_id]['capture'].release()
        
        for dict_name in [cameras, detectors, alarm_status, motion_detected_flags, 
                         restricted_areas, alarm_sustained_time, face_recognition_active,
                         attendance_marked_students]:
            if camera_id in dict_name:
                del dict_name[camera_id]
        
        logger.info(f"✅ Camera {camera_id} removed")
        
        return jsonify({
            "success": True,
            "message": "Camera removed successfully",
            "total_cameras": len(cameras)
        })
        
    except Exception as e:
        logger.error(f"Remove camera error: {str(e)}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

# ============ RESTRICTED AREA ROUTES ============

@camera_bp.route("/cameras/<string:camera_id>/set_area", methods=["POST"])
def set_restricted_area(camera_id):
    """Set restricted area"""
    if camera_id not in cameras:
        return jsonify({"success": False, "message": "Camera not found"})
    
    data = request.json
    
    if 'points' in data:
        points = data.get('points', [])
        if len(points) < 3:
            return jsonify({"success": False, "message": "Need at least 3 points for area"})
        
        if camera_id not in detectors:
            detectors[camera_id] = IntrusionDetector(camera_id)
        
        detectors[camera_id].background = None
        detectors[camera_id].set_restricted_area(points)
        
        return jsonify({
            'success': True,
            'message': f'Irregular restricted area set for camera {camera_id} with {len(points)} points'
        })
    else:
        x = data.get('x', 0)
        y = data.get('y', 0)
        width = data.get('width', 100)
        height = data.get('height', 100)
        
        points = [
            [x, y],
            [x + width, y],
            [x + width, y + height],
            [x, y + height]
        ]
        
        if camera_id not in detectors:
            detectors[camera_id] = IntrusionDetector(camera_id)
        
        detectors[camera_id].background = None
        detectors[camera_id].set_restricted_area(points)
        
        return jsonify({
            'success': True,
            'message': f'Rectangular area set for camera {camera_id}'
        })

@camera_bp.route("/cameras/<string:camera_id>/clear_area", methods=["POST"])
def clear_restricted_area(camera_id):
    """Clear restricted area"""
    if camera_id in restricted_areas:
        restricted_areas[camera_id] = None
        if camera_id in detectors:
            detectors[camera_id].background = None
            detectors[camera_id].motion_active = False
            detectors[camera_id].area_mask = None
        
        logger.info(f"✅ Camera {camera_id}: Restricted area cleared")
        
        return jsonify({
            'success': True,
            'message': f'Restricted area cleared for camera {camera_id}'
        })
    
    return jsonify({
        'success': False,
        'message': f'No restricted area to clear for camera {camera_id}'
    })

@camera_bp.route("/cameras/<string:camera_id>/set_sensitivity", methods=["POST"])
def set_sensitivity(camera_id):
    """Set sensitivity"""
    if camera_id not in detectors:
        return jsonify({"success": False, "message": "Camera detector not found"})
    
    data = request.json
    sensitivity = data.get('sensitivity', 50)
    
    try:
        sensitivity = int(sensitivity)
    except ValueError:
        sensitivity = 50
    
    detectors[camera_id].sensitivity = max(1, min(100, sensitivity))
    
    return jsonify({
        'success': True,
        'message': f'Sensitivity set to {detectors[camera_id].sensitivity} for camera {camera_id}'
    })

# ============ ALARM ROUTES ============

@camera_bp.route("/cameras/<string:camera_id>/alarm_status", methods=["GET"])
def get_alarm_status(camera_id):
    """Get alarm status"""
    current_time = time.time()
    
    if camera_id in alarm_status and alarm_status[camera_id]['alarm']:
        if camera_id in motion_detected_flags and not motion_detected_flags[camera_id]:
            if camera_id in alarm_sustained_time:
                time_since_last_motion = current_time - alarm_sustained_time[camera_id]
                if time_since_last_motion > 1.0:
                    alarm_status[camera_id]['alarm'] = False
                    alarm_status[camera_id]['motion'] = False
                    logger.info(f"🔄 Camera {camera_id}: Alarm reset (object left area)")
    
    return jsonify({
        'alarm': alarm_status.get(camera_id, {}).get('alarm', False),
        'motion': alarm_status.get(camera_id, {}).get('motion', False),
        'restricted_area': restricted_areas.get(camera_id),
        'has_restricted_area': camera_id in restricted_areas and restricted_areas[camera_id] is not None,
        'sensitivity': detectors.get(camera_id, IntrusionDetector(camera_id)).sensitivity if camera_id in detectors else 50,
        'cooldown': ALARM_COOLDOWN - (current_time - alarm_status[camera_id]['last_alarm']) if camera_id in alarm_status and alarm_status[camera_id]['alarm'] else 0
    })

@camera_bp.route("/cameras/<string:camera_id>/test_alarm", methods=["POST"])
def trigger_alarm_test(camera_id):
    """Test alarm"""
    if camera_id not in alarm_status:
        alarm_status[camera_id] = {'alarm': False, 'motion': False, 'last_alarm': 0}
    
    alarm_status[camera_id]['alarm'] = True
    alarm_status[camera_id]['last_alarm'] = time.time()
    
    logger.info(f"🔔 Camera {camera_id}: Manual alarm test triggered")
    
    return jsonify({'success': True, 'message': f'Test alarm triggered for camera {camera_id}'})

@camera_bp.route("/cameras/<string:camera_id>/reset_alarm", methods=["POST"])
def reset_alarm(camera_id):
    """Reset alarm"""
    if camera_id in alarm_status:
        alarm_status[camera_id]['alarm'] = False
        alarm_status[camera_id]['motion'] = False
    
    if request.args.get('clear_area') == 'true':
        if camera_id in restricted_areas:
            restricted_areas[camera_id] = None
            if camera_id in detectors:
                detectors[camera_id].background = None
            return jsonify({
                'success': True, 
                'message': f'Alarm reset and restricted area cleared for camera {camera_id}'
            })
    
    return jsonify({'success': True, 'message': f'Alarm reset for camera {camera_id}'})

@camera_bp.route("/cameras/check_alarms", methods=["GET"])
def check_and_reset_alarms():
    """Check and reset alarms"""
    try:
        reset_cameras = []
        current_time = time.time()
        
        for camera_id, status in alarm_status.items():
            if status['alarm']:
                if camera_id in motion_detected_flags and not motion_detected_flags[camera_id]:
                    if camera_id in alarm_sustained_time:
                        time_since_last_motion = current_time - alarm_sustained_time[camera_id]
                        if time_since_last_motion > 1.0:
                            status['alarm'] = False
                            status['motion'] = False
                            reset_cameras.append(camera_id)
        
        return jsonify({
            'success': True,
            'reset_cameras': reset_cameras,
            'message': f'Checked alarms, reset {len(reset_cameras)} cameras'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        })

# ============ UTILITY ROUTES ============

@camera_bp.route("/cameras/<string:camera_id>/restart", methods=["POST"])
def restart_camera(camera_id):
    """Restart camera stream"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"success": False, "message": "User ID required"}), 400
        
        if camera_id not in cameras:
            return jsonify({"success": False, "message": "Camera not found"}), 404
        
        if str(cameras[camera_id].get('user_id', '')) != str(user_id):
            return jsonify({"success": False, "message": "Unauthorized"}), 403
        
        camera = cameras[camera_id]
        
        if camera['capture'] is not None:
            camera['streaming'] = False
            camera['capture'].release()
            time.sleep(1)
        
        try:
            capture = cv2.VideoCapture(camera['url'], cv2.CAP_FFMPEG)
            capture.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            capture.set(cv2.CAP_PROP_FPS, 15)
        except:
            capture = cv2.VideoCapture(camera['url'])
        
        success = False
        for i in range(5):
            success, test_frame = capture.read()
            if success and test_frame is not None:
                break
            time.sleep(0.5)
        
        if success:
            camera['capture'] = capture
            camera['streaming'] = True
            logger.info(f"✅ Camera {camera_id} restarted successfully")
            return jsonify({
                "success": True,
                "message": "Camera restarted successfully"
            })
        else:
            camera['streaming'] = False
            logger.error(f"❌ Failed to restart camera {camera_id}")
            return jsonify({
                "success": False,
                "message": "Failed to restart camera"
            })
            
    except Exception as e:
        logger.error(f"Restart camera error: {str(e)}")
        return jsonify({"success": False, "message": f"Error: {str(e)}"}), 500

@camera_bp.route("/cameras/<string:camera_id>/get_area", methods=["GET"])
def get_area_points(camera_id):
    """Get saved area points"""
    if camera_id in restricted_areas:
        return jsonify({
            'success': True,
            'points': restricted_areas[camera_id]
        })
    return jsonify({
        'success': False,
        'message': 'No area points found'
    })

@camera_bp.route("/health", methods=["GET"])
def health_check():
    """Health check"""
    return jsonify({
        "success": True,
        "message": "Camera System is running",
        "timestamp": datetime.now().isoformat(),
        "total_cameras": len(cameras),
        "active_cameras": sum(1 for cam in cameras.values() if cam.get('streaming', False)),
        "face_recognition_active_cameras": sum(1 for cam_id in face_recognition_active if face_recognition_active.get(cam_id, False))
    })

@camera_bp.route("/debug", methods=["GET"])
def debug_info():
    """Debug info"""
    info = {
        'total_cameras': len(cameras),
        'cameras': {},
        'detectors': list(detectors.keys()),
        'restricted_areas': restricted_areas,
        'alarm_status': alarm_status,
        'face_recognition_active': face_recognition_active,
        'attendance_marked_students': attendance_marked_students
    }
    
    for cam_id, cam_data in cameras.items():
        info['cameras'][cam_id] = {
            'name': cam_data.get('name', 'Unknown'),
            'streaming': cam_data.get('streaming', False),
            'url': cam_data.get('url', 'Unknown'),
            'frame_count': cam_data.get('frame_count', 0),
            'last_frame_time': cam_data.get('last_frame_time', 0),
            'face_recognition_active': face_recognition_active.get(cam_id, True)
        }
    
    return jsonify(info)

@camera_bp.route("/reset_all", methods=["POST"])
def reset_all():
    """Reset all cameras"""
    global cameras, detectors, restricted_areas, alarm_status, motion_detected_flags
    global alarm_sustained_time, face_recognition_active, attendance_marked_students
    
    for cam_id, cam_data in list(cameras.items()):
        cam_data['streaming'] = False
        if cam_data['capture'] is not None:
            cam_data['capture'].release()
    
    cameras.clear()
    detectors.clear()
    restricted_areas.clear()
    alarm_status.clear()
    motion_detected_flags.clear()
    alarm_sustained_time.clear()
    face_recognition_active.clear()
    attendance_marked_students.clear()
    
    logger.info("🔄 All cameras reset and cleared")
    
    return jsonify({
        "success": True,
        "message": "All cameras reset successfully"
    })

# ============ INITIALIZATION FUNCTION ============

def initialize_camera_system():
    """
    Initialize camera system
    """
    try:
        logger.info("📹 Initializing Camera System with Face Recognition Control...")
        
        # Start daily reset thread
        def daily_reset_thread():
            """Reset face recognition daily at midnight"""
            while True:
                now = datetime.now()
                # Check if it's midnight (00:00:00 - 00:00:30)
                if now.hour == 0 and now.minute == 0 and now.second <= 30:
                    logger.info("🔄 Daily reset: Re-activating face recognition for all cameras")
                    
                    global face_recognition_active, attendance_marked_students
                    
                    # Reset all cameras to have face recognition active
                    for cam_id in list(face_recognition_active.keys()):
                        face_recognition_active[cam_id] = True
                    
                    # Clear marked students
                    attendance_marked_students.clear()
                    
                    logger.info(f"✅ Reset {len(face_recognition_active)} cameras for new day")
                    
                    # Sleep for 1 hour to avoid multiple resets
                    time.sleep(3600)
                
                time.sleep(10)  # Check every 10 seconds
        
        # Start the daily reset thread
        reset_thread = threading.Thread(target=daily_reset_thread, daemon=True)
        reset_thread.start()
        
        logger.info("✅ Camera system with face recognition control ready")
        return True
    except Exception as e:
        logger.error(f"❌ Camera system initialization failed: {str(e)}")
        return False