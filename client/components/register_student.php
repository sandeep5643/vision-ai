<!-- components/register_student.php -->
<!-- Register Student Content -->
<div id="register-student-content" class="page-content">
    <div class="container-fluid pt-4 px-4">
        <div class="row g-4">
            <div class="col-12">
                <div class="bg-light rounded p-4">
                    <h2 class="mb-4">
                        <i class="fa fa-user-plus me-2"></i>Register New Student
                    </h2>
                    
                    <form id="studentRegistrationForm">
                        <div class="row">
                            <div class="col-md-6">
                                <div class="mb-3">
                                    <label for="studentName" class="form-label">Full Name *</label>
                                    <input type="text" class="form-control" id="studentName" required>
                                </div>
                                
                                <div class="mb-3">
                                    <label for="studentClass" class="form-label">Class *</label>
                                    <select class="form-control" id="studentClass" required>
                                        <option value="">Select Class</option>
                                        <option value="1">Class 1</option>
                                        <option value="2">Class 2</option>
                                        <option value="3">Class 3</option>
                                        <option value="4">Class 4</option>
                                        <option value="5">Class 5</option>
                                        <option value="6">Class 6</option>
                                        <option value="7">Class 7</option>
                                        <option value="8">Class 8</option>
                                        <option value="9">Class 9</option>
                                        <option value="10">Class 10</option>
                                        <option value="11">Class 11</option>
                                        <option value="12">Class 12</option>
                                    </select>
                                </div>
                                
                                <div class="mb-3">
                                    <label for="studentSection" class="form-label">Section</label>
                                    <select class="form-control" id="studentSection">
                                        <option value="A">A</option>
                                        <option value="B">B</option>
                                        <option value="C">C</option>
                                        <option value="D">D</option>
                                    </select>
                                </div>
                            </div>
                            
                            <div class="col-md-6">
                                <div class="mb-3">
                                    <label for="studentRoll" class="form-label">Roll Number *</label>
                                    <input type="number" class="form-control" id="studentRoll" required>
                                </div>
                                
                                <div class="mb-3">
                                    <label for="studentPhone" class="form-label">Phone Number</label>
                                    <input type="tel" class="form-control" id="studentPhone">
                                </div>
                                
                                <div class="mb-3">
                                    <label for="studentEmail" class="form-label">Email Address</label>
                                    <input type="email" class="form-control" id="studentEmail">
                                </div>
                            </div>
                        </div>
                        
                        <!-- Face Registration Section -->
                        <div class="row mb-4">
                            <div class="col-12">
                                <div class="border rounded p-4 bg-white">
                                    <h5 class="mb-3">
                                        <i class="fa fa-camera me-2"></i>Face Registration (30 Images Recommended)
                                    </h5>
                                    
                                    <div class="row">
                                        <div class="col-md-6">
                                            <!-- Camera Preview -->
                                            <div class="camera-container mb-3 position-relative">
                                                <!-- Camera Placeholder - Default Visible -->
                                                <div class="camera-placeholder border rounded bg-light d-flex align-items-center justify-content-center" 
                                                     style="height: 400px;" id="cameraPlaceholder">
                                                    <div class="text-center text-muted">
                                                        <i class="fa fa-camera fa-3x mb-2"></i>
                                                        <p>Camera not started</p>
                                                    </div>
                                                </div>
                                                
                                                <!-- Video Element - Hidden by Default -->
                                                <video id="faceVideo" width="100%" height="300" autoplay muted 
                                                       class="border rounded position-absolute top-0 start-0 w-100 h-100" style="display: none;"></video>
                                                <canvas id="faceCanvas" class="d-none"></canvas>
                                                <div class="camera-overlay" style="display: none;"></div>
                                            </div>
                                            
                                            <!-- Camera Controls -->
                                            <div class="camera-controls text-center mb-2">
                                                <button type="button" class="btn btn-outline-primary me-2" id="startCamera">
                                                    <i class="fa fa-play me-1"></i>Start Camera
                                                </button>
                                                <button type="button" class="btn btn-outline-danger me-2" id="stopCamera" disabled>
                                                    <i class="fa fa-stop me-1"></i>Stop Camera
                                                </button>
                                                <button type="button" class="btn btn-success" id="captureFace" disabled>
                                                    <i class="fa fa-camera me-1"></i>Capture Face
                                                </button>
                                                <button type="button" class="btn btn-info" id="autoCaptureBtn" disabled>
                                                    <i class="fa fa-sync me-1"></i>Auto Capture (30)
                                                </button>
                                            </div>

                                            <!-- Progress Bar -->
                                            <div class="progress mb-3" style="display: none;" id="captureProgressContainer">
                                                <div class="progress-bar progress-bar-striped progress-bar-animated" 
                                                     id="captureProgress" role="progressbar" style="width: 0%">
                                                    <span id="progressText">0/30</span>
                                                </div>
                                            </div>
                                        </div>
                                        
                                        <div class="col-md-6">
                                            <!-- Captured Faces Preview -->
                                            <div class="captured-faces">
                                                <h6 class="mb-3">
                                                    Captured Face Images 
                                                    <span class="badge bg-primary" id="captureCount">0/30</span>
                                                </h6>
                                                <div class="captured-scroll-container" style="max-height: 200px; overflow-y: auto;">
                                                    <div class="row g-2" id="capturedFacesContainer">
                                                        <div class="col-12">
                                                            <div class="border rounded p-3 text-center bg-light">
                                                                <p class="text-muted mb-0">No faces captured yet</p>
                                                                <small class="text-muted">Capture 30 images for best accuracy</small>
                                                            </div>
                                                        </div>
                                                    </div>
                                                </div>
                                                
                                                <!-- Face Capture Instructions -->
                                                <div class="mt-3 p-3 bg-info bg-opacity-10 rounded">
                                                    <h6><i class="fa fa-info-circle me-1"></i>Instructions for 30 Images:</h6>
                                                    <ul class="small mb-0">
                                                        <li><strong>Front (5 images):</strong> Look straight at camera</li>
                                                        <li><strong>Left angles (5 images):</strong> Turn head slightly left</li>
                                                        <li><strong>Right angles (5 images):</strong> Turn head slightly right</li>
                                                        <li><strong>Up/Down (5 images):</strong> Look up and down slightly</li>
                                                        <li><strong>Expressions (5 images):</strong> Smile, neutral, different expressions</li>
                                                        <li><strong>Lighting (5 images):</strong> Different lighting conditions</li>
                                                    </ul>
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                    
                                    <!-- Face Data (Hidden) -->
                                    <input type="hidden" id="faceData" name="faceData">
                                    <input type="hidden" id="faceImages" name="faceImages">
                                </div>
                            </div>
                        </div>
                        
                        <!-- Auto Train Option -->
                        <div class="row mb-4">
                            <div class="col-12">
                                <div class="alert alert-info">
                                    <div class="form-check">
                                        <input class="form-check-input" type="checkbox" id="autoTrainModel" checked>
                                        <label class="form-check-label" for="autoTrainModel">
                                            <i class="fa fa-brain me-1"></i><strong>Automatically train face recognition model after registration</strong>
                                        </label>
                                    </div>
                                    <small class="text-muted mt-2 d-block">
                                        This will update the face recognition model with the new student's images for better attendance accuracy.
                                    </small>
                                </div>
                            </div>
                        </div>
                        
                        <div class="mb-3">
                            <label for="studentAddress" class="form-label">Address</label>
                            <textarea class="form-control" id="studentAddress" rows="3"></textarea>
                        </div>
                        
                        <div class="d-grid gap-2 d-md-flex justify-content-md-end">
                            <button type="reset" class="btn btn-secondary me-md-2" id="resetForm">
                                <i class="fa fa-redo me-1"></i>Reset
                            </button>
                            <button type="submit" class="btn btn-primary" id="submitBtn" disabled>
                                <i class="fa fa-save me-1"></i>Register Student
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- TensorFlow.js and Face Detection Libraries -->
<script src="https://cdn.jsdelivr.net/npm/@tensorflow/tfjs@3.18.0/dist/tf.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/@tensorflow-models/face-landmarks-detection@0.0.1/dist/face-landmarks-detection.min.js"></script>

