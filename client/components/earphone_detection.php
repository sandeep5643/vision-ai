<?php
// client/components/earphone_detection.php
?>

<div class="container-fluid pt-4 px-4">
    <div class="row g-4">
        
        <!-- Header with Stats -->
        <div class="col-12">
            <div class="bg-light rounded p-4 shadow-sm">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h2 class="mb-0 text-danger fw-bold">
                            <i class="fa fa-headphones me-3 fa-2x"></i>Earphone / Headphone Detection
                        </h2>
                        <p class="text-muted mb-0 mt-2">Detect earphones, headphones, and earbuds with PTZ auto-zoom</p>
                    </div>
                    <div class="col-md-4 text-end">
                        <div class="d-inline-block bg-white p-3 rounded shadow">
                            <div class="row">
                                <div class="col-6">
                                    <h3 class="text-danger mb-0" id="totalEarphoneCameras">0</h3>
                                    <small class="text-muted">Cameras</small>
                                </div>
                                <div class="col-6">
                                    <h3 class="text-warning mb-0" id="totalEarphoneDetections">0</h3>
                                    <small class="text-muted">Detections</small>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Add Camera Section -->
        <div class="col-md-6">
            <div class="border rounded p-4 bg-white h-100 shadow">
                <h5 class="mb-3 text-primary"><i class="fa fa-video me-2"></i>Add Earphone Detection Camera</h5>
                
                <form id="earphoneAddCameraForm">
                    <div class="mb-3">
                        <label class="form-label fw-bold">Camera Name *</label>
                        <input type="text" class="form-control form-control-lg" id="earphoneCameraName" 
                               placeholder="e.g., Classroom 1, Library, Exam Hall" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label fw-bold">Camera Type</label>
                        <select class="form-control form-control-lg" id="earphoneCameraType">
                            <option value="fixed">Fixed Camera</option>
                            <option value="ptz">PTZ Camera</option>
                        </select>
                    </div>
                    <div class="mb-3">
                        <label class="form-label fw-bold">RTSP URL *</label>
                        <input type="text" class="form-control form-control-lg" id="earphoneRtspUrl" 
                               placeholder="rtsp://username:password@ip:port/stream" required>
                        <small class="text-muted">Format: rtsp://username:password@192.168.1.100:554/stream</small>
                    </div>
                    <div class="mb-3">
                        <label class="form-label fw-bold">ONVIF Address (for PTZ)</label>
                        <input type="text" class="form-control form-control-lg" id="earphoneOnvifAddress" 
                               placeholder="192.168.1.100">
                        <small class="text-muted">Only required for PTZ cameras</small>
                    </div>
                    <div class="mb-3">
                        <label class="form-label fw-bold">Location</label>
                        <input type="text" class="form-control form-control-lg" id="earphoneLocation" 
                               placeholder="e.g., Main Entrance, Exam Hall, Library">
                    </div>
                    <button type="submit" class="btn btn-danger btn-lg w-100">
                        <i class="fa fa-plus-circle me-2"></i>Add Earphone Detection Camera
                    </button>
                </form>

                <div id="earphoneAddResultBox" class="mt-3"></div>
            </div>
        </div>

        <!-- Camera List Section -->
        <div class="col-md-6">
            <div class="border rounded p-4 bg-white h-100 shadow">
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h5 class="mb-0 text-primary"><i class="fa fa-list me-2"></i>Active Cameras</h5>
                    <button class="btn btn-sm btn-outline-primary" onclick="refreshEarphoneCameraList()">
                        <i class="fa fa-sync"></i> Refresh
                    </button>
                </div>
                <div id="earphoneCameraList" style="max-height: 400px; overflow-y: auto;">
                    <div class="text-center text-muted py-5">
                        <p>No cameras added yet</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Live Feeds Section -->
        <div class="col-12">
            <div class="border rounded p-4 bg-white shadow mb-4">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h5 class="mb-0 text-primary fs-3"><i class="fa fa-eye me-3"></i>Live Earphone Detection Feeds</h5>
                    <div class="alert alert-warning py-2 mb-0" id="earphoneAlertBanner" style="display: none;">
                        <i class="fa fa-headphones me-2"></i>
                        <span id="earphoneAlertText"></span>
                    </div>
                </div>
                <div class="row g-4" id="earphoneCameraFeedsGrid">
                    <div class="col-12 text-center text-muted py-5">
                        <i class="fa fa-video-slash fa-3x mb-3"></i>
                        <h4>Add cameras to see live earphone detection</h4>
                        <p class="text-muted">Monitor for earphones, headphones, and earbuds in real-time</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Recent Detections Section -->
        <div class="col-12">
            <div class="border rounded p-4 bg-white shadow">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h5 class="mb-0 text-primary"><i class="fa fa-history me-2"></i>Recent Earphone Detections</h5>
                    <div class="btn-group">
                        <button class="btn btn-sm btn-outline-primary" onclick="loadEarphoneDetections()">
                            <i class="fa fa-sync"></i> Refresh
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="clearEarphoneDetections()">
                            <i class="fa fa-trash"></i> Clear All
                        </button>
                    </div>
                </div>
                <div id="earphoneDetectionsTable">
                    <table class="table table-hover">
                        <thead class="table-warning">
                            <tr>
                                <th>Time</th>
                                <th>Camera</th>
                                <th>Type</th>
                                <th>Confidence</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody id="earphoneDetectionsBody">
                            <tr>
                                <td colspan="5" class="text-center py-4">No detections yet</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <!-- PTZ Controls Section -->
        <div class="col-12">
            <div class="border rounded p-4 bg-white shadow">
                <h5 class="mb-3 text-primary"><i class="fa fa-gamepad me-2"></i>PTZ Camera Controls</h5>
                <div class="row">
                    <div class="col-md-4 mb-3">
                        <label class="form-label">Select PTZ Camera</label>
                        <select id="ptzCameraSelect" class="form-select">
                            <option value="">Select PTZ Camera</option>
                        </select>
                    </div>
                    <div class="col-md-8">
                        <label class="form-label">Controls</label>
                        <div class="btn-group d-flex flex-wrap gap-2">
                            <button class="btn btn-outline-primary" onclick="controlEarphonePTZ('left')" disabled id="btnLeft">
                                <i class="fa fa-arrow-left"></i> Left
                            </button>
                            <button class="btn btn-outline-primary" onclick="controlEarphonePTZ('up')" disabled id="btnUp">
                                <i class="fa fa-arrow-up"></i> Up
                            </button>
                            <button class="btn btn-outline-primary" onclick="controlEarphonePTZ('right')" disabled id="btnRight">
                                <i class="fas fa-arrow-right"></i> Right
                            </button>
                            <button class="btn btn-outline-primary" onclick="controlEarphonePTZ('down')" disabled id="btnDown">
                                <i class="fas fa-arrow-down"></i> Down
                            </button>
                            <button class="btn btn-success" onclick="controlEarphonePTZ('zoomin')" disabled id="btnZoomIn">
                                <i class="fas fa-search-plus"></i> Zoom In
                            </button>
                            <button class="btn btn-warning" onclick="controlEarphonePTZ('zoomout')" disabled id="btnZoomOut">
                                <i class="fas fa-search-minus"></i> Zoom Out
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

    </div>
