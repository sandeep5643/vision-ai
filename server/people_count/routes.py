# from flask import Blueprint, request, jsonify, Response
# import cv2
# import threading
# import time
# import base64
# import os
# from datetime import datetime
# import uuid
# from login.auth_middleware import authenticateToken
# from database.db_manager import DatabaseManager
# from .people_counter import PeopleCounter

# people_bp = Blueprint('people_bp', __name__)

# # Global variables
# people_counter = PeopleCounter()
# is_counting = False
# current_frame = None
# frame_lock = threading.Lock()
# current_session_id = None
# current_location = 'main-entrance'

# # Database configuration
# UPLOAD_FOLDER = 'static/people_counting'
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# def get_db_connection():
#     """Get database connection using your existing DatabaseManager"""
#     try:
#         db = DatabaseManager()
#         return db.get_connection()
#     except Exception as e:
#         print(f"Database connection error: {e}")
#         return None

# def save_session_start(location, user_id, username):
#     """Save new counting session to database"""
#     global current_session_id
    
#     try:
#         connection = get_db_connection()
#         if not connection:
#             print("❌ Database connection failed")
#             return False
        
#         cursor = connection.cursor()
        
#         current_session_id = f"PEOPLE_COUNT_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
#         query = """
#         INSERT INTO people_counting_sessions 
#         (session_id, location, start_time, status, user_id, username)
#         VALUES (%s, %s, %s, %s, %s, %s)
#         """
        
#         cursor.execute(query, (
#             current_session_id,
#             location,
#             datetime.now(),
#             'active',
#             user_id,
#             username
#         ))
        
#         connection.commit()
#         cursor.close()
#         connection.close()
        
#         print(f"✅ Counting session started: {current_session_id} by {username}")
#         return True
        
#     except Exception as e:
#         print(f"❌ Error saving session start: {e}")
#         return False

# def update_session_stats(entered, exited, current_inside, total_traffic):
#     """Update counting statistics in database"""
#     global current_session_id
    
#     if not current_session_id:
#         return False
    
#     try:
#         connection = get_db_connection()
#         if not connection:
#             return False
        
#         cursor = connection.cursor()
        
#         query = """
#         UPDATE people_counting_sessions 
#         SET total_entered = %s, total_exited = %s, current_inside = %s, total_traffic = %s
#         WHERE session_id = %s AND status = 'active'
#         """
        
#         cursor.execute(query, (
#             entered,
#             exited,
#             current_inside,
#             total_traffic,
#             current_session_id
#         ))
        
#         connection.commit()
#         cursor.close()
#         connection.close()
        
#         return True
        
#     except Exception as e:
#         print(f"❌ Error updating session stats: {e}")
#         return False

# def save_session_end():
#     """Mark counting session as completed"""
#     global current_session_id
    
#     if not current_session_id:
#         return False
    
#     try:
#         connection = get_db_connection()
#         if not connection:
#             return False
        
#         cursor = connection.cursor()
        
#         # Get final stats
#         counts = people_counter.get_counts()
        
#         query = """
#         UPDATE people_counting_sessions 
#         SET end_time = %s, status = 'completed',
#             total_entered = %s, total_exited = %s, 
#             current_inside = %s, total_traffic = %s
#         WHERE session_id = %s AND status = 'active'
#         """
        
#         cursor.execute(query, (
#             datetime.now(),
#             counts['entered'],
#             counts['exited'],
#             counts['current_inside'],
#             counts['total_count'],
#             current_session_id
#         ))
        
#         connection.commit()
#         cursor.close()
#         connection.close()
        
#         print(f"✅ Counting session completed: {current_session_id}")
#         return True
        
#     except Exception as e:
#         print(f"❌ Error saving session end: {e}")
#         return False

# def live_counting(user_id, username, location):
#     """Live video processing thread"""
#     global is_counting, current_frame, people_counter
    
#     # Initialize camera
#     cap = cv2.VideoCapture(0)  # 0 for default camera
    
