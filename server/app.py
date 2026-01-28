from flask import Flask, jsonify
from flask_cors import CORS
from config import Config

# Import blueprints
from login.routes import login_bp
from intrusion_detection import detection_bp
from school_management.routes import school_bp  
# from people_count.routes import people_bp
from school_management.camera_routes import camera_bp, initialize_camera_system
from school_management.entry_exit_bp import entry_exit_bp
from ppe_detection.routes import ppe_bp, initialize_ppe_system
from fight_detection.routes import fight_bp
from ear_detection.routes import earphone_bp  # Add this line

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)  # Allow all origins for API routes
app.config.from_object(Config)

# Register blueprints
app.register_blueprint(login_bp, url_prefix="/api")
app.register_blueprint(detection_bp, url_prefix="/api/intrusion")
app.register_blueprint(school_bp, url_prefix='/api/school') 
# app.register_blueprint(people_bp, url_prefix="/api/people")
app.register_blueprint(camera_bp, url_prefix='/api/school')
app.register_blueprint(entry_exit_bp, url_prefix='/api/entry-exit')
app.register_blueprint(ppe_bp, url_prefix="/api/ppe")
app.register_blueprint(fight_bp, url_prefix="/api/fight")
app.register_blueprint(earphone_bp, url_prefix="/api/earphone")  # Add this line


@app.route('/')
def home():
    return jsonify({"message": "Stable Camera System API Running"})

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 ADVANCED MULTI-CAMERA INTRUSION DETECTION SYSTEM")
    print("🎧 EARPHONE DETECTION SYSTEM ADDED")  # Update this line
    print("🥊 FIGHT DETECTION SYSTEM ADDED")
    print("📹 Features:")
    print("   • Person detection using YOLO")
    print("   • Person tracking with ID assignment")
    print("   • Pair-wise interaction checking")
    print("   • Aggressive motion analysis")
    print("   • Temporal confirmation across frames")
    print("   • Support for IRREGULAR restricted areas (not just rectangles)")
    print("   • Draw any shape: circle, freehand, polygon")
    print("   • Real-time motion detection in custom shapes")
    print("   • Multiple RTSP camera support")
    print("   • Individual alarm controls per camera")
    print("   • Earphone/Headphone detection with PTZ auto-zoom")  # Add this
    print("=" * 60)
    
    # Initialize camera system
    initialize_camera_system()

    # Initialize YOLO model
    # init_yolo_model()
    
    print("✅ Camera system initialized")
    print("🌐 Server starting on http://localhost:5000")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)