</div>

<script>
// ==================== EARPHONE DETECTION FUNCTIONS ====================

const EARPHONE_API_BASE = 'http://localhost:5000/api/earphone';
let earphoneCameras = new Map();
let earphoneDetections = [];
let earphoneCheckInterval = null;
let isEarphoneInitialized = false;

// Main initialization function
function initEarphoneSystem() {
    console.log('🎧 Initializing Earphone Detection System');
    
    // Check if already initialized
    if (isEarphoneInitialized) {
        console.log('🔄 Earphone detection already initialized, refreshing data only');
        refreshEarphoneData();
        return;
    }
    
    // Load initial data
    loadAllEarphoneCameras();
    loadEarphoneDetections();
    
    // Setup form submission
    setupEarphoneForm();
    
    // Start monitoring
    startEarphoneMonitoring();
    
    // Mark as initialized
    isEarphoneInitialized = true;
    
    console.log('✅ Earphone Detection System initialized successfully');
}

// Refresh data without reinitializing everything
function refreshEarphoneData() {
    console.log('🔄 Refreshing earphone data');
    loadAllEarphoneCameras();
    loadEarphoneDetections();
}

// Setup form submission
function setupEarphoneForm() {
    const form = document.getElementById('earphoneAddCameraForm');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            addEarphoneCamera();
        });
    }
}