#     if not cap.isOpened():
#         print("❌ Error: Could not open camera")
#         return
    
#     # Set camera resolution
#     cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
#     cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
#     print(f"✅ Live people counting started by {username} at {location}...")
    
#     # Save session start to database
#     if not save_session_start(location, user_id, username):
#         print("❌ Failed to save session to database")
    
#     last_update_time = time.time()
#     update_interval = 5  # Update database every 5 seconds
    
#     try:
#         while is_counting:
#             ret, frame = cap.read()
#             if not ret:
#                 print("❌ Failed to grab frame")
#                 break
            
#             # Process frame for people detection
#             try:
#                 processed_frame, current_count = people_counter.process_frame(frame)
                
#                 # Store current frame for API access
#                 with frame_lock:
#                     # Encode frame to JPEG
#                     _, buffer = cv2.imencode('.jpg', processed_frame)
#                     current_frame = buffer.tobytes()
                
#                 # Update database stats periodically
#                 current_time = time.time()
#                 if current_time - last_update_time >= update_interval:
#                     counts = people_counter.get_counts()
#                     update_session_stats(
#                         counts['entered'],
#                         counts['exited'],
#                         counts['current_inside'],
#                         counts['total_count']
#                     )
#                     last_update_time = current_time
                    
#             except Exception as e:
#                 print(f"❌ Error processing frame: {e}")
#                 continue
            
#             # Small delay for ~15 FPS
#             time.sleep(0.066)
    
#     except Exception as e:
#         print(f"❌ Error in live counting: {e}")
    
#     finally:
#         # Save final stats to database
#         save_session_end()
        
#         cap.release()
#         cv2.destroyAllWindows()
#         print(f"🛑 Live people counting stopped for session: {current_session_id}")

# @people_bp.route('/start_live', methods=['POST'])
# @authenticateToken
# def start_live_counting(current_user):
#     """Start live people counting"""
#     global is_counting, current_location
    
#     if is_counting:
#         return jsonify({
#             "status": "error", 
#             "message": "Counting already in progress"
#         })
    
#     # Get location from request if provided
#     data = request.get_json() or {}
#     current_location = data.get('location', 'main-entrance')
    
#     is_counting = True
    
#     # Start counting thread with user information
#     thread = threading.Thread(
#         target=live_counting, 
#         args=(
#             current_user["user_id"], 
#             current_user["username"], 
#             current_location
#         )
#     )
#     thread.daemon = True
#     thread.start()
    
#     return jsonify({
#         "status": "success",
#         "message": "Live people counting started",
#         "data": {
#             "is_running": True,
#             "session_id": current_session_id,
#             "location": current_location,
#             "started_by": current_user["username"]
#         }
#     })

# @people_bp.route('/stop_live', methods=['POST'])
# @authenticateToken
# def stop_live_counting(current_user):
#     """Stop live people counting"""
#     global is_counting
    
#     if not is_counting:
#         return jsonify({
#             "status": "error",
#             "message": "No active counting session"
#         })
    
#     is_counting = False
    
#     # Give some time for the thread to clean up
#     time.sleep(1)
    
#     final_stats = people_counter.get_counts()
    
#     return jsonify({
#         "status": "success",
#         "message": "Live people counting stopped",
#         "data": {
#             "is_running": False,
#             "session_id": current_session_id,
#             "final_stats": final_stats,
#             "stopped_by": current_user["username"]
#         }
#     })

# @people_bp.route('/live_feed')
# def live_feed():
#     """Live video feed with people detection"""
#     def generate():
#         while is_counting:
#             with frame_lock:
#                 if current_frame is not None:
#                     yield (b'--frame\r\n'
#                            b'Content-Type: image/jpeg\r\n\r\n' + 
#                            current_frame + b'\r\n')
#             time.sleep(0.066)
    
#     return Response(generate(), 
#                     mimetype='multipart/x-mixed-replace; boundary=frame')

