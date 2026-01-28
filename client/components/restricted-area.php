<?php
// components/restricted-area.php
?>
<!-- Restricted Area Content -->
<div id="restricted-content" class="page-content">
    <!-- Intrusion Detection System Start -->
    <div class="container-fluid pt-4 px-4">
        <div class="row g-4">
            <div class="col-12">
                <div class="intrusion-container">
                    <h2>Intrusion Detection System (Restricted Zone)</h2>
                    
                    <!-- Recording Status -->
                    <div class="recording-status mb-3" id="recordingStatus" style="display: none;">
                        <div class="alert alert-danger d-flex align-items-center">
                            <i class="fas fa-record-vinyl fa-spin me-2"></i>
                            <strong>🔴 RECORDING IN PROGRESS - Intrusion Detected</strong>
                            <span class="ms-2" id="recordingTimer">00:00</span>
                        </div>
                    </div>

                    <div class="instructions">
                        <h5>How to use:</h5>
                        <ol>
                            <li>Allow camera access when prompted</li>
                            <li>Click and drag on video to select restricted area (red rectangle)</li>
                            <li>Click "Set Reference Frame" to calibrate system</li>
                            <li>System will detect motion only in selected area</li>
                            <li>Alarm will sound if intrusion detected in restricted area</li>
                            <li><strong>NEW:</strong> Recording automatically starts during intrusion</li>
                        </ol>
                    </div>

                    <!-- System Status -->
                    <div class="status-container mb-4">
                        <div class="row">
                            <div class="col-md-2">
                                <div class="status-card" id="systemStatus">
                                    <h6>System Status</h6>
                                    <span class="badge bg-secondary">Inactive</span>
                                </div>
                            </div>
                            <div class="col-md-2">
                                <div class="status-card" id="intrusionStatus">
                                    <h6>Intrusion Status</h6>
                                    <span class="badge bg-success">No Intrusion</span>
                                </div>
                            </div>
                            <div class="col-md-2">
                                <div class="status-card" id="alarmStatus">
                                    <h6>Alarm Status</h6>
                                    <span class="badge bg-success">Inactive</span>
                                </div>
                            </div>
                            <div class="col-md-2">
                                <div class="status-card" id="calibrationStatus">
                                    <h6>Calibration</h6>
                                    <span class="badge bg-warning">Not Set</span>
                                </div>
                            </div>
                            <div class="col-md-2">
                                <div class="status-card" id="recordingIndicator">
                                    <h6>Recording</h6>
                                    <span class="badge bg-secondary">Inactive</span>
                                </div>
                            </div>
                            <div class="col-md-2">
                                <div class="status-card" id="videoHistory">
                                    <h6>Videos Saved</h6>
                                    <span class="badge bg-info">0</span>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Restricted Area Selection -->
                    <div class="area-selection mb-3">
                        <h5>Restricted Area Selection</h5>
                        <div class="form-group">
                            <label>Select area by clicking and dragging on the video:</label>
                            <div class="selected-area-info">
                                <span id="areaInfo">No area selected</span>
                            </div>
                        </div>
                    </div>

                    <!-- Camera Feed -->
<div class="text-center">
    <div class="camera-container mb-3">
        <!-- Video element - ALWAYS HIDDEN -->
        <video id="restrictedCamera" autoplay playsinline style="display:none;"></video>
        
        <!-- Canvas element - ONLY THIS WILL BE VISIBLE -->
        <canvas id="restrictedCameraCanvas" style="display:none; max-width: 100%; border: 2px solid #007bff; border-radius: 8px;"></canvas>
        
        <!-- Camera Placeholder -->
        <div id="cameraPlaceholder" class="camera-placeholder">
            <i class="fas fa-camera fa-3x mb-3"></i>
            <p>Camera feed will appear here</p>
            <small class="text-muted" id="cameraStatus">Click Start Camera to begin</small>
        </div>
    </div>
    
    <!-- Alert Messages -->
    <div id="restrictedAlert" class="alert alert-info alert-dismissible fade show" role="alert">
        <strong>Info:</strong> Click 'Start Camera' to begin monitoring
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>
    
    <!-- Alarm Audio -->
    <audio id="restrictedAlarm" loop style="display:none;">
        <source src="http://localhost:5000/api/intrusion/alarm" type="audio/mpeg">
    </audio>
    
    <!-- Control Buttons -->
    <div class="mt-3">
        <button id="startRestrictedCamera" class="btn btn-success me-2">
            <i class="fas fa-play me-1"></i>Start Camera
        </button>
        <button id="stopRestrictedCamera" class="btn btn-danger me-2" disabled>
            <i class="fas fa-stop me-1"></i>Stop Camera
        </button>
        <button id="setReferenceFrame" class="btn btn-primary me-2" disabled>
            <i class="fas fa-crosshairs me-1"></i>Set Reference Frame
        </button>
        <button id="clearAreaBtn" class="btn btn-warning me-2" disabled>
            <i class="fas fa-times me-1"></i>Clear Area
        </button>
        <button id="stopAlarmBtn" class="btn btn-warning me-2" style="display:none;">
            <i class="fas fa-bell-slash me-1"></i>Stop Alarm
        </button>
        <button id="testModeBtn" class="btn btn-info me-2">
            <i class="fas fa-video me-1"></i>Test Mode
        </button>
        <button id="viewHistoryBtn" class="btn btn-secondary me-2">
            <i class="fas fa-history me-1"></i>View History
        </button>
    </div>
</div>

                    <!-- Detection Log -->
                    <div class="mt-4">
                        <h5>Detection Log</h5>
                        <div id="restrictedDetectionLog" class="log-container" style="height: 150px; overflow-y: auto; background: #f8f9fa; border: 1px solid #dee2e6; border-radius: 5px; padding: 10px;">
                            <div class="log-entry text-muted">System ready - Log will appear here...</div>
                        </div>
                    </div>

                    <!-- Video History Modal -->
                    <div class="modal fade" id="historyModal" tabindex="-1">
                        <div class="modal-dialog modal-lg">
                            <div class="modal-content">
                                <div class="modal-header">
                                    <h5 class="modal-title">Intrusion Video History</h5>
                                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                                </div>
                                <div class="modal-body">
                                    <div id="videoHistoryList">
                                        <div class="text-center text-muted">
                                            <i class="fas fa-spinner fa-spin"></i> Loading history...
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
    <!-- Intrusion Detection System End -->