function getUserId() {
    try {
        const user = JSON.parse(localStorage.getItem('user'));
        return user.id || user.user_id || '';
    } catch (e) {
        console.error('Error getting user_id:', e);
        return '';
    }
}

function getAuthToken() {
    let token = localStorage.getItem('authToken') || localStorage.getItem('token');
    if (!token && localStorage.getItem('user')) {
        try {
            const user = JSON.parse(localStorage.getItem('user'));
            token = user.token || user.authToken;
        } catch (e) {}
    }
    return token || '';
}

async function loadAllEarphoneCameras() {
    const token = getAuthToken();
    
    try {
        const response = await fetch(`${EARPHONE_API_BASE}/cameras`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        if (data.success) {
            earphoneCameras.clear();
            data.cameras.forEach(cam => {
                earphoneCameras.set(cam.id, {
                    id: cam.id,
                    name: cam.camera_name,
                    type: cam.camera_type,
                    rtsp_url: cam.rtsp_url,
                    onvif_address: cam.onvif_address,
                    location: cam.location || 'Unknown',
                    is_active: cam.is_active,
                    detection_active: false
                });
            });
            updateEarphoneCameraList();
            updateEarphoneCameraFeeds();
            updateEarphoneStats();
            updatePTZSelect();
        } else {
            console.error('Failed to load cameras:', data.message);
        }
    } catch (err) {
        console.error('Error loading earphone cameras:', err);
        showAlert('Failed to load cameras. Make sure Flask server is running.', 'danger');
    }
}

async function addEarphoneCamera() {
    const name = document.getElementById('earphoneCameraName').value.trim();
    const type = document.getElementById('earphoneCameraType').value;
    const url = document.getElementById('earphoneRtspUrl').value.trim();
    const onvifAddress = document.getElementById('earphoneOnvifAddress').value.trim();
    const location = document.getElementById('earphoneLocation').value.trim();
    const resultBox = document.getElementById('earphoneAddResultBox');

    if (!name || !url) {
        showResult('Camera name and RTSP URL are required', 'warning', resultBox);
        return;
    }

    const token = getAuthToken();
    if (!token) {
        showResult('Please login first', 'danger', resultBox);
        return;
    }

    showResult('Adding earphone detection camera...', 'info', resultBox);

    try {
        const response = await fetch(`${EARPHONE_API_BASE}/cameras/add`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ 
                camera_name: name,
                rtsp_url: url,
                camera_type: type,
                onvif_address: onvifAddress || null,
                location: location || 'Unknown',
                is_active: true
            })
        });

        const data = await response.json();

        if (data.success) {
            showResult(`✅ ${name} added successfully!`, 'success', resultBox);
            document.getElementById('earphoneAddCameraForm').reset();
            loadAllEarphoneCameras();
        } else {
            showResult(`❌ ${data.message || 'Failed to add camera'}`, 'danger', resultBox);
        }
    } catch (err) {
        console.error('Add camera error:', err);
        showResult('Network error. Please check server connection.', 'danger', resultBox);
    }
}

function showResult(msg, type, container) {
    if (!container) return;
    container.innerHTML = `
        <div class="alert alert-${type} alert-dismissible fade show mt-3">
            ${msg}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>`;
}

function updateEarphoneCameraList() {
    const list = document.getElementById('earphoneCameraList');
    if (!list) return;

    if (earphoneCameras.size === 0) {
        list.innerHTML = `
            <div class="text-center text-muted py-5">
                <i class="fa fa-video-slash fa-2x mb-3"></i>
                <p>No cameras added yet</p>
            </div>`;
        return;
    }

    let html = '';
    earphoneCameras.forEach(cam => {
        html += `
            <div class="border-bottom py-3 d-flex justify-content-between align-items-center">
                <div>
                    <strong class="fs-5">${cam.name}</strong><br>
                    <small class="text-muted">${cam.location}</small><br>
                    <small class="${cam.is_active ? 'text-success' : 'text-secondary'} fw-bold">
                        <i class="fa fa-circle me-1"></i>
                        ${cam.is_active ? 'ACTIVE' : 'INACTIVE'}
                    </small>
                    <br>
                    <small class="text-info">
                        <i class="fa fa-video me-1"></i>
                        ${cam.type.toUpperCase()}
                    </small>
                </div>
                <div>
                    <button class="btn btn-sm btn-${cam.detection_active ? 'danger' : 'success'} me-2" 
                            onclick="toggleEarphoneDetection(${cam.id})">
                        <i class="fa fa-${cam.detection_active ? 'stop' : 'play'}"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteEarphoneCamera(${cam.id})">
                        <i class="fa fa-trash"></i>
                    </button>
                </div>
            </div>`;
    });

    list.innerHTML = html;
}