# @people_bp.route('/stats')
# @authenticateToken
# def get_stats(current_user):
#     """Get current counting statistics"""
#     counts = people_counter.get_counts()
    
#     # Update database with latest stats
#     if is_counting and current_session_id:
#         update_session_stats(
#             counts['entered'],
#             counts['exited'],
#             counts['current_inside'],
#             counts['total_count']
#         )
    
#     return jsonify({
#         "status": "success",
#         "data": {
#             "counting_active": is_counting,
#             "session_id": current_session_id,
#             "location": current_location,
#             "counts": counts,
#             "user": {
#                 "user_id": current_user["user_id"],
#                 "username": current_user["username"]
#             }
#         }
#     })

# @people_bp.route('/reset', methods=['POST'])
# @authenticateToken
# def reset_counts(current_user):
#     """Reset all counts"""
#     people_counter.reset_counts()
    
#     return jsonify({
#         "status": "success",
#         "message": "All counts reset to zero",
#         "data": people_counter.get_counts(),
#         "reset_by": current_user["username"]
#     })

# @people_bp.route('/test_camera')
# @authenticateToken
# def test_camera(current_user):
#     """Test camera connection"""
#     cap = cv2.VideoCapture(0)
    
#     if cap.isOpened():
#         ret, frame = cap.read()
#         cap.release()
        
#         if ret:
#             return jsonify({
#                 "status": "success",
#                 "message": "Camera is working properly",
#                 "tested_by": current_user["username"]
#             })
    
#     return jsonify({
#         "status": "error",
#         "message": "Camera not available"
#     })

# @people_bp.route('/history', methods=['GET'])
# @authenticateToken
# def get_counting_history(current_user):
#     """Get counting session history for current user"""
#     try:
#         connection = get_db_connection()
#         if not connection:
#             return jsonify({
#                 "status": "error",
#                 "message": "Database connection failed"
#             }), 500

#         cursor = connection.cursor(dictionary=True)
        
#         # Get only current user's sessions
#         cursor.execute("""
#             SELECT * FROM people_counting_sessions 
#             WHERE user_id = %s 
#             ORDER BY start_time DESC 
#             LIMIT 50
#         """, (current_user["user_id"],))
        
#         sessions = cursor.fetchall()
#         cursor.close()
#         connection.close()

#         # Format data properly
#         formatted_sessions = []
#         for session in sessions:
#             # Convert datetime objects to strings
#             start_time = session['start_time']
#             end_time = session['end_time']
#             created_at = session.get('created_at')
            
#             formatted_session = {
#                 "id": session['id'],
#                 "session_id": session['session_id'],
#                 "location": session['location'],
#                 "start_time": start_time.isoformat() if start_time else None,
#                 "end_time": end_time.isoformat() if end_time else None,
#                 "total_entered": session['total_entered'],
#                 "total_exited": session['total_exited'],
#                 "current_inside": session['current_inside'],
#                 "total_traffic": session['total_traffic'],
#                 "status": session['status'],
#                 "user_id": session['user_id'],
#                 "username": session['username'],
#                 "created_at": created_at.isoformat() if created_at else None
#             }
#             formatted_sessions.append(formatted_session)

#         return jsonify({
#             "status": "success",
#             "data": {
#                 "sessions": formatted_sessions,
#                 "total_count": len(formatted_sessions)
#             },
#             "message": f"Found {len(formatted_sessions)} counting sessions"
#         })
        
#     except Exception as e:
#         print(f"Database error: {e}")
#         return jsonify({
#             "status": "error",
#             "message": f"Failed to fetch history: {str(e)}"
#         }), 500

# @people_bp.route('/session/<session_id>', methods=['GET'])
# @authenticateToken
# def get_session_details(current_user, session_id):
#     """Get details of a specific counting session"""
#     try:
#         connection = get_db_connection()
#         if not connection:
#             return jsonify({
#                 "status": "error",
#                 "message": "Database connection failed"
#             }), 500

#         cursor = connection.cursor(dictionary=True)
        
