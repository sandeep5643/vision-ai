# # test_face_recognition.py
# import os
# import pickle
# import face_recognition

# BASE_DIR = "C:/wamp64/www/vision ai/server/school_management"
# MODEL_FILE = os.path.join(BASE_DIR, "face_encodings_user_4.pickle")

# # Check if model exists
# if os.path.exists(MODEL_FILE):
#     print(f"✅ Model file exists: {MODEL_FILE}")
    
#     with open(MODEL_FILE, 'rb') as f:
#         data = pickle.load(f)
    
#     print(f"📊 Model contains:")
#     print(f"  - {len(data.get('enc', []))} face encodings")
#     print(f"  - {len(set(data.get('names', [])))} unique names")
#     print(f"  - {len(set(data.get('enrollments', [])))} unique enrollments")
    
#     # List all students in model
#     print("\n👤 Students in model:")
#     names = data.get('names', [])
#     enrollments = data.get('enrollments', [])
    
#     unique_students = {}
#     for name, enrollment in zip(names, enrollments):
#         if enrollment not in unique_students:
#             unique_students[enrollment] = name
    
#     for enrollment, name in unique_students.items():
#         print(f"  - {name} ({enrollment})")
# else:
#     print(f"❌ Model file NOT found: {MODEL_FILE}")
    
#     # Check training directory
#     training_dir = os.path.join(BASE_DIR, "TrainingImage", "user_4")
#     if os.path.exists(training_dir):
#         print(f"\n📁 Training directory exists: {training_dir}")
#         for root, dirs, files in os.walk(training_dir):
#             for dir in dirs:
#                 student_dir = os.path.join(root, dir)
#                 images = [f for f in os.listdir(student_dir) 
#                          if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
#                 print(f"  - {dir}: {len(images)} images")



# test_recognition.py
# import pickle
# import face_recognition
# import numpy as np
# import os

# BASE_DIR = "C:/wamp64/www/vision ai/server/school_management"
# MODEL_FILE = os.path.join(BASE_DIR, "face_encodings_user_4.pickle")

# print("🔍 Loading model...")
# with open(MODEL_FILE, 'rb') as f:
#     data = pickle.load(f)

# known_encodings = data["enc"]
# known_names = data["names"]
# known_enrollments = data["enrollments"]

# print(f"✅ Loaded {len(known_encodings)} face encodings")
# print(f"📊 Students: {set(zip(known_names, known_enrollments))}")

# # Test with one of Sandeep's training images
# training_dir = os.path.join(BASE_DIR, "TrainingImage", "user_4", "12D8907")
# image_files = [f for f in os.listdir(training_dir) if f.endswith('.jpg')]

# if image_files:
#     test_image = os.path.join(training_dir, image_files[0])
#     print(f"\n🔍 Testing recognition with: {test_image}")
    
#     # Load test image
#     test_image = face_recognition.load_image_file(test_image)
    
#     # Get face encoding
#     face_encodings = face_recognition.face_encodings(test_image)
    
#     if face_encodings:
#         test_encoding = face_encodings[0]
        
#         # Compare with known faces
#         matches = face_recognition.compare_faces(known_encodings, test_encoding, tolerance=0.6)
#         face_distances = face_recognition.face_distance(known_encodings, test_encoding)
        
#         if True in matches:
#             best_match_index = np.argmin(face_distances)
#             confidence = (1 - face_distances[best_match_index]) * 100
            
#             print(f"✅ RECOGNIZED: {known_names[best_match_index]}")
#             print(f"   Enrollment: {known_enrollments[best_match_index]}")
#             print(f"   Confidence: {confidence:.2f}%")
#             print(f"   Distance: {face_distances[best_match_index]:.4f}")
#         else:
#             print("❌ NO MATCH FOUND (even with training image!)")
#     else:
#         print("❌ No face found in test image")
# else:
#     print("❌ No training images found")




# test_standalone_recognition.py
import requests
import base64
import json

# Test with one of Sandeep's training images
image_path = "C:/wamp64/www/vision ai/server/school_management/TrainingImage/user_4/12D8907/Sandeep Kumar Pandit_12D8907_1.jpg"

with open(image_path, "rb") as f:
    image_base64 = base64.b64encode(f.read()).decode('utf-8')

# Test the standalone recognition endpoint
response = requests.post(
    "http://localhost:5000/api/school/test-standalone-recognition",
    headers={"Content-Type": "application/json"},
    json={
        "image": f"data:image/jpeg;base64,{image_base64}",
        "user_id": 4
    }
)

print("Status:", response.status_code)
print("Response:", json.dumps(response.json(), indent=2))