function updateEarphoneCameraFeeds() {
    const grid = document.getElementById('earphoneCameraFeedsGrid');
    if (!grid) return;

    if (earphoneCameras.size === 0) {
        grid.innerHTML = `
            <div class="col-12 text-center text-muted py-5">
                <i class="fa fa-video-slash fa-3x mb-3"></i>
                <h4>Add cameras to monitor earphones</h4>
                <p class="text-muted">Monitor for earphones, headphones, and earbuds in real-time</p>
            </div>`;
        return;
    }

    let html = '';
    earphoneCameras.forEach(cam => {
        // No more fake random detection - only show if detection thread is active
        const isDetecting = cam.detection_active;

        html += `
            <div class="col-12 col-lg-6">
                <div class="card border-${isDetecting ? 'warning' : 'success'} shadow-lg h-100">
                    <div class="card-header bg-${isDetecting ? 'warning' : 'success'} text-white d-flex justify-content-between align-items-center">
                        <h5 class="mb-0 fw-bold">
                            <i class="fa fa-${isDetecting ? 'headphones' : 'video'} me-2"></i>
                            ${cam.name}
                        </h5>
                        <div>
                            <span class="badge bg-light text-dark me-2">
                                ${cam.location}
                            </span>
                            <span class="badge bg-info">
                                <i class="fa fa-${cam.type === 'ptz' ? 'gamepad' : 'video'} me-1"></i> ${cam.type.toUpperCase()}
                            </span>
                        </div>
                    </div>
                    <div class="position-relative bg-black" style="height: 400px;">
                        <!-- Real RTSP Stream -->
                        <img src="${EARPHONE_API_BASE}/stream/${cam.id}" 
                             loading="eager"
                             class="w-100 h-100 object-fit-cover" 
                             alt="Live Feed - ${cam.name}"
                             onerror="this.src='https://via.placeholder.com/640x400/f00/fff?text=Stream+Failed'; this.onerror=null;">

                        <!-- Live/Detecting Badge -->
                        <div class="position-absolute top-0 start-0 m-3">
                            <span class="badge bg-${isDetecting ? 'warning' : 'success'} shadow-lg">
                                <i class="fa fa-circle me-1"></i> ${isDetecting ? 'DETECTING' : 'LIVE'}
                            </span>
                        </div>

                        <!-- No big fake alert anymore -->
                    </div>
                    <div class="card-footer bg-dark text-white">
                        <div class="row align-items-center">
                            <div class="col-6">
                                <small>Status: <span class="text-${isDetecting ? 'warning' : 'success'}">
                                    ${isDetecting ? 'Detecting...' : 'Normal'}
                                </span></small>
                            </div>
                            <div class="col-6 text-end">
                                ${cam.type === 'ptz' ? `
                                <button class="btn btn-sm btn-outline-light me-2" onclick="testPTZCamera(${cam.id})">
                                    <i class="fa fa-gamepad"></i> Test PTZ
                                </button>
                                ` : ''}
                                <button class="btn btn-sm btn-outline-light" onclick="deleteEarphoneCamera(${cam.id})">
                                    <i class="fa fa-trash"></i> Remove
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>`;
    });

    grid.innerHTML = html;
}

