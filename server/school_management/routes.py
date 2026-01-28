# school_management/routes.py
from flask import Blueprint, request, jsonify, current_app
import os
import cv2
import numpy as np
import base64
import csv
import pandas as pd
from datetime import datetime, timedelta
import time
from werkzeug.utils import secure_filename
import pickle
import face_recognition
import re

# Import your existing authentication and database
from login.auth_middleware import authenticateToken
from database.db_manager import DatabaseManager

school_bp = Blueprint('school_bp', __name__)

# ============ CONFIGURATION ============
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
TRAINING_IMAGE_DIR = os.path.join(BASE_DIR, 'TrainingImage')
ATTENDANCE_DIR = os.path.join(BASE_DIR, 'Attendance')
STUDENT_DETAILS_FILE = os.path.join(BASE_DIR, 'StudentDetails', 'StudentDetails.csv')
FACE_ENCODINGS_FILE = os.path.join(BASE_DIR, 'face_encodings.pickle')

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TRAINING_IMAGE_DIR, exist_ok=True)
os.makedirs(ATTENDANCE_DIR, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'StudentDetails'), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'TrainingImageLabel'), exist_ok=True)

from PIL import Image

# Initialize student details file
if not os.path.exists(STUDENT_DETAILS_FILE):
    with open(STUDENT_DETAILS_FILE, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Enrollment", "Name", "Class", "Section", "Date", "Time"])

# ============ HELPER FUNCTION ============
def get_user_id_from_current_user(current_user):
    """Safely get user_id from current_user object"""
    # Your auth_middleware returns "user_id" key
    return current_user.get("user_id")

# ============ FACE RECOGNITION UTILITIES ============
def create_face_recognizer():
    """Create face recognizer with error handling"""
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        return recognizer
    except AttributeError:
        try:
            recognizer = cv2.face_LBPHFaceRecognizer.create()
            return recognizer
        except AttributeError:
            current_app.logger.error("ERROR: Please install opencv-contrib-python")
            return None

def getImagesAndLabels(path):
    """Get training images and labels with proper enrollment tracking"""
    detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    imagePaths = [os.path.join(path, f) for f in os.listdir(path)]
    faceSamples = []
    Ids = []
   
    # Create a mapping from enrollment to numeric ID
    enrollment_to_id = {}
    current_id = 1
   
    # Also save the mapping for later use in attendance
    mapping_file = os.path.join(BASE_DIR, "TrainingImageLabel", "id_mapping.pkl")
   
    for imagePath in imagePaths:
        if not imagePath.lower().endswith(('.png', '.jpg', '.jpeg')):
            continue
           
        try:
            # Get enrollment from filename (second part between dots)
            filename = os.path.split(imagePath)[-1]
            parts = filename.split(".")
            if len(parts) >= 3:
                enrollment = parts[1]  # This is the enrollment number
               
                # Create numeric ID for each unique enrollment
                if enrollment not in enrollment_to_id:
                    enrollment_to_id[enrollment] = current_id
                    current_id += 1
               
                numeric_id = enrollment_to_id[enrollment]
               
                # Process image
                pilImage = Image.open(imagePath).convert('L')
                imageNp = np.array(pilImage, 'uint8')
               
                faces = detector.detectMultiScale(imageNp)
                for (x, y, w, h) in faces:
                    faceSamples.append(imageNp[y:y + h, x:x + w])
                    Ids.append(numeric_id)
                   
                current_app.logger.info(f"✅ Processed image: {filename} -> ID: {numeric_id}")
               
        except Exception as e:
            current_app.logger.error(f"Error processing image {imagePath}: {str(e)}")
            continue
   
    # Save the mapping for attendance recognition
    os.makedirs(os.path.dirname(mapping_file), exist_ok=True)
    with open(mapping_file, 'wb') as f:
        pickle.dump(enrollment_to_id, f)
           
    current_app.logger.info(f"🎯 Total faces: {len(faceSamples)}, Unique students: {len(enrollment_to_id)}")
    return faceSamples, Ids

# school_management/routes.py mein yeh functions update karo:

def train_face_recognition_model(user_id=None, incremental=False):
    """Train face recognition model using face_recognition library with incremental support"""
    try:
        current_app.logger.info("Starting face recognition model training...")
       
        if user_id:
            face_encodings_file = os.path.join(BASE_DIR, f'face_encodings_user_{user_id}.pickle')
        else:
            face_encodings_file = FACE_ENCODINGS_FILE
       
        # Initialize or load existing encodings for incremental training
        if incremental and os.path.exists(face_encodings_file):
            with open(face_encodings_file, 'rb') as f:
                data = pickle.load(f)
            encodings = data.get("enc", [])
            names = data.get("names", [])
            enrollments = data.get("enrollments", [])
            current_app.logger.info(f"📥 Loaded existing model with {len(encodings)} encodings for incremental training")
        else:
            encodings = []
            names = []
            enrollments = []
            current_app.logger.info("🆕 Starting fresh model training")

        # Get student data from database for name mapping with user_id filter
        db = DatabaseManager()
        connection = db.get_connection()
        student_mapping = {}
       
        if connection:
            cursor = connection.cursor(dictionary=True)
            if user_id:
                cursor.execute("SELECT enrollment, name FROM students WHERE is_active = 1 AND user_id = %s", (user_id,))
            else:
                cursor.execute("SELECT enrollment, name FROM students WHERE is_active = 1")
               
            students = cursor.fetchall()
            for student in students:
                student_mapping[student['enrollment']] = student['name']
            cursor.close()
            connection.close()
       
        current_app.logger.info(f"Loaded student mapping: {student_mapping}")

        processed_count = 0
        faces_found = 0
       
        # For incremental training, only process new student's folder
        if incremental and user_id:
            # Get the latest registered student
            db = DatabaseManager()
            connection = db.get_connection()
            if connection:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("""
                    SELECT enrollment FROM students
                    WHERE user_id = %s AND is_active = 1
                    ORDER BY registration_date DESC LIMIT 1
                """, (user_id,))
                latest_student = cursor.fetchone()
                cursor.close()
                connection.close()
               
                if latest_student:
                    latest_enrollment = latest_student['enrollment']
                    # Only process this student's folder
                    student_folder = os.path.join(TRAINING_IMAGE_DIR, f"user_{user_id}", latest_enrollment)
                    if os.path.exists(student_folder):
                        current_app.logger.info(f"🎯 Incremental training for student: {latest_enrollment}")
                        scan_path = student_folder
                    else:
                        scan_path = TRAINING_IMAGE_DIR
                else:
                    scan_path = TRAINING_IMAGE_DIR
            else:
                scan_path = TRAINING_IMAGE_DIR
        else:
            scan_path = TRAINING_IMAGE_DIR
       
        current_app.logger.info(f"📁 Scanning directory: {scan_path}")

        # Scan images in the specified path
        for root, dirs, files in os.walk(scan_path):
            for img_file in files:
                if img_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                    img_path = os.path.join(root, img_file)
                    processed_count += 1
                   
                    try:
                        current_app.logger.info(f"Processing {processed_count}: {img_file}")
                       
                        # Extract enrollment from filename (Name_Enrollment_Number.jpg)
                        filename_parts = img_file.split('_')
                        if len(filename_parts) >= 3:
                            # Format: Name_Enrollment_Number.jpg
                            name_from_file = filename_parts[0]
                            enrollment = filename_parts[1]
                        else:
                            # Try to extract from folder name
                            if os.path.basename(root) != 'TrainingImage':
                                enrollment = os.path.basename(root)
                                name_from_file = enrollment
                            else:
                                enrollment = img_file.split('.')[0]
                                name_from_file = enrollment
                       
                        # Get actual name from database using enrollment
                        actual_name = student_mapping.get(enrollment, name_from_file)
                       
                        current_app.logger.info(f"File: {img_file} -> Enrollment: {enrollment}, Name: {actual_name}")

                        # Load image using face_recognition
                        image = face_recognition.load_image_file(img_path)
                       
                        # Find face locations
                        face_locations = face_recognition.face_locations(image)
                        current_app.logger.info(f"Found {len(face_locations)} face locations")
                       
                        # Get face encodings
                        face_encodings = face_recognition.face_encodings(image, face_locations)
                        current_app.logger.info(f"Extracted {len(face_encodings)} face encodings")
                       
                        if face_encodings:
                            for face_encoding in face_encodings:
                                encodings.append(face_encoding)
                                names.append(actual_name)  # ✅ Use ACTUAL name from database
                                enrollments.append(enrollment)
                                faces_found += 1
                           
                            current_app.logger.info(f"✅ Trained {len(face_encodings)} faces for: {actual_name} (Enrollment: {enrollment})")
                        else:
                            current_app.logger.warning(f"❌ No face encodings found in: {img_file}")
                           
                    except Exception as e:
                        current_app.logger.error(f"Error processing {img_file}: {str(e)}")
                        continue

        current_app.logger.info(f"Processing complete: {faces_found} faces found from {processed_count} images")

        if not encodings:
            raise Exception(f"No face encodings found in any of the {processed_count} training images")

        # Save encodings with user_id in filename for multi-user support
        with open(face_encodings_file, 'wb') as f:
            pickle.dump({"enc": encodings, "names": names, "enrollments": enrollments, "user_id": user_id}, f)

        current_app.logger.info(f"🎯 Face recognition training completed: {len(encodings)} encodings for {len(set(names))} students")
        return True, len(encodings), len(set(names))

    except Exception as e:
        current_app.logger.error(f"Face recognition training error: {str(e)}")
        return False, 0, 0


# ============ NEW FUNCTION FOR QUICK TRAINING ============

def quick_train_for_student(user_id, enrollment, name):
    """Quick train only for a specific student"""
    try:
        current_app.logger.info(f"🚀 Quick training for student: {name} (Enrollment: {enrollment})")
       
        # Load existing model
        face_encodings_file = os.path.join(BASE_DIR, f'face_encodings_user_{user_id}.pickle')
       
        if os.path.exists(face_encodings_file):
            with open(face_encodings_file, 'rb') as f:
                data = pickle.load(f)
            encodings = data.get("enc", [])
            names = data.get("names", [])
            enrollments = data.get("enrollments", [])
        else:
            encodings = []
            names = []
            enrollments = []
       
        # Get student's image folder
        student_folder = os.path.join(TRAINING_IMAGE_DIR, f"user_{user_id}", enrollment)
        if not os.path.exists(student_folder):
            current_app.logger.error(f"Student folder not found: {student_folder}")
            return False, 0, 0
       
        new_faces = 0
        # Process only this student's images
        for img_file in os.listdir(student_folder):
            if img_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                img_path = os.path.join(student_folder, img_file)
               
                try:
                    current_app.logger.info(f"Processing: {img_file}")
                   
                    # Load image using face_recognition
                    image = face_recognition.load_image_file(img_path)
                   
                    # Find face locations
                    face_locations = face_recognition.face_locations(image)
                   
                    # Get face encodings
                    face_encodings = face_recognition.face_encodings(image, face_locations)
                   
                    if face_encodings:
                        for face_encoding in face_encodings:
                            encodings.append(face_encoding)
                            names.append(name)
                            enrollments.append(enrollment)
                            new_faces += 1
                       
                        current_app.logger.info(f"✅ Added {len(face_encodings)} faces for: {name}")
                    else:
                        current_app.logger.warning(f"❌ No face found in: {img_file}")
                       
                except Exception as e:
                    current_app.logger.error(f"Error processing {img_file}: {str(e)}")
                    continue
       
        if new_faces > 0:
            # Save updated model
            with open(face_encodings_file, 'wb') as f:
                pickle.dump({"enc": encodings, "names": names, "enrollments": enrollments, "user_id": user_id}, f)
           
            current_app.logger.info(f"🎯 Quick training completed: Added {new_faces} new faces for {name}")
            return True, new_faces, 1
        else:
            current_app.logger.warning("⚠️ No new faces added in quick training")
            return False, 0, 0
           
    except Exception as e:
        current_app.logger.error(f"Quick training error: {str(e)}")
        return False, 0, 0

 

def recognize_faces(image_data, user_id=None):
    """Recognize MULTIPLE faces in image using face_recognition library"""
    try:
        # Load trained encodings with user-specific model
        if user_id:
            face_encodings_file = os.path.join(BASE_DIR, f'face_encodings_user_{user_id}.pickle')
            if not os.path.exists(face_encodings_file):
                face_encodings_file = FACE_ENCODINGS_FILE
        else:
            face_encodings_file = FACE_ENCODINGS_FILE
           
        if not os.path.exists(face_encodings_file):
            return [], "Model not trained"

        with open(face_encodings_file, 'rb') as f:
            data = pickle.load(f)
       
        known_encodings = data["enc"]
        known_names = data["names"]
        known_enrollments = data["enrollments"]

        # Decode base64 image
        if ',' in image_data:
            image_data = image_data.split(',')[1]
       
        image_bytes = base64.b64decode(image_data)
       
        # Save temporary image
        temp_file = "temp_recognition.jpg"
        with open(temp_file, 'wb') as f:
            f.write(image_bytes)

        # Load and process image
        unknown_image = face_recognition.load_image_file(temp_file)
       
        # Find ALL face locations and encodings in the image
        face_locations = face_recognition.face_locations(unknown_image)
        face_encodings = face_recognition.face_encodings(unknown_image, face_locations)

        recognized_students = []
        current_app.logger.info(f"🔍 Found {len(face_encodings)} faces in the image")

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
                        "face_number": i + 1  # Which face in the image
                    })
                    current_app.logger.info(f"✅ Recognized Face {i+1}: {name} (Enrollment: {enrollment}, Confidence: {confidence}%)")
                else:
                    current_app.logger.info(f"❌ Face {i+1}: Low confidence {face_distances[best_match_index]}")
            else:
                current_app.logger.info(f"❌ Face {i+1}: No match found")

        # Clean up temp file
        if os.path.exists(temp_file):
            os.remove(temp_file)

        return recognized_students, f"Found {len(recognized_students)} students out of {len(face_encodings)} faces"

    except Exception as e:
        current_app.logger.error(f"Face recognition error: {str(e)}")
        return [], f"Recognition failed: {str(e)}"