</div>

<style>
.intrusion-container {
    background: #fff;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 0 10px rgba(0,0,0,0.1);
}

.status-card {
    background: #f8f9fa;
    padding: 15px;
    border-radius: 8px;
    text-align: center;
    border-left: 4px solid #007bff;
}

.camera-placeholder {
    background: #e9ecef;
    padding: 40px;
    border-radius: 8px;
    border: 2px dashed #6c757d;
    color: #6c757d;
}

.log-container {
    font-family: 'Courier New', monospace;
    font-size: 0.9em;
}

.log-entry {
    padding: 5px 0;
    border-bottom: 1px solid #eee;
}

.selected-area-info {
    background: #e7f3ff;
    padding: 10px;
    border-radius: 5px;
    border: 1px solid #b3d9ff;
}

.area-selection {
    background: #f8f9fa;
    padding: 15px;
    border-radius: 8px;
    margin-bottom: 20px;
}

.restricted-area-box {
    border: 2px solid #dc3545;
    background: rgba(220, 53, 69, 0.1);
    position: absolute;
    pointer-events: none;
}

.intrusion-alert {
    animation: blink 1s infinite;
    border-color: #dc3545 !important;
}

.recording-active {
    border-color: #dc3545 !important;
    box-shadow: 0 0 20px rgba(220, 53, 69, 0.5);
}

@keyframes blink {
    50% { opacity: 0.7; }
}

.calibration-active {
    border-color: #28a745 !important;
    box-shadow: 0 0 10px rgba(40, 167, 69, 0.5);
}

.test-mode-active {
    border-color: #17a2b8 !important;
    background: rgba(23, 162, 184, 0.1) !important;
}

.area-selection-active {
    cursor: crosshair !important;
}

.recording-status {
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0% { opacity: 1; }
    50% { opacity: 0.7; }
    100% { opacity: 1; }
}

.video-item {
    border: 1px solid #dee2e6;
    border-radius: 5px;
    padding: 10px;
    margin-bottom: 10px;
    background: #f8f9fa;
}

.video-item:hover {
    background: #e9ecef;
}
</style>