#         # Get session details (only for current user)
#         cursor.execute("""
#             SELECT * FROM people_counting_sessions 
#             WHERE session_id = %s AND user_id = %s
#         """, (session_id, current_user["user_id"]))
        
#         session = cursor.fetchone()
#         cursor.close()
#         connection.close()

#         if not session:
#             return jsonify({
#                 "status": "error",
#                 "message": "Session not found"
#             }), 404

#         # Format session data
#         formatted_session = {
#             "id": session['id'],
#             "session_id": session['session_id'],
#             "location": session['location'],
#             "start_time": session['start_time'].isoformat() if session['start_time'] else None,
#             "end_time": session['end_time'].isoformat() if session['end_time'] else None,
#             "total_entered": session['total_entered'],
#             "total_exited": session['total_exited'],
#             "current_inside": session['current_inside'],
#             "total_traffic": session['total_traffic'],
#             "status": session['status'],
#             "user_id": session['user_id'],
#             "username": session['username'],
#             "duration": None
#         }

#         # Calculate duration if session is completed
#         if session['start_time'] and session['end_time']:
#             duration = session['end_time'] - session['start_time']
#             formatted_session['duration'] = str(duration)

#         return jsonify({
#             "status": "success",
#             "data": formatted_session
#         })
        
#     except Exception as e:
#         print(f"Database error: {e}")
#         return jsonify({
#             "status": "error",
#             "message": f"Failed to fetch session details: {str(e)}"
#         }), 500

# @people_bp.route('/user_sessions', methods=['GET'])
# @authenticateToken
# def get_user_sessions(current_user):
#     """Get all people counting sessions for current user"""
#     try:
#         connection = get_db_connection()
#         if not connection:
#             return jsonify({
#                 "status": "error",
#                 "message": "Database connection failed"
#             }), 500

#         cursor = connection.cursor(dictionary=True)
        
#         # Get current user's sessions
#         cursor.execute("""
#             SELECT * FROM people_counting_sessions 
#             WHERE user_id = %s 
#             ORDER BY created_at DESC
#         """, (current_user["user_id"],))
        
#         sessions = cursor.fetchall()
#         cursor.close()
#         connection.close()

#         # Format sessions data
#         formatted_sessions = []
#         for session in sessions:
#             formatted_session = {
#                 "id": session['id'],
#                 "session_id": session['session_id'],
#                 "location": session['location'],
#                 "start_time": session['start_time'].isoformat() if session['start_time'] else None,
#                 "end_time": session['end_time'].isoformat() if session['end_time'] else None,
#                 "total_entered": session['total_entered'],
#                 "total_exited": session['total_exited'],
#                 "current_inside": session['current_inside'],
#                 "total_traffic": session['total_traffic'],
#                 "status": session['status'],
#                 "created_at": session['created_at'].isoformat() if session['created_at'] else None,
#                 "user_id": session['user_id'],
#                 "username": session['username']
#             }
#             formatted_sessions.append(formatted_session)

#         return jsonify({
#             "status": "success",
#             "data": formatted_sessions,
#             "message": f"Found {len(formatted_sessions)} sessions for user {current_user['username']}"
#         })
        
#     except Exception as e:
#         print(f"Database error: {e}")
#         return jsonify({
#             "status": "error",
#             "message": f"Failed to fetch user sessions: {str(e)}"
#         }), 500
    
# @people_bp.route('/current_status')
# @authenticateToken
# def get_current_status(current_user):
#     """Get current counting system status"""
#     counts = people_counter.get_counts()
    
#     return jsonify({
#         "status": "success",
#         "data": {
#             "counting_active": is_counting,
#             "current_session_id": current_session_id,
#             "current_location": current_location,
#             "current_counts": counts,
#             "camera_available": True,  # You can enhance this with actual camera check
#             "system_status": "operational",
#             "user": {
#                 "user_id": current_user["user_id"],
#                 "username": current_user["username"]
#             }
#         }
#     })