# ============ STUDENT MANAGEMENT ROUTES ============

@school_bp.route("/")
def home():
    return jsonify({"message": "School Management API is running"})


# ============ STUDENT MANAGEMENT ROUTES ============

@school_bp.route("/students", methods=["GET"])
@authenticateToken
def get_students(current_user):
    try:
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
       
        # Get students only for current user
        cursor.execute("""
            SELECT * FROM students
            WHERE is_active = 1 AND user_id = %s
            ORDER BY class_name, section, roll
        """, (user_id,))
       
        students = cursor.fetchall()
        cursor.close()
        connection.close()

        student_list = []
        for student in students:
            student_list.append({
                "id": student['id'],
                "name": student['name'],
                "class": student['class_name'],
                "section": student['section'],
                "roll": student['roll'],
                "enrollment": student['enrollment'],
                "phone": student['phone'],
                "email": student['email'],
                "address": student['address'],
                "face_images_count": student['face_images_count'],
                "registered_by": student['registered_by'],
                "registration_date": student['registration_date'],
                "user_id": student['user_id']
            })

        return jsonify({
            "success": True,
            "students": student_list,
            "count": len(student_list),
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Get students error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ============ UPDATED TRAIN MODEL ENDPOINT ============

@school_bp.route("/train-model", methods=["POST"])
@authenticateToken
def train_model(current_user):
    try:
        # Get parameters
        incremental = request.args.get('incremental', 'false').lower() == 'true'
        enrollment = request.args.get('enrollment', None)
        user_id = current_user["user_id"]
       
        # Option 1: Quick training for specific student
        if enrollment:
            # Get student name from database
            db = DatabaseManager()
            connection = db.get_connection()
            student_name = None
            if connection:
                cursor = connection.cursor(dictionary=True)
                cursor.execute("""
                    SELECT name FROM students
                    WHERE enrollment = %s AND user_id = %s AND is_active = 1
                """, (enrollment, user_id))
                student = cursor.fetchone()
                if student:
                    student_name = student['name']
                cursor.close()
                connection.close()
           
            if student_name:
                success, encodings_count, students_count = quick_train_for_student(user_id, enrollment, student_name)
               
                if success:
                    return jsonify({
                        "success": True,
                        "message": f"Quick training completed for {student_name} with {encodings_count} new faces",
                        "method": "quick_train",
                        "student": student_name,
                        "enrollment": enrollment,
                        "new_faces": encodings_count,
                        "user_id": user_id
                    })
                else:
                    return jsonify({
                        "success": False,
                        "message": f"Quick training failed for {student_name}"
                    }), 500
       
        # Option 2: Incremental training (add only new students)
        elif incremental:
            current_app.logger.info(f"🔄 Incremental training for user {user_id}")
            success, encodings_count, students_count = train_face_recognition_model(user_id, incremental=True)
           
            if success:
                return jsonify({
                    "success": True,
                    "message": f"Incremental training completed with {encodings_count} total encodings",
                    "method": "incremental",
                    "samples_count": encodings_count,
                    "unique_students": students_count,
                    "user_id": user_id
                })
            else:
                return jsonify({
                    "success": False,
                    "message": "Incremental training failed"
                }), 500
       
        # Option 3: Full training (default - all students)
        else:
            # Option 1: Use face_recognition library (Recommended)
            use_face_recognition = request.args.get('method', 'face_recognition') == 'face_recognition'
           
            if use_face_recognition:
                success, encodings_count, students_count = train_face_recognition_model(user_id, incremental=False)
               
                if success:
                    return jsonify({
                        "success": True,
                        "message": f"Face recognition model trained successfully with {encodings_count} encodings",
                        "method": "face_recognition",
                        "samples_count": encodings_count,
                        "unique_students": students_count,
                        "user_id": user_id
                    })
                else:
                    return jsonify({
                        "success": False,
                        "message": "Face recognition training failed"
                    }), 500
           
            # Option 2: Use OpenCV LBPH (Legacy)
            else:
                recognizer = create_face_recognizer()
                if recognizer is None:
                    return jsonify({
                        "success": False,
                        "message": "Face recognizer not available. Please install opencv-contrib-python"
                    }), 500

                detector = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
               
                try:
                    faces, Ids = getImagesAndLabels(TRAINING_IMAGE_DIR)
                except Exception as e:
                    return jsonify({
                        "success": False,
                        "message": f"Error loading training images: {str(e)}"
                    }), 500

                if len(faces) == 0:
                    return jsonify({
                        "success": False,
                        "message": "No training images found. Please register students with face images first."
                    }), 400

                recognizer.train(faces, np.array(Ids))
               
                # Save the trained model with user_id
                model_path = os.path.join(BASE_DIR, "TrainingImageLabel", f"Trainner_user_{user_id}.yml")
                os.makedirs(os.path.dirname(model_path), exist_ok=True)
                recognizer.save(model_path)

                return jsonify({
                    "success": True,
                    "message": f"LBPH model trained successfully with {len(faces)} face samples",
                    "method": "opencv_lbph",
                    "samples_count": len(faces),
                    "unique_students": len(set(Ids)),
                    "user_id": user_id
                })

    except Exception as e:
        current_app.logger.error(f"Model training error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Model training failed: {str(e)}"
        }), 500


# ============ UPDATE STUDENT REGISTRATION TO AUTO-TRAIN ============

@school_bp.route("/students/register", methods=["POST"])
@authenticateToken
def register_student(current_user):
    try:
        data = request.get_json()
       
        # Student basic info
        name = data.get('name')
        class_name = data.get('class')
        section = data.get('section')
        roll = data.get('roll')
        enrollment = data.get('enrollment', f"{class_name}{section}{str(roll).zfill(3)}")
        phone = data.get('phone')
        email = data.get('email')
        address = data.get('address')
        face_images = data.get('face_images', [])
        registered_by = current_user["username"]
        user_id = current_user["user_id"]

        current_app.logger.info(f"Registering student for user {user_id}: {name}, Class: {class_name}, Roll: {roll}")
        current_app.logger.info(f"Total images received: {len(face_images)}")

        # Validate required fields
        if not all([name, class_name, roll]):
            return jsonify({
                "success": False,
                "message": "Name, Class, and Roll Number are required"
            }), 400

        # Check if student already exists FOR THIS USER
        db = DatabaseManager()
        connection = db.get_connection()
        if connection:
            cursor = connection.cursor()
           
            # Check existing student for same user
            cursor.execute(
                "SELECT id FROM students WHERE roll = %s AND class_name = %s AND section = %s AND user_id = %s",
                (roll, class_name, section, user_id)
            )
            existing_student = cursor.fetchone()
           
            if existing_student:
                cursor.close()
                connection.close()
                return jsonify({
                    "success": False,
                    "message": "Student with same roll number already exists in this class and section"
                }), 400

            # Save images
            saved_faces = 0
            face_image_paths = []
           
            # Create student folder for face images with user_id
            student_folder = os.path.join(TRAINING_IMAGE_DIR, f"user_{user_id}", enrollment)
            os.makedirs(student_folder, exist_ok=True)
           
            for i, face_image_data in enumerate(face_images):
                try:
                    if ',' in face_image_data:
                        image_data = face_image_data.split(',')[1]
                    else:
                        image_data = face_image_data
                   
                    image_bytes = base64.b64decode(image_data)
                   
                    # Save image to student folder
                    face_filename = f"{name}_{enrollment}_{i+1}.jpg"
                    face_path = os.path.join(student_folder, face_filename)
                   
                    with open(face_path, "wb") as f:
                        f.write(image_bytes)
                   
                    face_image_paths.append(face_path)
                    saved_faces += 1
                    current_app.logger.info(f"Saved image {i+1} for {name}")
                       
                except Exception as e:
                    current_app.logger.error(f"Error saving image {i+1}: {str(e)}")
                    continue

            current_app.logger.info(f"Successfully saved {saved_faces} out of {len(face_images)} images")

            # Save to database with user_id
            face_images_path_str = ",".join(face_image_paths) if face_image_paths else None

            cursor.execute("""
                INSERT INTO students
                (name, class_name, section, roll, enrollment, phone, email, address,
                 registered_by, registration_date, face_images_count, face_images_path, user_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                name, class_name, section, roll, enrollment, phone, email, address,
                registered_by, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                saved_faces, face_images_path_str, user_id
            ))

            student_id = cursor.lastrowid
           
            # Add to StudentDetails.csv for compatibility
            ts = time.time()
            date = datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
            time_str = datetime.fromtimestamp(ts).strftime('%H:%M:%S')
           
            with open(STUDENT_DETAILS_FILE, 'a', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow([enrollment, name, class_name, section, date, time_str, user_id])

            connection.commit()
            cursor.close()
            connection.close()

            # ✅ AUTO-TRAIN: Automatically train model for this new student
            if saved_faces > 0:
                current_app.logger.info(f"🚀 Auto-training for new student: {name}")
                success, new_faces, _ = quick_train_for_student(user_id, enrollment, name)
               
                if success:
                    current_app.logger.info(f"✅ Auto-training completed: Added {new_faces} faces for {name}")
                    training_message = f" and {new_faces} faces added to model"
                else:
                    training_message = " (model training pending)"
            else:
                training_message = " (no faces to train)"

            return jsonify({
                "success": True,
                "message": f"Student registered successfully{training_message}",
                "student": {
                    "id": student_id,
                    "name": name,
                    "class": class_name,
                    "section": section,
                    "roll": roll,
                    "enrollment": enrollment,
                    "faces_captured": saved_faces,
                    "face_images_path": face_image_paths,
                    "registered_by": registered_by,
                    "user_id": user_id
                },
                "auto_trained": saved_faces > 0
            })

        else:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

    except Exception as e:
        current_app.logger.error(f"Registration error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Registration failed: {str(e)}"
        }), 500
 

@school_bp.route("/students/<int:student_id>", methods=["PUT"])
@authenticateToken
def update_student(current_user, student_id):
    try:
        data = request.get_json()
       
        # Student basic info
        name = data.get('name')
        class_name = data.get('class')
        section = data.get('section')
        roll = data.get('roll')
        phone = data.get('phone')
        email = data.get('email')
        address = data.get('address')

        current_app.logger.info(f"Updating student ID: {student_id}")

        # Validate required fields
        if not all([name, class_name, roll]):
            return jsonify({
                "success": False,
                "message": "Name, Class, and Roll Number are required"
            }), 400

        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor()
       
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        # Check if student exists AND belongs to current user
        cursor.execute("""
            SELECT id FROM students
            WHERE id = %s AND is_active = 1 AND user_id = %s
        """, (student_id, user_id))
       
        existing_student = cursor.fetchone()
       
        if not existing_student:
            cursor.close()
            connection.close()
            return jsonify({
                "success": False,
                "message": "Student not found or access denied"
            }), 404

        # Update student
        cursor.execute("""
            UPDATE students
            SET name = %s, class_name = %s, section = %s, roll = %s,
                phone = %s, email = %s, address = %s
            WHERE id = %s AND user_id = %s
        """, (name, class_name, section, roll, phone, email, address, student_id, user_id))

        connection.commit()
        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "message": "Student updated successfully",
            "student": {
                "id": student_id,
                "name": name,
                "class": class_name,
                "section": section,
                "roll": roll,
                "phone": phone,
                "email": email,
                "address": address,
                "user_id": user_id
            }
        })

    except Exception as e:
        current_app.logger.error(f"Update student error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Student update failed: {str(e)}"
        }), 500

@school_bp.route("/students/<int:student_id>", methods=["DELETE"])
@authenticateToken
def delete_student(current_user, student_id):
    try:
        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor()
       
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        # Soft delete student only if belongs to user
        cursor.execute("""
            UPDATE students
            SET is_active = 0
            WHERE id = %s AND user_id = %s
        """, (student_id, user_id))
       
        affected_rows = cursor.rowcount
       
        connection.commit()
        cursor.close()
        connection.close()

        if affected_rows == 0:
            return jsonify({
                "success": False,
                "message": "Student not found or access denied"
            }), 404

        return jsonify({
            "success": True,
            "message": "Student deleted successfully"
        })

    except Exception as e:
        current_app.logger.error(f"Delete student error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# ============ ATTENDANCE WITH FACE RECOGNITION ============

@school_bp.route("/attendance/mark-face", methods=["POST"])
@authenticateToken
def mark_attendance_face(current_user):
    try:
        data = request.get_json()
        image_data = data.get('image')
        subject = data.get('subject', 'General')
        user_id = current_user["user_id"]
       
        if not image_data:
            return jsonify({
                "success": False,
                "message": "No image data provided"
            }), 400

        current_app.logger.info(f"=== FACE RECOGNITION ATTENDANCE for User {user_id} ===")

        # Use face_recognition library for better accuracy with user-specific model
        recognized_students, message = recognize_faces(image_data, user_id)
       
        if not recognized_students:
            return jsonify({
                "success": False,
                "message": "No students recognized in the image",
                "details": message
            }), 400

        # ✅ FIXED: Save temporary image for debugging
        temp_file = "temp_recognition.jpg"
        try:
            if ',' in image_data:
                image_data = image_data.split(',')[1]
            image_bytes = base64.b64decode(image_data)
            with open(temp_file, 'wb') as f:
                f.write(image_bytes)
        except Exception as e:
            current_app.logger.warning(f"Could not save temp image: {str(e)}")

        # ✅ FIXED: Mark attendance for ALL recognized students
        db = DatabaseManager()
        connection = db.get_connection()
        marked_count = 0
        already_marked = 0
        today = datetime.now().strftime("%Y-%m-%d")
        current_time = datetime.now().strftime("%H:%M:%S")
       
        attendance_results = []  # ✅ NEW: Store all attendance results

        if connection:
            cursor = connection.cursor()
           
            for student in recognized_students:
                try:
                    # ✅ FIXED: Get student details from database for current user only
                    cursor.execute("""
                        SELECT id, name, roll, class_name, section, enrollment
                        FROM students
                        WHERE enrollment = %s AND is_active = 1 AND user_id = %s
                    """, (student['enrollment'], user_id))
                   
                    db_student = cursor.fetchone()
                   
                    if db_student:
                        student_id, name, roll, class_name, section, enrollment = db_student
                       
                        # ✅ FIXED: Check if attendance already marked today
                        cursor.execute("""
                            SELECT id FROM attendance
                            WHERE student_id = %s AND date = %s AND subject = %s
                        """, (student_id, today, subject))
                       
                        existing = cursor.fetchone()
                       
                        if not existing:
                            # Mark attendance
                            cursor.execute("""
                                INSERT INTO attendance
                                (student_id, student_name, roll_number, class_name, section, enrollment, subject,
                                 marked_by, marked_at, date, time, confidence, user_id)
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                            """, (
                                student_id,
                                name,
                                roll,
                                class_name,
                                section,
                                enrollment,
                                subject,
                                current_user["username"],
                                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                today,
                                current_time,
                                student['confidence'],
                                user_id
                            ))
                            marked_count += 1
                           
                            # ✅ NEW: Add to results
                            attendance_results.append({
                                "name": name,
                                "enrollment": enrollment,
                                "confidence": student['confidence'],
                                "status": "NEWLY_MARKED",
                                "time": current_time
                            })
                           
                            current_app.logger.info(f"✅ NEW attendance marked for {name} (Confidence: {student['confidence']}%)")
                        else:
                            already_marked += 1
                           
                            # ✅ NEW: Add to results even if already marked
                            attendance_results.append({
                                "name": name,
                                "enrollment": enrollment,
                                "confidence": student['confidence'],
                                "status": "ALREADY_MARKED",
                                "time": current_time
                            })
                           
                            current_app.logger.info(f"⚠️ Attendance already marked for {name} today")
                    else:
                        current_app.logger.warning(f"❌ Student not found in database for user {user_id}: {student['enrollment']}")
                       
                except Exception as e:
                    current_app.logger.error(f"Error processing student {student.get('enrollment')}: {str(e)}")
                    continue
           
            connection.commit()
            cursor.close()
            connection.close()

        # Also save to CSV file for backup with user_id
        if marked_count > 0:
            ts = time.time()
            date_str = datetime.fromtimestamp(ts).strftime('%Y-%m-%d')
            time_str = datetime.fromtimestamp(ts).strftime('%H:%M:%S')
            Hour, Minute, Second = time_str.split(":")
           
            filename = f"user_{user_id}_{subject}_{date_str}_{Hour}-{Minute}-{Second}.csv"
            filepath = os.path.join(ATTENDANCE_DIR, filename)
           
            attendance_data = []
            for result in attendance_results:
                if result['status'] == 'NEWLY_MARKED':
                    attendance_data.append({
                        'Enrollment': result['enrollment'],
                        'Name': result['name'],
                        'Date': date_str,
                        'Time': time_str,
                        'Subject': subject,
                        'Confidence': result['confidence'],
                        'User_ID': user_id
                    })
           
            df = pd.DataFrame(attendance_data)
            df.to_csv(filepath, index=False)

        # ✅ FIXED: Clean up temp file
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except Exception as e:
            current_app.logger.warning(f"Could not delete temp file: {str(e)}")

        return jsonify({
            "success": True,
            "message": f"Attendance marked for {marked_count} students, {already_marked} already marked",
            "attendance_results": attendance_results,  # ✅ NEW: Send all results
            "recognized_students": recognized_students,
            "total_recognized": len(recognized_students),
            "newly_marked": marked_count,
            "already_marked": already_marked,
            "subject": subject,
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Face recognition attendance error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Attendance marking failed: {str(e)}"
        }),


# ============ FACE RECOGNITION TEST ENDPOINT ============

@school_bp.route("/test-face-recognition", methods=["POST"])
@authenticateToken
def test_face_recognition(current_user):
    """Test endpoint to verify face recognition without marking attendance"""
    try:
        data = request.get_json()
        image_data = data.get('image')
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        if not image_data:
            return jsonify({
                "success": False,
                "message": "No image data provided"
            }), 400

        recognized_students, message = recognize_faces(image_data, user_id)
       
        return jsonify({
            "success": True,
            "recognized_students": recognized_students,
            "message": message,
            "total_found": len(recognized_students),
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Face recognition test error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Face recognition test failed: {str(e)}"
        }), 500

# ============ ATTENDANCE MANAGEMENT ROUTES ============

@school_bp.route("/attendance/today", methods=["GET"])
@authenticateToken
def get_today_attendance(current_user):
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
       
        # ✅ UPDATE: Get today's attendance for current user only
        cursor.execute("""
            SELECT a.*, s.phone, s.email
            FROM attendance a
            LEFT JOIN students s ON a.student_id = s.id
            WHERE a.date = %s AND s.user_id = %s
            ORDER BY a.class_name, a.section, a.roll_number
        """, (today, user_id))
       
        attendance_records = cursor.fetchall()
        cursor.close()
        connection.close()

        attendance_list = []
        for record in attendance_records:
            attendance_list.append({
                "id": record['id'],
                "student_name": record['student_name'],
                "roll_number": record['roll_number'],
                "class_name": record['class_name'],
                "section": record['section'],
                "subject": record['subject'],
                "marked_by": record['marked_by'],
                "marked_at": record['marked_at'],
                "date": record['date'],
                "time": record['time'],
                "confidence": record.get('confidence', 0),
                "user_id": record.get('user_id', user_id)
            })

        return jsonify({
            "success": True,
            "attendance": attendance_list,
            "date": today,
            "total_present": len(attendance_list),
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Get attendance error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

@school_bp.route("/attendance/class/<class_name>", methods=["GET"])
@authenticateToken
def get_class_attendance(current_user, class_name):
    try:
        date = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
        section = request.args.get('section')
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
       
        # ✅ UPDATE: Build query with user_id filter
        query = """
            SELECT a.*, s.phone, s.email
            FROM attendance a
            LEFT JOIN students s ON a.student_id = s.id
            WHERE a.class_name = %s AND a.date = %s AND s.user_id = %s
        """
        params = [class_name, date, user_id]
       
        if section:
            query += " AND a.section = %s"
            params.append(section)
           
        query += " ORDER BY a.section, a.roll_number"
       
        cursor.execute(query, params)
        attendance_records = cursor.fetchall()
       
        # ✅ UPDATE: Get all students in class for current user only
        student_query = """
            SELECT id, name, roll, section, enrollment
            FROM students
            WHERE class_name = %s AND is_active = 1 AND user_id = %s
        """
        student_params = [class_name, user_id]
       
        if section:
            student_query += " AND section = %s"
            student_params.append(section)
           
        student_query += " ORDER BY section, roll"
       
        cursor.execute(student_query, student_params)
        class_students = cursor.fetchall()
        cursor.close()
        connection.close()

        # Prepare attendance data
        attendance_data = []
        present_student_ids = [record['student_id'] for record in attendance_records]
       
        for student in class_students:
            present = student['id'] in present_student_ids
            attendance_record = next((r for r in attendance_records if r['student_id'] == student['id']), None)
           
            attendance_data.append({
                "id": student['id'],
                "name": student['name'],
                "roll": student['roll'],
                "enrollment": student['enrollment'],
                "section": student['section'],
                "present": present,
                "status": "Present" if present else "Absent",
                "marked_at": attendance_record['marked_at'] if attendance_record else None,
                "confidence": attendance_record.get('confidence', 0) if attendance_record else 0,
                "user_id": user_id
            })

        return jsonify({
            "success": True,
            "class": class_name,
            "section": section,
            "date": date,
            "attendance": attendance_data,
            "total_students": len(class_students),
            "present_count": len([s for s in attendance_data if s['present']]),
            "absent_count": len([s for s in attendance_data if not s['present']]),
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Class attendance error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

# ============ MANUAL ATTENDANCE ============

@school_bp.route("/attendance/manual", methods=["POST"])
@authenticateToken
def manual_attendance(current_user):
    try:
        data = request.get_json()
        student_id = data.get('student_id')
        subject = data.get('subject', 'General')
        date = data.get('date', datetime.now().strftime("%Y-%m-%d"))
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        if not student_id:
            return jsonify({
                "success": False,
                "message": "Student ID is required"
            }), 400

        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
       
        # ✅ UPDATE: Verify student belongs to current user
        cursor.execute("""
            SELECT name, roll, class_name, section, enrollment
            FROM students
            WHERE id = %s AND user_id = %s
        """, (student_id, user_id))
       
        student = cursor.fetchone()
       
        if not student:
            cursor.close()
            connection.close()
            return jsonify({
                "success": False,
                "message": "Student not found or you don't have access"
            }), 404

        # Check if attendance already marked
        cursor.execute("""
            SELECT id FROM attendance
            WHERE student_id = %s AND date = %s AND subject = %s
        """, (student_id, date, subject))
       
        existing = cursor.fetchone()
       
        if existing:
            cursor.close()
            connection.close()
            return jsonify({
                "success": False,
                "message": "Attendance already marked for this student today"
            }), 400

        # Mark manual attendance with user_id
        cursor.execute("""
            INSERT INTO attendance
            (student_id, student_name, roll_number, class_name, section, enrollment, subject,
             marked_by, marked_at, date, time, is_manual, user_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            student_id,
            student['name'],
            student['roll'],
            student['class_name'],
            student['section'],
            student['enrollment'],
            subject,
            current_user["username"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            date,
            datetime.now().strftime("%H:%M:%S"),
            True,
            user_id
        ))

        connection.commit()
        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "message": "Manual attendance marked successfully",
            "student": {
                "id": student_id,
                "name": student['name'],
                "class": student['class_name'],
                "section": student['section'],
                "roll": student['roll'],
                "user_id": user_id
            }
        })

    except Exception as e:
        current_app.logger.error(f"Manual attendance error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

# ============ HEALTH CHECK & STATISTICS ============

@school_bp.route("/health", methods=["GET"])
def health_check():
    # Check if required directories exist
    dirs_exist = all([
        os.path.exists(TRAINING_IMAGE_DIR),
        os.path.exists(ATTENDANCE_DIR),
        os.path.exists(os.path.dirname(STUDENT_DETAILS_FILE))
    ])
   
    # Check if models are trained
    face_recognition_trained = os.path.exists(FACE_ENCODINGS_FILE)
    lbph_model_trained = os.path.exists(os.path.join(BASE_DIR, "TrainingImageLabel", "Trainner.yml"))
   
    # Count training images
    training_images = 0
    if os.path.exists(TRAINING_IMAGE_DIR):
        training_images = len([f for f in os.listdir(TRAINING_IMAGE_DIR)
                             if f.lower().endswith(('.png', '.jpg', '.jpeg'))])

    return jsonify({
        "success": True,
        "message": "School Management API is running",
        "timestamp": datetime.now().isoformat(),
        "directories_ready": dirs_exist,
        "face_recognition_trained": face_recognition_trained,
        "lbph_model_trained": lbph_model_trained,
        "training_images": training_images,
        "student_details_file": os.path.exists(STUDENT_DETAILS_FILE)
    })

@school_bp.route("/stats", methods=["GET"])
@authenticateToken
def get_stats(current_user):
    try:
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
       
        # ✅ UPDATE: Get total students for current user
        cursor.execute("""
            SELECT COUNT(*) as total FROM students
            WHERE is_active = 1 AND user_id = %s
        """, (user_id,))
        total_students = cursor.fetchone()['total']
       
        # ✅ UPDATE: Get today's attendance count for user's students
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("""
            SELECT COUNT(*) as today_count
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.date = %s AND s.user_id = %s
        """, (today, user_id))
        today_attendance = cursor.fetchone()['today_count']
       
        # ✅ UPDATE: Get classes count for current user
        cursor.execute("""
            SELECT COUNT(DISTINCT class_name) as class_count
            FROM students
            WHERE is_active = 1 AND user_id = %s
        """, (user_id,))
        class_count = cursor.fetchone()['class_count']
       
        # ✅ UPDATE: Get training images count for current user
        user_training_dir = os.path.join(TRAINING_IMAGE_DIR, f"user_{user_id}")
        training_images = 0
        if os.path.exists(user_training_dir):
            for root, dirs, files in os.walk(user_training_dir):
                for file in files:
                    if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                        training_images += 1
       
        # Check if user-specific model is trained
        face_encodings_file = os.path.join(BASE_DIR, f'face_encodings_user_{user_id}.pickle')
        face_recognition_trained = os.path.exists(face_encodings_file) or os.path.exists(FACE_ENCODINGS_FILE)
       
        lbph_model_file = os.path.join(BASE_DIR, "TrainingImageLabel", f"Trainner_user_{user_id}.yml")
        lbph_model_trained = os.path.exists(lbph_model_file) or os.path.exists(os.path.join(BASE_DIR, "TrainingImageLabel", "Trainner.yml"))

        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "stats": {
                "total_students": total_students,
                "today_attendance": today_attendance,
                "classes_count": class_count,
                "training_images": training_images,
                "face_recognition_trained": face_recognition_trained,
                "lbph_model_trained": lbph_model_trained,
                "user_id": user_id
            }
        })

    except Exception as e:
        current_app.logger.error(f"Stats error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

# ============ NEW ROUTES FOR USER-SPECIFIC OPERATIONS ============

@school_bp.route("/students/search", methods=["GET"])
@authenticateToken
def search_students(current_user):
    """Search students for current user"""
    try:
        query = request.args.get('q', '')
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        if not query:
            return jsonify({
                "success": False,
                "message": "Search query is required"
            }), 400

        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
       
        # Search students for current user only
        search_query = """
            SELECT * FROM students
            WHERE (name LIKE %s OR enrollment LIKE %s OR phone LIKE %s)
            AND is_active = 1 AND user_id = %s
            ORDER BY class_name, section, roll
        """
        search_term = f"%{query}%"
        cursor.execute(search_query, (search_term, search_term, search_term, user_id))
       
        students = cursor.fetchall()
        cursor.close()
        connection.close()

        student_list = []
        for student in students:
            student_list.append({
                "id": student['id'],
                "name": student['name'],
                "class": student['class_name'],
                "section": student['section'],
                "roll": student['roll'],
                "enrollment": student['enrollment'],
                "phone": student['phone']
            })

        return jsonify({
            "success": True,
            "students": student_list,
            "count": len(student_list),
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Search students error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

@school_bp.route("/attendance/report", methods=["GET"])
@authenticateToken
def get_attendance_report(current_user):
    """Get attendance report for current user"""
    try:
        start_date = request.args.get('start_date', (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"))
        end_date = request.args.get('end_date', datetime.now().strftime("%Y-%m-%d"))
        # ✅ CORRECTED: Use "user_id" from auth_middleware
        user_id = current_user["user_id"]
       
        db = DatabaseManager()
        connection = db.get_connection()
       
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
       
        # Get attendance report for current user
        cursor.execute("""
            SELECT
                a.date,
                COUNT(a.id) as total_present,
                s.class_name,
                s.section
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.date BETWEEN %s AND %s AND s.user_id = %s
            GROUP BY a.date, s.class_name, s.section
            ORDER BY a.date DESC
        """, (start_date, end_date, user_id))
       
        report_data = cursor.fetchall()
        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "report": report_data,
            "start_date": start_date,
            "end_date": end_date,
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Attendance report error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
    


# ============ AUTO ATTENDANCE DASHBOARD ROUTES ============

@school_bp.route("/attendance/auto-dashboard", methods=["GET"])
@authenticateToken
def auto_attendance_dashboard(current_user):
    """Get auto attendance dashboard data - SIMPLIFIED VERSION"""
    try:
        user_id = current_user["user_id"]
        date = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
        
        db = DatabaseManager()
        connection = db.get_connection()
        
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
        
        # 1. Today's auto attendance summary
        cursor.execute("""
            SELECT 
                COUNT(*) as total_auto,
                COUNT(DISTINCT student_id) as unique_students,
                AVG(confidence) as avg_confidence,
                MIN(time) as first_detection,
                MAX(time) as last_detection
            FROM attendance 
            WHERE date = %s AND is_auto = 1 AND user_id = %s
        """, (date, user_id))
        
        summary = cursor.fetchone()
        
        # 2. Auto vs Manual comparison
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN is_auto = 1 THEN 1 ELSE 0 END) as auto_count,
                SUM(CASE WHEN is_manual = 1 THEN 1 ELSE 0 END) as manual_count,
                COUNT(*) as total_attendance
            FROM attendance 
            WHERE date = %s AND user_id = %s
        """, (date, user_id))
        
        comparison = cursor.fetchone()
        
        # 3. Get user's cameras count from database (for total cameras)
        cursor.execute("""
            SELECT COUNT(*) as total_cameras
            FROM cameras 
            WHERE user_id = %s AND is_active = 1
        """, (user_id,))
        
        camera_count = cursor.fetchone()
        total_cameras = camera_count['total_cameras'] if camera_count else 0
        
        # 4. Camera-wise detection stats (from camera_face_detections table)
        cursor.execute("""
            SELECT 
                c.camera_name,
                COUNT(cfd.id) as total_detections,
                COUNT(DISTINCT cfd.enrollment) as unique_students,
                SUM(CASE WHEN a.id IS NOT NULL THEN 1 ELSE 0 END) as attendance_marked
            FROM camera_face_detections cfd
            LEFT JOIN attendance a ON cfd.enrollment = a.enrollment 
                AND DATE(cfd.detection_time) = a.date 
                AND a.user_id = cfd.user_id
                AND a.is_auto = 1
            JOIN cameras c ON cfd.camera_id = c.id
            WHERE DATE(cfd.detection_time) = %s 
                AND cfd.user_id = %s
            GROUP BY cfd.camera_id, c.camera_name
            ORDER BY total_detections DESC
        """, (date, user_id))
        
        camera_stats = cursor.fetchall()
        
        # 5. Recent auto attendance
        cursor.execute("""
            SELECT 
                a.student_name,
                a.enrollment,
                a.class_name,
                a.section,
                a.time,
                a.confidence,
                c.camera_name
            FROM attendance a
            LEFT JOIN cameras c ON a.user_id = c.user_id
            WHERE a.date = %s AND a.is_auto = 1 AND a.user_id = %s
            ORDER BY a.time DESC
            LIMIT 10
        """, (date, user_id))
        
        recent_attendance = cursor.fetchall()
        
        cursor.close()
        connection.close()

        # Convert all data to JSON serializable format
        summary_data = {
            "total_auto_attendance": int(summary['total_auto'] or 0),
            "unique_students_auto": int(summary['unique_students'] or 0),
            "average_confidence": float(summary['avg_confidence'] or 0),
            "first_detection": str(summary['first_detection'] or ''),
            "last_detection": str(summary['last_detection'] or '')
        }
        
        comparison_data = {
            "auto_count": int(comparison['auto_count'] or 0),
            "manual_count": int(comparison['manual_count'] or 0),
            "total_attendance": int(comparison['total_attendance'] or 0),
            "auto_percentage": round((int(comparison['auto_count'] or 0) / (int(comparison['total_attendance'] or 1)) * 100), 1)
        }
        
        # Convert camera stats to serializable format
        camera_stats_data = []
        for cam in camera_stats:
            camera_stats_data.append({
                "camera_name": str(cam['camera_name'] or ''),
                "total_detections": int(cam['total_detections'] or 0),
                "unique_students": int(cam['unique_students'] or 0),
                "attendance_marked": int(cam['attendance_marked'] or 0)
            })
        
        # Convert recent attendance to serializable format
        recent_attendance_data = []
        for record in recent_attendance:
            recent_attendance_data.append({
                "student_name": str(record['student_name'] or ''),
                "enrollment": str(record['enrollment'] or ''),
                "class_name": str(record['class_name'] or ''),
                "section": str(record['section'] or ''),
                "time": str(record['time'] or ''),
                "confidence": float(record['confidence'] or 0),
                "camera_name": str(record['camera_name'] or 'Unknown Camera')
            })

        return jsonify({
            "success": True,
            "dashboard": {
                "date": date,
                "summary": summary_data,
                "comparison": comparison_data,
                "camera_stats": camera_stats_data,
                "recent_attendance": recent_attendance_data,
                "total_cameras": total_cameras
                # Note: active_cameras_count frontend se calculate hoga
            },
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Auto dashboard error: {str(e)}")
        return jsonify({
            "success": False,
            "message": f"Auto dashboard error: {str(e)}"
        }), 500

@school_bp.route("/attendance/auto-detections/<enrollment>", methods=["GET"])
@authenticateToken
def get_student_auto_detections(current_user, enrollment):
    """Get auto detection history for a specific student"""
    try:
        user_id = current_user["user_id"]
        
        db = DatabaseManager()
        connection = db.get_connection()
        
        if not connection:
            return jsonify({
                "success": False,
                "message": "Database connection failed"
            }), 500

        cursor = connection.cursor(dictionary=True)
        
        # Get student details
        cursor.execute("""
            SELECT name, class_name, section, roll 
            FROM students 
            WHERE enrollment = %s AND user_id = %s AND is_active = 1
        """, (enrollment, user_id))
        
        student = cursor.fetchone()
        
        if not student:
            return jsonify({
                "success": False,
                "message": "Student not found"
            }), 404
        
        # Get auto detection history
        cursor.execute("""
            SELECT 
                a.date,
                a.time,
                a.confidence,
                cfd.camera_name,
                cfd.detection_time
            FROM attendance a
            LEFT JOIN camera_face_detections cfd ON a.enrollment = cfd.enrollment 
                AND DATE(a.date) = DATE(cfd.detection_time)
            WHERE a.enrollment = %s AND a.user_id = %s AND a.is_auto = 1
            ORDER BY a.date DESC, a.time DESC
            LIMIT 20
        """, (enrollment, user_id))
        
        detections = cursor.fetchall()
        
        cursor.close()
        connection.close()

        return jsonify({
            "success": True,
            "student": student,
            "detections": detections,
            "total_detections": len(detections),
            "user_id": user_id
        })

    except Exception as e:
        current_app.logger.error(f"Student detections error: {str(e)}")
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500