async function toggleEarphoneDetection(cameraId) {
    const camera = earphoneCameras.get(cameraId);
    if (!camera) return;

    const token = getAuthToken();
    const endpoint = camera.detection_active ? 'stop' : 'start';

    try {
        const response = await fetch(`${EARPHONE_API_BASE}/detection/${endpoint}/${cameraId}`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        const data = await response.json();
        if (data.success) {
            camera.detection_active = !camera.detection_active;
            updateEarphoneCameraList();
            updateEarphoneCameraFeeds();
            showAlert(`Detection ${camera.detection_active ? 'started' : 'stopped'} for ${camera.name}`, 'success');
        }
    } catch (err) {
        console.error('Toggle detection error:', err);
        showAlert('Failed to toggle detection', 'danger');
    }
}

async function deleteEarphoneCamera(cameraId) {
    if (!confirm('Are you sure you want to remove this earphone detection camera?')) {
        return;
    }

    const token = getAuthToken();

    try {
        const response = await fetch(`${EARPHONE_API_BASE}/cameras/delete/${cameraId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        const data = await response.json();
        if (data.success) {
            earphoneCameras.delete(cameraId);
            updateEarphoneCameraList();
            updateEarphoneCameraFeeds();
            updateEarphoneStats();
            showAlert('Camera removed successfully', 'success');
        } else {
            showAlert(data.message || 'Failed to remove camera', 'danger');
        }
    } catch (err) {
        console.error('Error deleting camera:', err);
        showAlert('Failed to remove camera', 'danger');
    }
}

function updatePTZSelect() {
    const select = document.getElementById('ptzCameraSelect');
    if (!select) return;

    select.innerHTML = '<option value="">Select PTZ Camera</option>';
    
    earphoneCameras.forEach(cam => {
        if (cam.type === 'ptz') {
            select.innerHTML += `<option value="${cam.id}">${cam.name}</option>`;
        }
    });

    select.addEventListener('change', function() {
        const enabled = this.value !== '';
        ['btnLeft', 'btnUp', 'btnRight', 'btnDown', 'btnZoomIn', 'btnZoomOut'].forEach(id => {
            const btn = document.getElementById(id);
            if (btn) btn.disabled = !enabled;
        });
    });
}

async function controlEarphonePTZ(action) {
    const cameraId = document.getElementById('ptzCameraSelect').value;
    if (!cameraId) {
        showAlert('Please select a PTZ camera first', 'warning');
        return;
    }

    const token = getAuthToken();

    try {
        const response = await fetch(`${EARPHONE_API_BASE}/ptz/control`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ 
                camera_id: parseInt(cameraId), 
                action: action 
            })
        });

        const data = await response.json();
        showAlert(data.message || `PTZ command ${action} sent`, 'info');
    } catch (err) {
        console.error('PTZ control error:', err);
        showAlert('Failed to send PTZ command', 'danger');
    }
}

async function loadEarphoneDetections() {
    const token = getAuthToken();

    try {
        const response = await fetch(`${EARPHONE_API_BASE}/detections/recent`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        const data = await response.json();
        if (data.success) {
            earphoneDetections = data.detections || [];
            updateEarphoneDetectionsTable();
            updateEarphoneStats();
        }
    } catch (err) {
        console.error('Error loading detections:', err);
    }
}

function updateEarphoneDetectionsTable() {
    const tbody = document.getElementById('earphoneDetectionsBody');
    if (!tbody) return;

    if (!earphoneDetections || earphoneDetections.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="text-center py-4">No detections yet</td>
            </tr>`;
        return;
    }

    let html = '';
    earphoneDetections.forEach(detection => {
        const time = new Date(detection.detection_time).toLocaleString();
        const typeBadge = detection.detection_type === 'earphone' ? 'danger' :
                         detection.detection_type === 'headphone' ? 'warning' : 'info';
        
        html += `
            <tr>
                <td>${time}</td>
                <td>${detection.camera_name || 'Unknown'}</td>
                <td>
                    <span class="badge bg-${typeBadge}">
                        ${detection.detection_type.toUpperCase()}
                    </span>
                </td>
                <td>
                    <span class="badge bg-info">${(detection.confidence * 100).toFixed(1)}%</span>
                </td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="viewDetectionDetails(${detection.id})">
                        <i class="fa fa-eye"></i>
                    </button>
                </td>
            </tr>`;
    });

    tbody.innerHTML = html;
}

async function clearEarphoneDetections() {
    if (!confirm('Are you sure you want to clear all earphone detections?')) {
        return;
    }

    const token = getAuthToken();

    try {
        const response = await fetch(`${EARPHONE_API_BASE}/detections/clear`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ days: 0 })
        });

        const data = await response.json();
        if (data.success) {
            earphoneDetections = [];
            updateEarphoneDetectionsTable();
            updateEarphoneStats();
            showAlert('All detections cleared successfully', 'success');
        }
    } catch (err) {
        console.error('Error clearing detections:', err);
        showAlert('Failed to clear detections', 'danger');
    }
}