<script>
// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('Restricted Area Component Loaded - Enhanced with Authentication & Recording');
    
    // ============ AUTHENTICATION FUNCTIONS ============
    function getAuthToken() {
        const token = localStorage.getItem('authToken');
        if (!token) {
            console.error('❌ No authentication token found');
            window.location.href = 'login.php';
            return null;
        }
        return token;
    }

    async function authFetch(url, options = {}) {
        const token = getAuthToken();
        if (!token) return null;

        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            }
        };

        const finalOptions = {
            ...defaultOptions,
            ...options,
            headers: {
                ...defaultOptions.headers,
                ...options.headers
            }
        };

        try {
            const response = await fetch(url, finalOptions);
            
            if (response.status === 401) {
                console.error('❌ Authentication failed');
                localStorage.removeItem('authToken');
                localStorage.removeItem('user');
                alert('Session expired. Please login again.');
                window.location.href = 'login.php';
                return null;
            }
            
            return response;
        } catch (error) {
            console.error('Network error:', error);
            throw error;
        }
    }

    // Check authentication on page load
    const token = getAuthToken();
    if (!token) {
        return;
    }
    
    // Get user info for logging
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    console.log(`✅ User authenticated: ${user.username} (ID: ${user.user_id})`);
    
    // Flask API Configuration
    const API_BASE_URL = 'http://localhost:5000';
    let isMonitoring = false;
    let detectionInterval;
    let stream = null;
    let selectedArea = null;
    let isSelecting = false;
    let selectionStart = { x: 0, y: 0 };
    let isCalibrated = false;
    let isTestMode = false;
    let animationFrameId = null;
    
    // ============ NEW RECORDING VARIABLES ============
    let isRecording = false;
    let mediaRecorder = null;
    let recordedChunks = [];
    let recordingStartTime = null;
    let recordingTimerInterval = null;
    let currentIntrusionId = null;
    // =================================================

    // DOM Elements - Safe element selection
    const camera = document.getElementById('restrictedCamera');
    const cameraCanvas = document.getElementById('restrictedCameraCanvas');
    const cameraStatus = document.getElementById('cameraStatus');
    
    // NEW: Recording elements
    const recordingStatus = document.getElementById('recordingStatus');
    const recordingTimer = document.getElementById('recordingTimer');
    const recordingIndicator = document.querySelector('#recordingIndicator .badge');
    const videoHistoryBadge = document.querySelector('#videoHistory .badge');
    const viewHistoryBtn = document.getElementById('viewHistoryBtn');
    
    // Check if canvas exists before getting context
    if (!cameraCanvas) {
        console.error('❌ Camera canvas element not found!');
        return;
    }
    
    let ctx;
    try {
        ctx = cameraCanvas.getContext('2d');
        if (!ctx) {
            throw new Error('Canvas context not supported');
        }
    } catch (error) {
        console.error('❌ Canvas context error:', error);
        return;
    }
    
    const alarm = document.getElementById('restrictedAlarm');
    const alertDiv = document.getElementById('restrictedAlert');
    const startCameraBtn = document.getElementById('startRestrictedCamera');
    const stopCameraBtn = document.getElementById('stopRestrictedCamera');
    const setReferenceFrameBtn = document.getElementById('setReferenceFrame');
    const stopAlarmBtn = document.getElementById('stopAlarmBtn');
    const clearAreaBtn = document.getElementById('clearAreaBtn');
    const testModeBtn = document.getElementById('testModeBtn');
    const detectionLog = document.getElementById('restrictedDetectionLog');
    const cameraPlaceholder = document.getElementById('cameraPlaceholder');
    const areaInfo = document.getElementById('areaInfo');

    // Status Elements
    const systemStatus = document.querySelector('#systemStatus .badge');
    const intrusionStatus = document.querySelector('#intrusionStatus .badge');
    const alarmStatus = document.querySelector('#alarmStatus .badge');
    const calibrationStatus = document.querySelector('#calibrationStatus .badge');

    // Check if all required elements exist
    if (!camera || !ctx || !alarm || !alertDiv || !startCameraBtn) {
        console.error('❌ Required DOM elements not found!');
        return;
    }

    console.log('✅ All DOM elements loaded successfully');

    // ============ NEW: VIEW HISTORY FUNCTIONALITY WITH AUTH ============
    viewHistoryBtn.addEventListener('click', () => {
        loadVideoHistory();
    });

    function loadVideoHistory() {
        authFetch(`${API_BASE_URL}/api/intrusion/history`)
            .then(response => {
                if (!response) return;
                return response.json();
            })
            .then(data => {
                if (data && data.success) {
                    displayVideoHistory(data.data);
                } else {
                    document.getElementById('videoHistoryList').innerHTML = 
                        '<div class="text-center text-danger">Error loading history</div>';
                }
            })
            .catch(error => {
                console.error('Error loading history:', error);
                document.getElementById('videoHistoryList').innerHTML = 
                    '<div class="text-center text-danger">Error loading history</div>';
            });
    }

    function displayVideoHistory(history) {
        const historyList = document.getElementById('videoHistoryList');
        
        if (!history || history.length === 0) {
            historyList.innerHTML = '<div class="text-center text-muted">No intrusion videos recorded yet</div>';
            return;
        }

        let html = '';
        history.forEach(video => {
            html += `
                <div class="video-item">
                    <div class="row align-items-center">
                        <div class="col-md-8">
                            <h6>Intrusion Detected</h6>
                            <small class="text-muted">
                                <i class="fas fa-calendar me-1"></i>${video.date} 
                                <i class="fas fa-clock ms-2 me-1"></i>${video.time}
                                ${video.recorded_by ? `<br><i class="fas fa-user me-1"></i>Recorded by: ${video.recorded_by}` : ''}
                            </small>
                        </div>
                        <div class="col-md-4 text-end">
                            <a href="${video.full_url}" target="_blank" class="btn btn-sm btn-primary">
                                <i class="fas fa-play me-1"></i>Play Video
                            </a>
                            <button onclick="downloadVideo('${video.safe_filename}')" class="btn btn-sm btn-secondary">
                                <i class="fas fa-download me-1"></i>Download
                            </button>
                        </div>
                    </div>
                </div>
            `;
        });

        historyList.innerHTML = html;
        
        // Show modal
        new bootstrap.Modal(document.getElementById('historyModal')).show();
    }

    // Download video function with authentication
    window.downloadVideo = function(filename) {
        const token = getAuthToken();
        if (!token) return;

        fetch(`${API_BASE_URL}/api/intrusion/download/${filename}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        })
        .then(response => {
            if (response.status === 401) {
                throw new Error('Authentication failed');
            }
            return response.blob();
        })
        .then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            logEvent(`📥 Video downloaded: ${filename}`);
        })
        .catch(error => {
            console.error('Download error:', error);
            if (error.message === 'Authentication failed') {
                alert('Please login again to download.');
            } else {
                alert('Download failed: ' + error.message);
            }
        });
    }
    // =========================================================

    // ============ NEW: RECORDING FUNCTIONS WITH AUTH ============
    function startRecording() {
        console.log('🔍 startRecording called:', { 
            isRecording, 
            stream: !!stream,
            mediaRecorder: !!mediaRecorder 
        });
        
        if (isRecording || !stream) {
            console.log('❌ Cannot start recording - already recording or no stream');
            return;
        }

        console.log('🎥 Starting recording...');
        
        try {
            recordedChunks = [];
            currentIntrusionId = 'intrusion_' + Date.now();
            
            // Use WebM format for better browser compatibility
            const options = { 
                mimeType: 'video/webm; codecs=vp9',
                videoBitsPerSecond: 2500000 // 2.5 Mbps
            };
            
            mediaRecorder = new MediaRecorder(stream, options);
            
            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    recordedChunks.push(event.data);
                    console.log('📹 Recorded chunk:', event.data.size, 'bytes');
                }
            };
            
            mediaRecorder.onstop = saveRecording;
            
            mediaRecorder.onerror = (event) => {
                console.error('❌ MediaRecorder error:', event);
                logEvent('❌ Recording error: ' + event.error);
            };
            
            mediaRecorder.start(1000); // Collect data every second
            isRecording = true;
            recordingStartTime = Date.now();
            
            // Update UI
            recordingStatus.style.display = 'block';
            recordingIndicator.textContent = 'Active';
            recordingIndicator.className = 'badge bg-danger';
            cameraCanvas.classList.add('recording-active');
            
            // Start timer
            startRecordingTimer();
            
            console.log('✅ Recording started successfully');
            logEvent('🔴 Recording started - Intrusion detected');
            
        } catch (error) {
            console.error('❌ Error starting recording:', error);
            logEvent('❌ Recording failed to start: ' + error.message);
        }
    }

    function stopRecording() {
        console.log('🔍 stopRecording called:', { isRecording, mediaRecorder: !!mediaRecorder });
        
        if (!isRecording || !mediaRecorder) {
            console.log('❌ Cannot stop recording - not recording or no media recorder');
            return;
        }

        console.log('⏹️ Stopping recording...');
        
        if (mediaRecorder.state !== 'inactive') {
            mediaRecorder.stop();
        }
        
        isRecording = false;
        
        // Update UI
        recordingStatus.style.display = 'none';
        recordingIndicator.textContent = 'Inactive';
        recordingIndicator.className = 'badge bg-secondary';
        cameraCanvas.classList.remove('recording-active');
        
        // Stop timer
        stopRecordingTimer();
        
        console.log('✅ Recording stopped successfully');
        logEvent('⏹️ Recording stopped - Intrusion ended');
    }

    function saveRecording() {
        if (recordedChunks.length === 0) {
            console.log('❌ No video data to save');
            return;
        }

        console.log('💾 Saving recording with', recordedChunks.length, 'chunks');
        
        const blob = new Blob(recordedChunks, { type: 'video/webm' });
        const formData = new FormData();
        formData.append('video', blob, `intrusion_${Date.now()}.webm`);

        // Get token for authentication
        const token = getAuthToken();
        if (!token) return;

        fetch(`${API_BASE_URL}/api/intrusion/save-video`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        })
        .then(response => {
            if (response.status === 401) {
                throw new Error('Authentication failed');
            }
            return response.json();
        })
        .then(data => {
            if (data.status === 'saved') {
                console.log('✅ Video saved successfully:', data.video.filename);
                logEvent(`💾 Video saved: ${data.video.filename}`);
                
                // Update video count
                updateVideoCount();
            } else {
                console.error('❌ Video save failed:', data);
                logEvent('❌ Video save failed');
            }
        })
        .catch(error => {
            console.error('❌ Error saving video:', error);
            if (error.message === 'Authentication failed') {
                alert('Session expired. Please login again.');
                window.location.href = 'login.php';
            } else {
                logEvent('❌ Failed to save video: ' + error.message);
            }
        });
    }

    function startRecordingTimer() {
        recordingTimerInterval = setInterval(() => {
            const elapsed = Math.floor((Date.now() - recordingStartTime) / 1000);
            const minutes = Math.floor(elapsed / 60).toString().padStart(2, '0');
            const seconds = (elapsed % 60).toString().padStart(2, '0');
            recordingTimer.textContent = `${minutes}:${seconds}`;
        }, 1000);
    }

    function stopRecordingTimer() {
        if (recordingTimerInterval) {
            clearInterval(recordingTimerInterval);
            recordingTimerInterval = null;
        }
        recordingTimer.textContent = '00:00';
    }

    function updateVideoCount() {
        const currentCount = parseInt(videoHistoryBadge.textContent);
        videoHistoryBadge.textContent = currentCount + 1;
    }
    // =================================================

    // Test Mode Function
    testModeBtn.addEventListener('click', () => {
        activateTestMode();
    });

    function activateTestMode() {
        console.log('🔄 Activating Test Mode...');
        isTestMode = true;
        
        // Stop real camera if running
        if (stream) {
            stopCamera();
        }
        
        // Set canvas size
        cameraCanvas.width = 640;
        cameraCanvas.height = 480;
        
        // UI updates
        camera.style.display = 'none';
        cameraCanvas.style.display = 'block';
        cameraPlaceholder.style.display = 'none';
        cameraStatus.textContent = 'Test Mode Active';
        
        setupAreaSelection();
        setReferenceFrameBtn.disabled = false;
        clearAreaBtn.disabled = false;
        startCameraBtn.disabled = true;
        stopCameraBtn.disabled = false;
        testModeBtn.disabled = true;
        
        updateAlert('🔧 Test Mode Activated - You can test area selection and detection', 'info');
        updateSystemStatus('active', 'bg-info');
        logEvent('Test mode activated - Camera simulation');
        
        cameraCanvas.classList.add('test-mode-active');
        
        // Start test animation
        drawTestPattern();
    }

    function drawTestPattern() {
        if (!isTestMode) return;
        
        // Clear canvas
        ctx.fillStyle = '#2c3e50';
        ctx.fillRect(0, 0, cameraCanvas.width, cameraCanvas.height);
        
        // Draw grid
        ctx.strokeStyle = '#34495e';
        ctx.lineWidth = 1;
        for (let x = 0; x < cameraCanvas.width; x += 50) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, cameraCanvas.height);
            ctx.stroke();
        }
        for (let y = 0; y < cameraCanvas.height; y += 50) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(cameraCanvas.width, y);
            ctx.stroke();
        }
        
        // Draw test text
        ctx.fillStyle = '#ecf0f1';
        ctx.font = 'bold 24px Arial';
        ctx.fillText('TEST MODE - CAMERA SIMULATION', 50, 100);
        
        ctx.font = '16px Arial';
        ctx.fillText('• Select restricted area by clicking and dragging', 50, 140);
        ctx.fillText('• Click "Set Reference Frame" to calibrate', 50, 170);
        ctx.fillText('• System will simulate intrusion detection', 50, 200);
        ctx.fillText('• Recording will auto-start during intrusion', 50, 230);
        
        // Draw moving object for testing
        const time = Date.now() / 1000;
        const x = 200 + Math.sin(time) * 100;
        const y = 300 + Math.cos(time) * 80;
        
        ctx.fillStyle = '#e74c3c';
        ctx.beginPath();
        ctx.arc(x, y, 20, 0, Math.PI * 2);
        ctx.fill();
        
        // Redraw selected area if exists
        if (selectedArea) {
            drawArea(
                selectedArea.x, 
                selectedArea.y, 
                selectedArea.x + selectedArea.width, 
                selectedArea.y + selectedArea.height
            );
        }
        
        // Continue animation in test mode
        animationFrameId = requestAnimationFrame(drawTestPattern);
    }

    // Start Camera Function - Real Camera
// Start Camera Function - Real Camera
startCameraBtn.addEventListener('click', async () => {
    try {
        console.log('📷 Requesting camera access...');
        updateAlert('Attempting to access camera...', 'info');
        
        // First get device list to check available cameras
        const devices = await navigator.mediaDevices.enumerateDevices();
        const cameras = devices.filter(device => device.kind === 'videoinput');
        
        console.log('Available cameras:', cameras);
        
        if (cameras.length === 0) {
            throw new Error('No camera devices found');
        }
        
        // Try different constraint combinations
        const constraintOptions = [
            { 
                video: { 
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    frameRate: { ideal: 30 }
                },
                audio: false
            },
            { video: true },
            { video: { facingMode: 'user' } },
            { video: { facingMode: 'environment' } }
        ];
        
        let stream;
        let lastError;
        
        // Try each constraint option
        for (const constraints of constraintOptions) {
            try {
                console.log('Trying constraints:', constraints);
                stream = await navigator.mediaDevices.getUserMedia(constraints);
                break; // Success, break loop
            } catch (err) {
                lastError = err;
                console.log('Constraint failed:', constraints, err);
            }
        }
        
        if (!stream) {
            throw lastError || new Error('All constraint options failed');
        }
        
        // Store stream for recording
        window.cameraStream = stream;
        
        camera.srcObject = stream;
        
        // Wait for video to load
        await new Promise((resolve, reject) => {
            if (camera.readyState >= 2) {
                resolve();
                return;
            }
            
            const onLoaded = () => {
                camera.removeEventListener('loadedmetadata', onLoaded);
                camera.removeEventListener('error', onError);
                resolve();
            };
            
            const onError = (err) => {
                camera.removeEventListener('loadedmetadata', onLoaded);
                camera.removeEventListener('error', onError);
                reject(new Error('Video loading failed: ' + err));
            };
            
            camera.addEventListener('loadedmetadata', onLoaded);
            camera.addEventListener('error', onError);
            
            setTimeout(() => {
                camera.removeEventListener('loadedmetadata', onLoaded);
                camera.removeEventListener('error', onError);
                reject(new Error('Video loading timeout'));
            }, 5000);
        });

        // Canvas setup
        cameraCanvas.width = camera.videoWidth || 640;
        cameraCanvas.height = camera.videoHeight || 480;
        
        // UI update - ONLY SHOW CANVAS, KEEP VIDEO HIDDEN
        camera.style.display = 'none'; // ✅ Video always hidden
        cameraCanvas.style.display = 'block'; // ✅ Only canvas visible
        cameraPlaceholder.style.display = 'none';
        cameraStatus.textContent = 'Camera Active';
        
        setupAreaSelection();
        setReferenceFrameBtn.disabled = false;
        clearAreaBtn.disabled = false;
        startCameraBtn.disabled = true;
        stopCameraBtn.disabled = false;
        testModeBtn.disabled = true;
        
        updateAlert('✅ Camera started successfully! Select restricted area.', 'success');
        updateSystemStatus('active', 'bg-success');
        logEvent('Real camera started - Ready for area selection');
        
        console.log('✅ Camera started successfully');
        
        // Start drawing loop
        drawRealCamera();
        
    } catch (error) {
        console.error('❌ Camera access failed:', error);
        
        let errorMessage = 'Camera Error: ';
        switch(error.name) {
            case 'NotFoundError':
            case 'DevicesNotFoundError':
                errorMessage += 'No camera found. ';
                errorMessage += 'Please check if camera is connected and try Test Mode.';
                break;
            case 'NotAllowedError':
            case 'PermissionDeniedError':
                errorMessage += 'Camera permission denied. ';
                errorMessage += 'Please allow camera access in browser settings and reload the page.';
                break;
            case 'NotReadableError':
            case 'TrackStartError':
                errorMessage += 'Camera is busy. ';
                errorMessage += 'Close other applications using camera and try again.';
                break;
            default:
                errorMessage += error.message;
        }
        
        updateAlert(errorMessage, 'danger');
        logEvent(`Camera failed: ${error.name}`);
        
        // Offer test mode
        updateAlert(errorMessage + ' You can use Test Mode to continue.', 'warning');
    }
});

// Stop Camera Function
function stopCamera() {
    // Stop recording if active
    if (isRecording) {
        stopRecording();
    }
    
    // Stop animation loop
    if (animationFrameId) {
        cancelAnimationFrame(animationFrameId);
        animationFrameId = null;
    }
    
    if (detectionInterval) {
        clearInterval(detectionInterval);
        isMonitoring = false;
    }
    
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
        window.cameraStream = null;
    }
    
    // Reset states
    isTestMode = false;
    selectedArea = null;
    isCalibrated = false;
    
    // Reset UI - HIDE CANVAS, SHOW PLACEHOLDER
    camera.style.display = 'none'; // ✅ Video always hidden
    cameraCanvas.style.display = 'none'; // ✅ Hide canvas
    cameraPlaceholder.style.display = 'block'; // ✅ Show placeholder
    startCameraBtn.disabled = false;
    stopCameraBtn.disabled = true;
    setReferenceFrameBtn.disabled = true;
    clearAreaBtn.disabled = true;
    testModeBtn.disabled = false;
    stopAlarm();
    
    updateAreaInfo();
    cameraStatus.textContent = 'Click Start Camera to begin';
    
    updateAlert('Camera stopped. Click "Start Camera" to resume monitoring.', 'info');
    updateSystemStatus('inactive', 'bg-secondary');
    intrusionStatus.textContent = 'No Intrusion';
    intrusionStatus.className = 'badge bg-success';
    calibrationStatus.textContent = 'Not Set';
    calibrationStatus.className = 'badge bg-warning';
    recordingIndicator.textContent = 'Inactive';
    recordingIndicator.className = 'badge bg-secondary';
    cameraCanvas.classList.remove('calibration-active', 'intrusion-alert', 'test-mode-active', 'area-selection-active', 'recording-active');
    logEvent('Camera stopped - Monitoring inactive');
}

// Test Mode Function
function activateTestMode() {
    console.log('🔄 Activating Test Mode...');
    isTestMode = true;
    
    // Stop real camera if running
    if (stream) {
        stopCamera();
    }
    
    // Set canvas size
    cameraCanvas.width = 640;
    cameraCanvas.height = 480;
    
    // UI updates - ONLY SHOW CANVAS
    camera.style.display = 'none'; // ✅ Video always hidden
    cameraCanvas.style.display = 'block'; // ✅ Only canvas visible
    cameraPlaceholder.style.display = 'none';
    cameraStatus.textContent = 'Test Mode Active';
    
    setupAreaSelection();
    setReferenceFrameBtn.disabled = false;
    clearAreaBtn.disabled = false;
    startCameraBtn.disabled = true;
    stopCameraBtn.disabled = false;
    testModeBtn.disabled = true;
    
    updateAlert('🔧 Test Mode Activated - You can test area selection and detection', 'info');
    updateSystemStatus('active', 'bg-info');
    logEvent('Test mode activated - Camera simulation');
    
    cameraCanvas.classList.add('test-mode-active');
    
    // Start test animation
    drawTestPattern();
}

function drawRealCamera() {
    if (!isTestMode && ctx && camera && camera.videoWidth > 0) {
        // Always clear and redraw the video
        ctx.clearRect(0, 0, cameraCanvas.width, cameraCanvas.height);
        ctx.drawImage(camera, 0, 0, cameraCanvas.width, cameraCanvas.height);
        
        // Redraw selected area if exists (but not during selection)
        if (selectedArea && !isSelecting) {
            drawArea(
                selectedArea.x, 
                selectedArea.y, 
                selectedArea.x + selectedArea.width, 
                selectedArea.y + selectedArea.height,
                false // Permanent area
            );
        }
        
        animationFrameId = requestAnimationFrame(drawRealCamera);
    }
}

    // Set Reference Frame Function WITH AUTH
    setReferenceFrameBtn.addEventListener('click', () => {
        if (!selectedArea) {
            updateAlert('Please select a restricted area first.', 'warning');
            return;
        }
        
        // Draw current frame to canvas
        if (isTestMode) {
            drawTestPattern();
        } else {
            drawRealCamera();
        }
        
        // Get image data for reference frame
        const imageData = cameraCanvas.toDataURL('image/jpeg', 0.7);
        
        // Send to Flask API to set reference frame WITH AUTH
        authFetch(`${API_BASE_URL}/api/intrusion/detect`, {
            method: 'POST',
            body: JSON.stringify({ 
                image: imageData,
                reset_frame: true
            })
        })
        .then(response => {
            if (!response) return;
            return response.json();
        })
        .then(data => {
            isCalibrated = true;
            calibrationStatus.textContent = 'Calibrated';
            calibrationStatus.className = 'badge bg-success';
            cameraCanvas.classList.add('calibration-active');
            
            updateAlert('Reference frame set! System is now monitoring the restricted area.', 'success');
            logEvent('Reference frame calibrated - Monitoring active');
            
            // Start monitoring after calibration
            if (!isMonitoring) {
                startMonitoring();
            }
        })
        .catch(error => {
            console.error('Calibration error:', error);
            updateAlert('Error: Could not set reference frame.', 'danger');
            logEvent('Calibration failed');
        });
    });

    // Setup Area Selection
function setupAreaSelection() {
    cameraCanvas.addEventListener('mousedown', startSelection);
    cameraCanvas.addEventListener('mousemove', updateSelection);
    cameraCanvas.addEventListener('mouseup', endSelection);
    cameraCanvas.addEventListener('mouseleave', () => {
        if (isSelecting) {
            isSelecting = false;
            // Redraw without temporary selection if mouse leaves
            if (isTestMode) {
                drawTestPattern();
            } else {
                drawRealCamera();
            }
        }
    });
    
    cameraCanvas.style.cursor = 'crosshair';
    cameraCanvas.classList.add('area-selection-active');
    
    updateAlert('🎯 Click and drag on the video to select restricted area', 'info');
}

    function startSelection(e) {
        isSelecting = true;
        const rect = cameraCanvas.getBoundingClientRect();
        selectionStart = {
            x: e.clientX - rect.left,
            y: e.clientY - rect.top
        };
    }

function updateSelection(e) {
    if (!isSelecting) return;
    
    const rect = cameraCanvas.getBoundingClientRect();
    const currentX = e.clientX - rect.left;
    const currentY = e.clientY - rect.top;
    
    // Clear and redraw everything first
    if (isTestMode) {
        drawTestPattern();
    } else {
        // Real camera - redraw the video frame first
        ctx.clearRect(0, 0, cameraCanvas.width, cameraCanvas.height);
        if (camera && camera.videoWidth > 0) {
            ctx.drawImage(camera, 0, 0, cameraCanvas.width, cameraCanvas.height);
        }
    }
    
    // Redraw permanent selected area if exists
    if (selectedArea && !isSelecting) {
        drawArea(
            selectedArea.x, 
            selectedArea.y, 
            selectedArea.x + selectedArea.width, 
            selectedArea.y + selectedArea.height,
            false
        );
    }
    
    // Draw the temporary selection in red
    drawArea(selectionStart.x, selectionStart.y, currentX, currentY, true);
}
function endSelection(e) {
    if (!isSelecting) return;
    
    isSelecting = false;
    const rect = cameraCanvas.getBoundingClientRect();
    const endX = e.clientX - rect.left;
    const endY = e.clientY - rect.top;
    
    // Calculate area coordinates
    const x = Math.min(selectionStart.x, endX);
    const y = Math.min(selectionStart.y, endY);
    const width = Math.abs(endX - selectionStart.x);
    const height = Math.abs(endY - selectionStart.y);
    
    console.log('Area selected:', { x, y, width, height });
    
    // Only save if area is reasonably sized
    if (width > 50 && height > 50) {
        selectedArea = { x, y, width, height };
        updateAreaInfo();
        updateAlert('✅ Restricted area selected! Now click "Set Reference Frame" to calibrate.', 'success');
        logEvent(`🎯 Restricted area set: ${width}x${height} at (${x},${y})`);
        
        // Redraw with permanent restricted area
        if (isTestMode) {
            drawTestPattern();
        } else {
            ctx.clearRect(0, 0, cameraCanvas.width, cameraCanvas.height);
            if (camera && camera.videoWidth > 0) {
                ctx.drawImage(camera, 0, 0, cameraCanvas.width, cameraCanvas.height);
            }
            drawArea(x, y, x + width, y + height, false);
        }
        
        // Reset calibration when area changes
        isCalibrated = false;
        calibrationStatus.textContent = 'Not Set';
        calibrationStatus.className = 'badge bg-warning';
        cameraCanvas.classList.remove('calibration-active');
    } else {
        updateAlert('❌ Please select a larger area (minimum 50x50 pixels).', 'warning');
        
        // Redraw without the failed selection
        if (isTestMode) {
            drawTestPattern();
        } else {
            drawRealCamera();
        }
    }
}

function drawArea(x1, y1, x2, y2, isTemporary = false) {
    const x = Math.min(x1, x2);
    const y = Math.min(y1, y2);
    const width = Math.abs(x2 - x1);
    const height = Math.abs(y2 - y1);
    
    // Skip if area is too small during selection
    if (isTemporary && (width < 10 || height < 10)) {
        return;
    }
    
    // Draw red border - brighter red for temporary selection
    ctx.strokeStyle = isTemporary ? '#ff0000' : '#dc3545';
    ctx.lineWidth = isTemporary ? 3 : 2;
    ctx.setLineDash(isTemporary ? [5, 5] : []);
    ctx.strokeRect(x, y, width, height);
    
    // Fill with semi-transparent red
    if (!isTemporary) {
        ctx.fillStyle = 'rgba(220, 53, 69, 0.2)';
        ctx.fillRect(x, y, width, height);
    } else {
        // Temporary selection - lighter red fill
        ctx.fillStyle = 'rgba(255, 0, 0, 0.1)';
        ctx.fillRect(x, y, width, height);
    }
    
    // Draw label
    ctx.fillStyle = isTemporary ? '#ff0000' : '#dc3545';
    ctx.font = 'bold 14px Arial';
    ctx.textAlign = 'left';
    
    if (!isTemporary) {
        ctx.fillText('🚫 RESTRICTED AREA', x, y - 8);
    } else {
        ctx.fillText(`Selecting: ${width}x${height}`, x, y - 8);
    }
}

    function updateAreaInfo() {
        if (selectedArea) {
            areaInfo.textContent = `Area: ${selectedArea.width}x${selectedArea.height} at (${selectedArea.x},${selectedArea.y})`;
            areaInfo.style.color = '#28a745';
            areaInfo.style.fontWeight = 'bold';
        } else {
            areaInfo.textContent = 'No area selected';
            areaInfo.style.color = '#6c757d';
            areaInfo.style.fontWeight = 'normal';
        }
    }

    // Clear Area Function
    clearAreaBtn.addEventListener('click', () => {
        selectedArea = null;
        updateAreaInfo();
        isCalibrated = false;
        calibrationStatus.textContent = 'Not Set';
        calibrationStatus.className = 'badge bg-warning';
        cameraCanvas.classList.remove('calibration-active');
        
        updateAlert('Area selection cleared. Please select a new restricted area.', 'info');
        logEvent('Restricted area cleared');
        
        // Redraw without area
        if (isTestMode) {
            drawTestPattern();
        } else {
            drawRealCamera();
        }
    });

    // Stop Camera Function
    stopCameraBtn.addEventListener('click', stopCamera);

    function stopCamera() {
        // Stop recording if active
        if (isRecording) {
            stopRecording();
        }
        
        // Stop animation loop
        if (animationFrameId) {
            cancelAnimationFrame(animationFrameId);
            animationFrameId = null;
        }
        
        if (detectionInterval) {
            clearInterval(detectionInterval);
            isMonitoring = false;
        }
        
        if (stream) {
            stream.getTracks().forEach(track => track.stop());
            stream = null;
            window.cameraStream = null;
        }
        
        // Reset states
        isTestMode = false;
        selectedArea = null;
        isCalibrated = false;
        
        // Reset UI
        camera.style.display = 'none';
        cameraCanvas.style.display = 'none';
        cameraPlaceholder.style.display = 'block';
        startCameraBtn.disabled = false;
        stopCameraBtn.disabled = true;
        setReferenceFrameBtn.disabled = true;
        clearAreaBtn.disabled = true;
        testModeBtn.disabled = false;
        stopAlarm();
        
        updateAreaInfo();
        cameraStatus.textContent = 'Click Start Camera to begin';
        
        updateAlert('Camera stopped. Click "Start Camera" to resume monitoring.', 'info');
        updateSystemStatus('inactive', 'bg-secondary');
        intrusionStatus.textContent = 'No Intrusion';
        intrusionStatus.className = 'badge bg-success';
        calibrationStatus.textContent = 'Not Set';
        calibrationStatus.className = 'badge bg-warning';
        recordingIndicator.textContent = 'Inactive';
        recordingIndicator.className = 'badge bg-secondary';
        cameraCanvas.classList.remove('calibration-active', 'intrusion-alert', 'test-mode-active', 'area-selection-active', 'recording-active');
        logEvent('Camera stopped - Monitoring inactive');
    }

    // Stop Alarm Function WITH AUTH
    stopAlarmBtn.addEventListener('click', () => {
        stopAlarm();
        authFetch(`${API_BASE_URL}/api/intrusion/alarm/stop`, { method: 'POST' })
            .then(response => {
                if (response) {
                    logEvent('Alarm stopped manually');
                }
            })
            .catch(error => {
                console.error('Error stopping alarm:', error);
            });
    });

    // Start Monitoring Function WITH AUTH
function startMonitoring() {
    if (isMonitoring) return;
    
    isMonitoring = true;
    
    console.log('🔍 Starting monitoring with stream:', !!stream);
    
    // Ensure we have the stream from camera
    if (!stream && camera.srcObject) {
        stream = camera.srcObject;
        console.log('✅ Stream recovered from camera.srcObject');
    }
    
    // Double check stream availability
    if (!stream) {
        console.error('❌ CRITICAL: No stream available for monitoring!');
        updateAlert('Error: Camera stream not available for recording', 'danger');
        return;
    }
    
    detectionInterval = setInterval(() => {
        if (!isCalibrated || !selectedArea) {
            return; // Don't monitor if not calibrated or no area selected
        }
        
        // For test mode, simulate random intrusions
        if (isTestMode) {
            simulateTestIntrusion();
            return;
        }
        
        // Draw current frame to canvas
        drawRealCamera();
        
        // Crop image to selected area only
        const tempCanvas = document.createElement('canvas');
        const tempCtx = tempCanvas.getContext('2d');
        tempCanvas.width = selectedArea.width;
        tempCanvas.height = selectedArea.height;
        
        tempCtx.drawImage(
            cameraCanvas,
            selectedArea.x, selectedArea.y, selectedArea.width, selectedArea.height,
            0, 0, selectedArea.width, selectedArea.height
        );
        
        const imageData = tempCanvas.toDataURL('image/jpeg', 0.7);
        
        // Send to Flask API for detection WITH AUTH
        authFetch(`${API_BASE_URL}/api/intrusion/detect`, {
            method: 'POST',
            body: JSON.stringify({ 
                image: imageData,
                has_restricted_area: true
            })
        })
        .then(response => {
            if (!response) return;
            return response.json();
        })
        .then(data => {
            console.log('🔍 Backend Detection Response:', data);
            handleDetectionResponse(data);
        })
        .catch(error => {
            console.error('Detection error:', error);
            logEvent('Error connecting to detection server');
        });
    }, 1000); // Check every second
}

    // Simulate intrusion for test mode
    function simulateTestIntrusion() {
        // 10% chance of intrusion in test mode
        const hasIntrusion = Math.random() < 0.1;
        
        const mockData = {
            intruder: hasIntrusion,
            alarm: hasIntrusion,
            recording: hasIntrusion,  // ADD THIS LINE - recording bhi same
            continuous_count: hasIntrusion ? Math.floor(Math.random() * 5) + 1 : 0
        };
        
        console.log('🔍 Test Mode Detection Response:', mockData);
        handleDetectionResponse(mockData);
        
        if (hasIntrusion) {
            logEvent(`🚨 TEST: Intrusion simulated - Alarm & Recording started! (Count: ${mockData.continuous_count})`);
        }
    }

    // Handle Detection Response - ENHANCED WITH RECORDING
function handleDetectionResponse(data) {
    console.log('🔍 handleDetectionResponse called with:', data);
    console.log('🔍 Current states:', { 
        isRecording, 
        stream: !!stream,
        dataRecording: data.recording 
    });
    
    // Update intrusion status
    if (data.intruder) {
        intrusionStatus.textContent = 'Intrusion Detected';
        intrusionStatus.className = 'badge bg-danger';
        cameraCanvas.classList.add('intrusion-alert');
        
        // ============ FIXED: SIMPLIFIED RECORDING LOGIC ============
        if (data.recording === true && !isRecording) {
            console.log('🎥 ✅ Backend says recording=true, starting recording...');
            if (stream) {
                startRecording();
            } else {
                console.log('❌ Cannot start recording: No stream available');
            }
        } else {
            console.log('🔍 Recording condition check:', {
                dataRecording: data.recording,
                isRecording: isRecording,
                shouldStart: (data.recording === true && !isRecording)
            });
        }
        
        // Play alarm if not already playing
        if (data.alarm && alarm.paused) {
            playAlarm();
        }
        
        if (data.continuous_count >= 2) {
            logEvent(`🚨 INTRUSION DETECTED in restricted area! (Count: ${data.continuous_count})`);
        }
    } else {
        intrusionStatus.textContent = 'No Intrusion';
        intrusionStatus.className = 'badge bg-success';
        cameraCanvas.classList.remove('intrusion-alert');
        
        // ============ FIXED: SIMPLIFIED RECORDING STOP LOGIC ============
        if (data.recording === false && isRecording) {
            console.log('⏹️ ✅ Backend says recording=false, stopping recording...');
            stopRecording();
        }
        
        // Stop alarm if no intrusion
        if (!data.alarm && !alarm.paused) {
            stopAlarm();
        }
    }
    
    // Update alarm status
    if (data.alarm) {
        alarmStatus.textContent = 'Active';
        alarmStatus.className = 'badge bg-danger';
        stopAlarmBtn.style.display = 'inline-block';
    } else {
        alarmStatus.textContent = 'Inactive';
        alarmStatus.className = 'badge bg-success';
        stopAlarmBtn.style.display = 'none';
    }
}

    // Play Alarm Function
    function playAlarm() {
        alarm.currentTime = 0;
        alarm.play().catch(e => {
            console.log('Audio play failed:', e);
            // Create beep sound if audio fails
            createBeepSound();
        });
        logEvent('🚨 ALARM TRIGGERED - Intrusion detected in restricted area!');
    }

    // Create beep sound as fallback
    function createBeepSound() {
        try {
            const context = new (window.AudioContext || window.webkitAudioContext)();
            const oscillator = context.createOscillator();
            const gainNode = context.createGain();
            
            oscillator.connect(gainNode);
            gainNode.connect(context.destination);
            
            oscillator.frequency.value = 800;
            oscillator.type = 'sine';
            
            gainNode.gain.setValueAtTime(0.3, context.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, context.currentTime + 0.5);
            
            oscillator.start(context.currentTime);
            oscillator.stop(context.currentTime + 0.5);
        } catch (err) {
            console.log("Audio context not supported:", err);
        }
    }

    // Stop Alarm Function
    function stopAlarm() {
        alarm.pause();
        alarm.currentTime = 0;
        stopAlarmBtn.style.display = 'none';
        alarmStatus.textContent = 'Inactive';
        alarmStatus.className = 'badge bg-success';
    }

    // Update Alert Function
    function updateAlert(message, type) {
        if (!alertDiv) return;
        
        alertDiv.innerHTML = `
            <strong>${type === 'success' ? 'Success:' : type === 'danger' ? 'Error:' : 'Info:'}</strong> ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    }

    // Update System Status Function
    function updateSystemStatus(status, badgeClass) {
        if (!systemStatus) return;
        
        systemStatus.textContent = status === 'active' ? 'Active' : 'Inactive';
        systemStatus.className = `badge ${badgeClass}`;
    }

    // Log Event Function WITH USER INFO
    function logEvent(message) {
        if (!detectionLog) return;
        
        const timestamp = new Date().toLocaleTimeString();
        const user = JSON.parse(localStorage.getItem('user') || '{}');
        const username = user.username || 'Unknown';
        
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        logEntry.innerHTML = `<small>[${timestamp}] [${username}]</small> ${message}`;
        
        detectionLog.appendChild(logEntry);
        detectionLog.scrollTop = detectionLog.scrollHeight;
        
        // Keep only last 50 log entries
        const entries = detectionLog.getElementsByClassName('log-entry');
        if (entries.length > 50) {
            entries[0].remove();
        }
    }

    // Cleanup when leaving page
    window.addEventListener('beforeunload', () => {
        if (isMonitoring || stream || isTestMode) {
            stopCamera();
        }
    });

    // Initialize with user info
    logEvent(`User ${user.username} logged in - System initialized`);
    logEvent('Click Start Camera or Test Mode to begin');
    logEvent('NEW: Auto-recording enabled - Videos save during intrusions');
    console.log('🚀 Restricted Area System Ready with Authentication & Recording Features');
});
</script>