<style>
.captured-face-img {
    width: 100%;
    height: 80px;
    object-fit: cover;
    border: 2px solid #dee2e6;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.3s ease;
}

.captured-face-img:hover {
    border-color: #0d6efd;
    transform: scale(1.05);
}

.captured-face-img.active {
    border-color: #198754;
    border-width: 3px;
}

.face-capture-count {
    position: absolute;
    top: -8px;
    right: -8px;
    background: #198754;
    color: white;
    border-radius: 50%;
    width: 24px;
    height: 24px;
    font-size: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
}

.camera-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    border: 3px solid #198754;
    border-radius: 8px;
    pointer-events: none;
    z-index: 10;
}

.face-detected .camera-overlay {
    border-color: #198754;
    background: rgba(25, 135, 84, 0.1);
}

.no-face-detected .camera-overlay {
    border-color: #dc3545;
    background: rgba(220, 53, 69, 0.1);
}

.camera-container.face-detected .camera-overlay,
.camera-container.no-face-detected .camera-overlay {
    display: block !important;
}

/* Camera Container Styling */
.camera-container {
    min-height: 300px;
    position: relative;
}

.camera-placeholder {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 1;
}

#faceVideo {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    z-index: 2;
    object-fit: cover;
}

.captured-scroll-container {
    border: 1px solid #dee2e6;
    border-radius: 4px;
    padding: 10px;
    background: #f8f9fa;
}