function updateEarphoneStats() {
    const cameraCount = document.getElementById('totalEarphoneCameras');
    const detectionCount = document.getElementById('totalEarphoneDetections');
    
    if (cameraCount) cameraCount.textContent = earphoneCameras.size;
    if (detectionCount) detectionCount.textContent = earphoneDetections.length;
}

function viewDetectionDetails(detectionId) {
    alert(`Viewing detection details for ID: ${detectionId}\n\nThis would open a modal with detailed information.`);
}

function startEarphoneMonitoring() {
    // Clear any existing interval
    if (earphoneCheckInterval) {
        clearInterval(earphoneCheckInterval);
        earphoneCheckInterval = null;
    }
    
    // Start new interval
    earphoneCheckInterval = setInterval(() => {
        loadEarphoneDetections();
    }, 5000);
}

function showEarphoneAlert(cameraName, location) {
    const alertBanner = document.getElementById('earphoneAlertBanner');
    const alertText = document.getElementById('earphoneAlertText');
    
    if (alertBanner && alertText) {
        alertText.textContent = `EARPHONE DETECTED at ${location} (${cameraName})`;
        alertBanner.style.display = 'block';
        
        playEarphoneAlertSound();
        
        setTimeout(() => {
            alertBanner.style.display = 'none';
        }, 8000);
    }
}

function playEarphoneAlertSound() {
    try {
        const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-alarm-digital-clock-beep-989.mp3');
        audio.volume = 0.5;
        audio.play().catch(e => console.log('Audio play failed:', e));
    } catch (e) {
        console.log('Audio error:', e);
    }
}

function testPTZCamera(cameraId) {
    const camera = earphoneCameras.get(cameraId);
    if (camera) {
        alert(`Testing PTZ controls for ${camera.name}\n\nCamera ID: ${cameraId}\nONVIF Address: ${camera.onvif_address || 'Not configured'}`);
    }
}

function refreshEarphoneCameraList() {
    loadAllEarphoneCameras();
    showAlert('Camera list refreshed', 'info');
}

// Cleanup function to stop monitoring when leaving page
function cleanupEarphoneDetection() {
    if (earphoneCheckInterval) {
        clearInterval(earphoneCheckInterval);
        earphoneCheckInterval = null;
    }
    isEarphoneInitialized = false;
    console.log('🧹 Earphone detection cleaned up');
}

// Utility function to show alerts
function showAlert(message, type) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed top-0 end-0 m-3`;
    alertDiv.style.zIndex = '1050';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 3000);
}

// Global function for index.php to call
window.initializeEarphoneDetection = function() {
    console.log('🎧 Earphone Detection called from switchPage');
    initEarphoneSystem();  // <--- WITHOUT "window." — local main function call kar
};


</script>

<style>
.card.border-warning {
    border: 2px solid #ffc107 !important;
}

.card.border-success {
    border: 2px solid #198754 !important;
}

.bg-warning {
    background-color: #ffc107 !important;
}

.bg-success {
    background-color: #198754 !important;
}

.bg-danger {
    background-color: #dc3545 !important;
}

.animate__animated {
    animation-duration: 1s;
    animation-fill-mode: both;
}

.animate__pulse {
    animation-name: pulse;
}

@keyframes pulse {
    from {
        transform: scale3d(1, 1, 1);
    }
    50% {
        transform: scale3d(1.05, 1.05, 1.05);
    }
    to {
        transform: scale3d(1, 1, 1);
    }
}

.table-warning {
    background-color: #fff3cd !important;
}

.table-warning th {
    background-color: #ffc107 !important;
    color: #000;
}

.card {
    transition: transform 0.3s, box-shadow 0.3s;
}

.card:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 20px rgba(0,0,0,0.1) !important;
}

.bg-black {
    background-color: #000;
}

.object-fit-cover {
    object-fit: cover;
}
</style>