.progress {
    height: 25px;
}

.progress-bar {
    font-weight: bold;
}

.auto-capture-active {
    animation: pulse 1.5s infinite;
}

.camera-controls {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 4px;

    padding-left: 10px;   /* 🔥 LEFT GAP */
    padding-right: 10px;

    margin-left: 100px;
}


/* Desktop & Tablet */
.camera-controls button {
    min-width: 10px;
    flex: 1 0 25%;
}

@media (max-width: 576px) {
    .camera-controls {
        padding-left: 12px;
        padding-right: 12px;
    }
}


@keyframes pulse {
    0% {
        box-shadow: 0 0 0 0 rgba(13, 110, 253, 0.7);
    }
    70% {
        box-shadow: 0 0 0 10px rgba(13, 110, 253, 0);
    }
    100% {
        box-shadow: 0 0 0 0 rgba(13, 110, 253, 0);
    }
}
</style>

<script>
// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('📚 Register Student Component Loaded');
    
    // Face Recognition Variables
    let faceModel = null;
    let isCameraActive = false;
    let stream = null;
    let capturedFaces = [];
    let faceDetectionInterval = null;
    let autoCaptureInterval = null;
    let isAutoCapturing = false;
    let autoCaptureCounter = 0;
    const TARGET_IMAGES = 30;
    const AUTO_CAPTURE_DELAY = 1000; // 1 second between captures
    
    // DOM Elements
    const videoElement = document.getElementById('faceVideo');
    const canvasElement = document.getElementById('faceCanvas');
    const cameraPlaceholder = document.getElementById('cameraPlaceholder');
    const startCameraBtn = document.getElementById('startCamera');
    const stopCameraBtn = document.getElementById('stopCamera');
    const captureFaceBtn = document.getElementById('captureFace');
    const autoCaptureBtn = document.getElementById('autoCaptureBtn');
    const capturedFacesContainer = document.getElementById('capturedFacesContainer');
    const faceDataInput = document.getElementById('faceData');
    const faceImagesInput = document.getElementById('faceImages');
    const resetFormBtn = document.getElementById('resetForm');
    const cameraContainer = document.querySelector('.camera-container');
    const captureProgressContainer = document.getElementById('captureProgressContainer');
    const captureProgress = document.getElementById('captureProgress');
    const progressText = document.getElementById('progressText');
    const captureCount = document.getElementById('captureCount');

    // Check authentication
    function getAuthToken() {
        const token = localStorage.getItem('authToken');
        if (!token) {
            console.error('❌ No authentication token found');
            window.location.href = 'login.php';
            return null;
        }
        return token;
    }

    // Authentication check
    const token = getAuthToken();
    if (!token) {
        return;
    }
    
    // Get user info
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    console.log(`✅ User authenticated: ${user.username} (ID: ${user.user_id})`);

    // Initialize Face Detection Model
    async function initializeFaceDetection() {
        try {
            console.log('🔄 Loading face detection model...');
            startCameraBtn.innerHTML = '<i class="fa fa-spinner fa-spin me-1"></i>Loading Model...';
            startCameraBtn.disabled = true;
            
            // Load face detection model
            faceModel = await faceLandmarksDetection.load(
                faceLandmarksDetection.SupportedPackages.mediapipeFacemesh,
                { 
                    maxFaces: 1,
                    shouldLoadIrisModel: false
                }
            );
            
            console.log('✅ Face detection model loaded successfully');
            startCameraBtn.innerHTML = '<i class="fa fa-play me-1"></i>Start Camera';
            startCameraBtn.disabled = false;
            
            return true;
        } catch (error) {
            console.error('❌ Error loading face detection model:', error);
            startCameraBtn.innerHTML = '<i class="fa fa-play me-1"></i>Start Camera';
            startCameraBtn.disabled = false;
            
            // Show warning but allow camera to work without face detection
            showToast('Face detection model failed to load, but camera will still work for capturing images.', 'warning');
            return false;
        }
    }

    // Start Camera
    async function startCamera() {
        try {
            console.log('📷 Starting camera...');
            startCameraBtn.innerHTML = '<i class="fa fa-spinner fa-spin me-1"></i>Starting...';
            startCameraBtn.disabled = true;
            
            // Get camera stream
            stream = await navigator.mediaDevices.getUserMedia({ 
                video: { 
                    width: { ideal: 640 }, 
                    height: { ideal: 480 },
                    facingMode: 'user' 
                },
                audio: false
            });
            
            videoElement.srcObject = stream;
            
            // Hide placeholder and show video
            cameraPlaceholder.style.display = 'none';
            videoElement.style.display = 'block';
            
            isCameraActive = true;
            startCameraBtn.disabled = true;
            stopCameraBtn.disabled = false;
            captureFaceBtn.disabled = false;
            autoCaptureBtn.disabled = false;
            
            startCameraBtn.innerHTML = '<i class="fa fa-play me-1"></i>Start Camera';
            
            console.log('✅ Camera started successfully');
            
            // Wait for video to be ready
            videoElement.addEventListener('loadeddata', function() {
                console.log('🎥 Video stream ready');
                
                // Show camera overlay
                const cameraOverlay = cameraContainer.querySelector('.camera-overlay');
                cameraOverlay.style.display = 'block';
                
                // Start face detection if model is loaded
                if (faceModel) {
                    startFaceDetection();
                } else {
                    console.log('ℹ️ Face model not loaded, but camera is active');
                    // Enable capture even without face detection
                    captureFaceBtn.disabled = false;
                    autoCaptureBtn.disabled = false;
                    cameraContainer.classList.add('face-detected');
                }
            });
            
        } catch (error) {
            console.error('❌ Error starting camera:', error);
            startCameraBtn.innerHTML = '<i class="fa fa-play me-1"></i>Start Camera';
            startCameraBtn.disabled = false;
            
            let errorMessage = 'Could not access camera. Please ensure camera permissions are granted.';
            if (error.name === 'NotAllowedError') {
                errorMessage = 'Camera access denied. Please allow camera permissions and try again.';
            } else if (error.name === 'NotFoundError') {
                errorMessage = 'No camera found. Please connect a camera and try again.';
            } else if (error.name === 'NotSupportedError') {
                errorMessage = 'Camera not supported in your browser.';
            }
            
            showToast(errorMessage, 'danger');
        }
    }

    // Stop Camera
    function stopCamera() {
        // Stop auto capture if running
        if (isAutoCapturing) {
            stopAutoCapture();
        }
        
        if (stream) {
            stream.getTracks().forEach(track => {
                track.stop();
            });
            stream = null;
        }
        
        videoElement.srcObject = null;
        
        // Hide video and show placeholder
        videoElement.style.display = 'none';
        cameraPlaceholder.style.display = 'flex';
        
        isCameraActive = false;
        startCameraBtn.disabled = false;
        stopCameraBtn.disabled = true;
        captureFaceBtn.disabled = true;
        autoCaptureBtn.disabled = true;
        
        // Stop face detection
        stopFaceDetection();
        
        // Reset face detection indicators
        cameraContainer.classList.remove('face-detected', 'no-face-detected');
        const cameraOverlay = cameraContainer.querySelector('.camera-overlay');
        cameraOverlay.style.display = 'none';
        
        console.log('🛑 Camera stopped');
    }

    // Start Face Detection
    function startFaceDetection() {
        if (!faceModel) {
            console.log('❌ Face model not available for detection');
            return;
        }
        
        console.log('🔍 Starting face detection...');
        faceDetectionInterval = setInterval(async () => {
            if (videoElement.readyState === videoElement.HAVE_ENOUGH_DATA && isCameraActive) {
                try {
                    const predictions = await faceModel.estimateFaces({
                        input: videoElement,
                        returnTensors: false,
                        flipHorizontal: false,
                        predictIrises: false
                    });
                    
                    // Update UI based on face detection
                    if (predictions.length > 0) {
                        cameraContainer.classList.add('face-detected');
                        cameraContainer.classList.remove('no-face-detected');
                        captureFaceBtn.disabled = false;
                        autoCaptureBtn.disabled = false;
                    } else {
                        cameraContainer.classList.add('no-face-detected');
                        cameraContainer.classList.remove('face-detected');
                        captureFaceBtn.disabled = true;
                        autoCaptureBtn.disabled = true;
                    }
                } catch (detectionError) {
                    console.error('Face detection error:', detectionError);
                    // Continue even if face detection fails
                }
            }
        }, 1000); // Check every 1 second
    }

    // Stop Face Detection
    function stopFaceDetection() {
        if (faceDetectionInterval) {
            clearInterval(faceDetectionInterval);
            faceDetectionInterval = null;
            console.log('🛑 Face detection stopped');
        }
    }

    // Start Auto Capture for 30 Images - UPDATED FUNCTION
    function startAutoCapture() {
        if (!isCameraActive) {
            showToast('Please start camera first', 'warning');
            return;
        }
        
        if (isAutoCapturing) {
            stopAutoCapture();
            return;
        }
        
        console.log('🚀 Starting auto capture...');
        isAutoCapturing = true;
        autoCaptureCounter = capturedFaces.length;
        
        // Update UI
        autoCaptureBtn.innerHTML = '<i class="fa fa-stop me-1"></i>Stop Auto Capture';
        autoCaptureBtn.classList.remove('btn-info');
        autoCaptureBtn.classList.add('btn-danger');
        autoCaptureBtn.classList.add('auto-capture-active');
        
        // Show progress bar
        captureProgressContainer.style.display = 'block';
        
        // Add visual indicator to camera
        cameraContainer.classList.add('auto-capture-active');
        
        // Start auto capture process
        autoCaptureInterval = setInterval(async () => {
            if (!isCameraActive || !isAutoCapturing) {
                stopAutoCapture();
                return;
            }
            
            // Check if we've reached target
            if (capturedFaces.length >= TARGET_IMAGES) {
                console.log('✅ Auto capture completed: 30 images captured');
                stopAutoCapture();
                showToast('🎉 30 images captured successfully! You can now register the student.', 'success');
                return;
            }
            
            // Try to capture face
            const success = await captureSingleFace();
            
            if (success) {
                autoCaptureCounter++;
                
                // Update progress
                const progressPercent = (capturedFaces.length / TARGET_IMAGES) * 100;
                captureProgress.style.width = `${progressPercent}%`;
                progressText.textContent = `${capturedFaces.length}/${TARGET_IMAGES}`;
                captureCount.textContent = `${capturedFaces.length}/${TARGET_IMAGES}`;
                
                // Play capture sound effect (optional)
                playCaptureSound();
                
                console.log(`📸 Auto captured image ${capturedFaces.length}/${TARGET_IMAGES}`);
                
                // Flash effect on successful capture
                cameraContainer.style.boxShadow = '0 0 20px #198754';
                setTimeout(() => {
                    cameraContainer.style.boxShadow = '';
                }, 300);
                
                // Show occasional status updates
                if (capturedFaces.length % 5 === 0) {
                    showToast(`Auto captured ${capturedFaces.length}/30 images`, 'info', 1000);
                }
            } else {
                console.log('⏸️ Face not detected, skipping...');
                // Flash red when face not detected
                cameraContainer.style.boxShadow = '0 0 20px #dc3545';
                setTimeout(() => {
                    cameraContainer.style.boxShadow = '';
                }, 300);
            }
            
            // Update auto capture status
            updateAutoCaptureStatus();
            
        }, AUTO_CAPTURE_DELAY);
        
        showToast('Auto capture started! Make different poses and expressions.', 'info', 3000);
        console.log('✅ Auto capture started');
    }

    // Play capture sound effect
    function playCaptureSound() {
        try {
            const audioContext = new (window.AudioContext || window.webkitAudioContext)();
            const oscillator = audioContext.createOscillator();
            const gainNode = audioContext.createGain();
            
            oscillator.connect(gainNode);
            gainNode.connect(audioContext.destination);
            
            oscillator.frequency.value = 800;
            oscillator.type = 'sine';
            
            gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.1);
            
            oscillator.start(audioContext.currentTime);
            oscillator.stop(audioContext.currentTime + 0.1);
        } catch (error) {
            console.log('Audio not supported');
        }
    }

    // Update auto capture status display
    function updateAutoCaptureStatus() {
        const statusDiv = document.getElementById('autoCaptureStatus');
        if (!statusDiv) return;
        
        const remaining = TARGET_IMAGES - capturedFaces.length;
        statusDiv.textContent = `Auto capturing... ${capturedFaces.length}/${TARGET_IMAGES} (${remaining} remaining)`;
    }

    // Stop Auto Capture
    function stopAutoCapture() {
        if (autoCaptureInterval) {
            clearInterval(autoCaptureInterval);
            autoCaptureInterval = null;
        }
        
        isAutoCapturing = false;
        autoCaptureBtn.innerHTML = '<i class="fa fa-sync me-1"></i>Auto Capture (30)';
        autoCaptureBtn.classList.remove('btn-danger');
        autoCaptureBtn.classList.remove('auto-capture-active');
        autoCaptureBtn.classList.add('btn-info');
        
        // Remove visual indicator
        cameraContainer.classList.remove('auto-capture-active');
        cameraContainer.style.boxShadow = '';
        
        // Hide progress bar if target reached
        if (capturedFaces.length >= TARGET_IMAGES) {
            captureProgressContainer.style.display = 'none';
        }
        
        console.log('🛑 Auto capture stopped');
        showToast('Auto capture stopped', 'info');
    }

    // Capture Single Face
    async function captureSingleFace() {
        try {
            // Set canvas dimensions to match video
            const context = canvasElement.getContext('2d');
            canvasElement.width = videoElement.videoWidth;
            canvasElement.height = videoElement.videoHeight;
            
            // Draw current video frame to canvas
            context.drawImage(videoElement, 0, 0, canvasElement.width, canvasElement.height);
            
            // Convert canvas to data URL with lower quality for performance
            const faceImageData = canvasElement.toDataURL('image/jpeg', 0.7);
            
            // Add to captured faces array
            const faceId = 'face_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
            capturedFaces.push({
                id: faceId,
                data: faceImageData,
                timestamp: new Date().toISOString(),
                pose: determinePose(capturedFaces.length)
            });
            
            // Update UI
            updateCapturedFacesUI();
            
            // Enable submit button if we have at least 3 faces
            if (capturedFaces.length >= 3) {
                document.getElementById('submitBtn').disabled = false;
            }
            
            return true;
            
        } catch (error) {
            console.error('❌ Error capturing face:', error);
            return false;
        }
    }

    // Determine pose based on capture count
    function determinePose(count) {
        const poses = [
            'front', 'front', 'front', 'front', 'front',
            'left', 'left', 'left', 'left', 'left',
            'right', 'right', 'right', 'right', 'right',
            'up', 'up', 'down', 'down', 'neutral',
            'smile', 'smile', 'neutral', 'serious', 'surprised',
            'good_light', 'dim_light', 'side_light', 'natural_light', 'artificial_light'
        ];
        
        return poses[count % poses.length] || 'front';
    }

    // Manual Face Capture
    function captureFace() {
        if (!isCameraActive) {
            showToast('Please start camera first', 'warning');
            return;
        }
        
        captureSingleFace().then(success => {
            if (success) {
                console.log('📸 Manual face captured. Total:', capturedFaces.length);
                showToast(`Face captured! (${capturedFaces.length}/30)`, 'success');
                updateCaptureCount();
                
                // Flash effect
                cameraContainer.style.boxShadow = '0 0 20px #198754';
                setTimeout(() => {
                    cameraContainer.style.boxShadow = '';
                }, 300);
            }
        });
    }

    // Update Capture Count
    function updateCaptureCount() {
        captureCount.textContent = `${capturedFaces.length}/30`;
        
        // Update progress if auto capture is running
        if (isAutoCapturing) {
            const progressPercent = (capturedFaces.length / TARGET_IMAGES) * 100;
            captureProgress.style.width = `${progressPercent}%`;
            progressText.textContent = `${capturedFaces.length}/${TARGET_IMAGES}`;
        }
    }

    // Update Captured Faces UI
    function updateCapturedFacesUI() {
        if (capturedFaces.length === 0) {
            capturedFacesContainer.innerHTML = `
                <div class="col-12">
                    <div class="border rounded p-3 text-center bg-light">
                        <p class="text-muted mb-0">No faces captured yet</p>
                        <small class="text-muted">Capture 30 images for best accuracy</small>
                    </div>
                </div>
            `;
            return;
        }
        
        let html = '';
        const displayFaces = capturedFaces.slice(-12); // Show last 12 images
        
        displayFaces.forEach((face, index) => {
            const actualIndex = capturedFaces.length - displayFaces.length + index;
            html += `
                <div class="col-4 col-md-3">
                    <div class="position-relative">
                        <img src="${face.data}" 
                             class="captured-face-img" 
                             alt="Captured Face ${actualIndex + 1}"
                             title="Pose: ${face.pose}"
                             onclick="viewFaceImage('${face.id}')">
                        <span class="face-capture-count">${actualIndex + 1}</span>
                    </div>
                </div>
            `;
        });
        
        capturedFacesContainer.innerHTML = html;
        updateCaptureCount();
        
        // Update hidden inputs
        faceImagesInput.value = JSON.stringify(capturedFaces.map(face => face.data));
        
        // Scroll to show latest images
        const scrollContainer = capturedFacesContainer.closest('.captured-scroll-container');
        scrollContainer.scrollTop = scrollContainer.scrollHeight;
    }

    // View Face Image in Larger Size
    window.viewFaceImage = function(faceId) {
        const face = capturedFaces.find(f => f.id === faceId);
        if (face) {
            // Create modal to view image
            const modalHtml = `
                <div class="modal fade" id="faceImageModal" tabindex="-1">
                    <div class="modal-dialog modal-lg">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">Captured Face</h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body text-center">
                                <img src="${face.data}" class="img-fluid rounded" alt="Captured Face">
                                <p class="text-muted mt-2">Image ${capturedFaces.findIndex(f => f.id === faceId) + 1} of ${capturedFaces.length}</p>
                                <p class="small text-info">Pose: ${face.pose}</p>
                            </div>
                            <div class="modal-footer">
                                <button type="button" class="btn btn-danger" onclick="deleteFaceImage('${faceId}')">
                                    <i class="fa fa-trash me-1"></i>Delete
                                </button>
                                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // Remove existing modal if any
            const existingModal = document.getElementById('faceImageModal');
            if (existingModal) {
                existingModal.remove();
            }
            
            // Add new modal and show it
            document.body.insertAdjacentHTML('beforeend', modalHtml);
            const modal = new bootstrap.Modal(document.getElementById('faceImageModal'));
            modal.show();
        }
    };

    // Delete Face Image
    window.deleteFaceImage = function(faceId) {
        capturedFaces = capturedFaces.filter(face => face.id !== faceId);
        updateCapturedFacesUI();
        
        // Update submit button state
        document.getElementById('submitBtn').disabled = capturedFaces.length < 3;
        
        // Hide modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('faceImageModal'));
        if (modal) {
            modal.hide();
        }
        
        showToast('Face image deleted', 'warning');
    };

    // Show Toast Notification
    function showToast(message, type = 'info', duration = 3000) {
        // Create toast container if it doesn't exist
        let toastContainer = document.getElementById('toastContainer');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.id = 'toastContainer';
            toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
            document.body.appendChild(toastContainer);
        }
        
        const toastId = 'toast-' + Date.now();
        const toastHtml = `
            <div id="${toastId}" class="toast align-items-center text-bg-${type} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement, {
            delay: duration
        });
        toast.show();
        
        // Remove toast after it's hidden
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }

    // Reset Form
    function resetForm() {
        capturedFaces = [];
        updateCapturedFacesUI();
        stopAutoCapture();
        stopCamera();
        faceDataInput.value = '';
        faceImagesInput.value = '';
        document.getElementById('submitBtn').disabled = true;
        
        console.log('🔄 Form reset');
        showToast('Form reset successfully', 'info');
    }

    // Auto Train Model After Registration - UPDATED FUNCTION
    async function autoTrainModelAfterRegistration() {
        console.log('🔄 Starting auto-training after student registration...');
        
        // NO API CALL HERE - Backend automatically handles training
        
        // Just show success message
        showToast(
            '✅ Student registered successfully! Face recognition model automatically updated with new student data.', 
            'success', 
            5000
        );
        
        console.log('✅ Auto-training handled by backend automatically');
    }

    // Student Registration Form Handler - UPDATED VERSION
    const studentForm = document.getElementById('studentRegistrationForm');
    if (studentForm) {
        studentForm.addEventListener('submit', function(e) {
            e.preventDefault();
            console.log('✅ Student registration form submitted');
            
            // Validate face capture
            if (capturedFaces.length < 3) {
                showToast('Please capture at least 3 face images for better recognition accuracy.', 'warning');
                return;
            }
            
            // Get auto train preference
            const autoTrainModel = document.getElementById('autoTrainModel').checked;
            
            // Get form data
            const formData = {
                name: document.getElementById('studentName').value.trim(),
                class: document.getElementById('studentClass').value,
                section: document.getElementById('studentSection').value,
                roll: parseInt(document.getElementById('studentRoll').value),
                phone: document.getElementById('studentPhone').value.trim(),
                email: document.getElementById('studentEmail').value.trim(),
                address: document.getElementById('studentAddress').value.trim(),
                face_images: capturedFaces.map(face => face.data),
                registered_by: user.username || 'Unknown'
            };
            
            console.log('📝 Form data:', { ...formData, face_images: `[${capturedFaces.length} images]` });
            console.log('🤖 Auto-train model enabled:', autoTrainModel);
            
            // Validate required fields
            if (!formData.name || !formData.class || !formData.roll) {
                showToast('Please fill all required fields (Name, Class, Roll Number)', 'warning');
                return;
            }
            
            // Show loading state
            const submitBtn = studentForm.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fa fa-spinner fa-spin me-1"></i>Registering...';
            submitBtn.disabled = true;
            
            // Send to backend API (THIS WILL AUTO-TRAIN AUTOMATICALLY)
            fetch('http://localhost:5000/api/school/students/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify(formData)
            })
            .then(response => {
                if (response.status === 401) {
                    throw new Error('Authentication failed');
                }
                return response.json();
            })
            .then(data => {
                if (data.success) {
                    // Show success message
                    const successMessage = `✅ Student registered successfully with ${capturedFaces.length} face images!`;
                    showToast(successMessage, 'success');
                    console.log('🎓 Student registered:', data.student);
                    
                    // Show auto-training message if enabled
                    if (autoTrainModel) {
                        setTimeout(() => {
                            showToast(
                                '🤖 Face recognition model automatically updated with new student', 
                                'success', 
                                3000
                            );
                        }, 1000);
                    }
                    
                    // Reset form
                    studentForm.reset();
                    resetForm();
                } else {
                    showToast('❌ Error: ' + (data.message || 'Failed to register student'), 'danger');
                    console.error('Registration failed:', data);
                }
            })
            .catch(error => {
                console.error('❌ Registration error:', error);
                if (error.message === 'Authentication failed') {
                    showToast('Session expired. Please login again.', 'danger');
                    setTimeout(() => {
                        window.location.href = 'login.php';
                    }, 2000);
                } else {
                    showToast('❌ Network error: Could not register student', 'danger');
                }
            })
            .finally(() => {
                // Reset button state
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = capturedFaces.length < 3;
            });
        });
    } else {
        console.error('❌ Student registration form not found');
    }
    
    // Event Listeners
    startCameraBtn.addEventListener('click', startCamera);
    stopCameraBtn.addEventListener('click', stopCamera);
    captureFaceBtn.addEventListener('click', captureFace);
    autoCaptureBtn.addEventListener('click', startAutoCapture);
    resetFormBtn.addEventListener('click', resetForm);
    
    // Add auto capture status display
    const autoCaptureStatus = document.createElement('div');
    autoCaptureStatus.id = 'autoCaptureStatus';
    autoCaptureStatus.className = 'small text-center text-muted mt-2';
    autoCaptureBtn.parentNode.insertBefore(autoCaptureStatus, autoCaptureBtn.nextSibling);
    
    // Initialize face detection when page loads
    initializeFaceDetection().then(success => {
        if (success) {
            console.log('✅ Face detection system ready');
        } else {
            console.log('⚠️ Face detection model failed, but camera will work');
        }
    });
    
    // Add keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'c') {
            e.preventDefault();
            if (isCameraActive && !isAutoCapturing) {
                captureFace();
            }
        }
        if (e.ctrlKey && e.key === 'a') {
            e.preventDefault();
            if (isCameraActive) {
                startAutoCapture();
            }
        }
        if (e.key === 'Escape') {
            if (isAutoCapturing) {
                stopAutoCapture();
            }
        }
    });
    
    console.log('✅ Register Student component initialized successfully');
    console.log('📸 Keyboard Shortcuts:');
    console.log('   Ctrl + C : Manual capture');
    console.log('   Ctrl + A : Start/Stop auto capture');
    console.log('   Escape   : Stop auto capture');
});
</script>