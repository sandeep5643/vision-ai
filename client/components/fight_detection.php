<!-- fight_detection.php -->
<?php
// components/fight_detection.php
?>

<div class="container-fluid pt-4 px-4">
    <div class="row g-4">

        <!-- Header with Stats -->
        <div class="col-12">
            <div class="bg-light rounded p-4 shadow-sm">
                <div class="row align-items-center">
                    <div class="col-md-8">
                        <h2 class="mb-0 text-danger fw-bold">
                            <i class="fa fa-fist-raised me-3 fa-2x"></i>Construction Site Fight Detection
                        </h2>
                        <p class="text-muted mb-0 mt-2">Monitor and prevent physical altercations in real-time</p>
                    </div>
                    <div class="col-md-4 text-end">
                        <div class="d-inline-block bg-white p-3 rounded shadow">
                            <div class="row">
                                <div class="col-6">
                                    <h3 class="text-danger mb-0" id="totalCameras">0</h3>
                                    <small class="text-muted">Cameras</small>
                                </div>
                                <div class="col-6">
                                    <h3 class="text-warning mb-0" id="totalIncidents">0</h3>
                                    <small class="text-muted">Incidents</small>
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
                <h5 class="mb-3 text-primary"><i class="fa fa-video me-2"></i>Add Construction Site Camera</h5>
                
                <form id="fightAddCameraForm">
                    <div class="mb-3">
                        <label class="form-label fw-bold">Camera Name *</label>
                        <input type="text" class="form-control form-control-lg" id="fightCameraName" 
                               placeholder="e.g., Main Gate, Site Center" required>
                    </div>
                    <div class="mb-3">
                        <label class="form-label fw-bold">Camera Location</label>
                        <select class="form-control form-control-lg" id="fightCameraLocation">
                            <option value="Main Gate">Main Gate</option>
                            <option value="Site Office">Site Office</option>
                            <option value="Construction Area">Construction Area</option>
                            <option value="Material Storage">Material Storage</option>
                            <option value="Worker Rest Area">Worker Rest Area</option>
                        </select>
                    </div>
                    <div class="mb-3">
                        <label class="form-label fw-bold">RTSP URL *</label>
                        <input type="text" class="form-control form-control-lg" id="fightRtspUrl" 
                               placeholder="rtsp://username:password@ip:port/stream" required>
                        <small class="text-muted">Format: rtsp://username:password@192.168.1.100:554/stream</small>
                    </div>
                    <button type="submit" class="btn btn-danger btn-lg w-100">
                        <i class="fa fa-plus-circle me-2"></i>Add Fight Detection Camera
                    </button>
                </form>

                <div id="fightAddResultBox" class="mt-3"></div>
            </div>
        </div>

        <!-- Camera List Section -->
        <div class="col-md-6">
            <div class="border rounded p-4 bg-white h-100 shadow">
                <div class="d-flex justify-content-between align-items-center mb-3">
                    <h5 class="mb-0 text-primary"><i class="fa fa-list me-2"></i>Active Cameras</h5>
                    <button class="btn btn-sm btn-outline-primary" onclick="refreshCameraList()">
                        <i class="fa fa-sync"></i> Refresh
                    </button>
                </div>
                <div id="fightCameraList" style="max-height: 400px; overflow-y: auto;">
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
                    <h5 class="mb-0 text-primary fs-3"><i class="fa fa-eye me-3"></i>Live Fight Detection Feeds</h5>
                    <div class="alert alert-danger py-2 mb-0" id="fightAlertBanner" style="display: none;">
                        <i class="fa fa-exclamation-triangle me-2"></i>
                        <span id="fightAlertText"></span>
                    </div>
                </div>
                <div class="row g-4" id="fightCameraFeedsGrid">
                    <div class="col-12 text-center text-muted py-5">
                        <i class="fa fa-video-slash fa-3x mb-3"></i>
                        <h4>Add cameras to see live fight detection</h4>
                        <p class="text-muted">Monitor your construction site for potential fights</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- Recent Incidents Section -->
        <div class="col-12">
            <div class="border rounded p-4 bg-white shadow">
                <h5 class="mb-4 text-primary"><i class="fa fa-history me-2"></i>Recent Fight Incidents</h5>
                <div id="fightIncidentsTable">
                    <table class="table table-hover">
                        <thead class="table-danger">
                            <tr>
                                <th>Time</th>
                                <th>Camera</th>
                                <th>Location</th>
                                <th>People Count</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody id="incidentsBody">
                            <tr>
                                <td colspan="5" class="text-center py-4">No incidents detected yet</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

    </div>
</div>

<script>
const FIGHT_API_BASE = 'http://localhost:5000/api/fight';
let fightCameras = new Map();
let checkFightInterval = null;

document.addEventListener('DOMContentLoaded', function() {
    loadAllCameras();
    loadIncidents();
    startFightMonitoring();
});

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

async function loadAllCameras() {
    const token = getAuthToken();
    const userId = getUserId();
    
    if (!userId) {
        console.error('User ID not found. Please login again.');
        return;
    }
    
    try {
        const response = await fetch(`${FIGHT_API_BASE}/get_cameras?user_id=${userId}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        if (data.success) {
            fightCameras.clear();
            data.cameras.forEach(cam => {
                fightCameras.set(cam.camera_uuid, {
                    uuid: cam.camera_uuid,
                    name: cam.camera_name,
                    location: cam.location,
                    status: cam.status,
                    fight_detected: cam.fight_detected || false,
                    person_count: cam.person_count || 0
                });
            });
            updateCameraList();
            updateCameraFeeds();
            updateStats();
        }
    } catch (err) {
        console.error('Error loading cameras:', err);
    }
}

function loadIncidents() {
    const token = getAuthToken();
    const userId = getUserId();
    
    if (!userId) return;
    
    fetch(`${FIGHT_API_BASE}/get_incidents?user_id=${userId}`, {
        headers: {
            'Authorization': `Bearer ${token}`
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateIncidentsTable(data.incidents);
            document.getElementById('totalIncidents').textContent = data.count;
        }
    })
    .catch(err => console.error('Error loading incidents:', err));
}

function updateStats() {
    document.getElementById('totalCameras').textContent = fightCameras.size;
}

function updateIncidentsTable(incidents) {
    const tbody = document.getElementById('incidentsBody');
    if (!incidents || incidents.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" class="text-center py-4">No incidents detected yet</td>
            </tr>`;
        return;
    }

    let html = '';
    incidents.forEach(incident => {
        const time = new Date(incident.incident_time).toLocaleString();
        html += `
            <tr>
                <td>${time}</td>
                <td>${incident.camera_name || 'Unknown'}</td>
                <td>${incident.location || 'Unknown'}</td>
                <td><span class="badge bg-info">${incident.person_count || 0} people</span></td>
                <td>
                    <span class="badge bg-danger">FIGHT DETECTED</span>
                </td>
            </tr>`;
    });
    tbody.innerHTML = html;
}

document.getElementById('fightAddCameraForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const name = document.getElementById('fightCameraName').value.trim();
    const location = document.getElementById('fightCameraLocation').value;
    const url = document.getElementById('fightRtspUrl').value.trim();
    const userId = getUserId();
    const resultBox = document.getElementById('fightAddResultBox');

    if (!name || !url) {
        showResult('Camera name and RTSP URL are required', 'warning', resultBox);
        return;
    }

    if (!userId) {
        showResult('Please login first', 'danger', resultBox);
        return;
    }

    const token = getAuthToken();
    if (!token) {
        showResult('Authentication token missing', 'danger', resultBox);
        return;
    }

    showResult('Adding camera to construction site...', 'info', resultBox);

    try {
        const response = await fetch(`${FIGHT_API_BASE}/add_camera`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ 
                name, 
                rtsp_url: url,
                location,
                user_id: userId
            })
        });

        const data = await response.json();

        if (data.success) {
            showResult(`✅ ${data.camera_name} added successfully!`, 'success', resultBox);
            document.getElementById('fightAddCameraForm').reset();
            loadAllCameras();
        } else {
            showResult(`❌ ${data.message || 'Failed to add camera'}`, 'danger', resultBox);
        }
    } catch (err) {
        console.error('Add camera error:', err);
        showResult('Network error. Please check server connection.', 'danger', resultBox);
    }
});

function showResult(msg, type, container) {
    container.innerHTML = `
        <div class="alert alert-${type} alert-dismissible fade show mt-3">
            ${msg}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>`;
}

function updateCameraList() {
    const list = document.getElementById('fightCameraList');

    if (fightCameras.size === 0) {
        list.innerHTML = `
            <div class="text-center text-muted py-5">
                <i class="fa fa-video-slash fa-2x mb-3"></i>
                <p>No cameras added yet</p>
            </div>`;
        return;
    }

    let html = '';
    fightCameras.forEach(cam => {
        html += `
            <div class="border-bottom py-3 d-flex justify-content-between align-items-center">
                <div>
                    <strong class="fs-5">${cam.name}</strong><br>
                    <small class="text-muted">${cam.location}</small><br>
                    <small class="${cam.fight_detected ? 'text-danger' : 'text-success'} fw-bold">
                        <i class="fa fa-circle me-1"></i>
                        ${cam.fight_detected ? 'FIGHT DETECTED' : 'MONITORING'}
                    </small>
                    <br>
                    <small class="text-info">
                        <i class="fa fa-users me-1"></i>
                        ${cam.person_count || 0} people
                    </small>
                </div>
                <div>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteFightCamera('${cam.uuid}')">
                        <i class="fa fa-trash"></i>
                    </button>
                </div>
            </div>`;
    });

    list.innerHTML = html;
}

function updateCameraFeeds() {
    const grid = document.getElementById('fightCameraFeedsGrid');

    if (fightCameras.size === 0) {
        grid.innerHTML = `
            <div class="col-12 text-center text-muted py-5">
                <i class="fa fa-video-slash fa-3x mb-3"></i>
                <h4>Add cameras to monitor fights</h4>
                <p class="text-muted">Monitor your construction site for potential fights</p>
            </div>`;
        return;
    }

    let html = '';
    fightCameras.forEach(cam => {
        const feedUrl = `${FIGHT_API_BASE}/video_feed/${cam.uuid}`;
        html += `
            <div class="col-12 col-lg-6">
                <div class="card border-${cam.fight_detected ? 'danger' : 'success'} shadow-lg h-100">
                    <div class="card-header bg-${cam.fight_detected ? 'danger' : 'success'} text-white d-flex justify-content-between align-items-center">
                        <h5 class="mb-0 fw-bold">
                            <i class="fa fa-${cam.fight_detected ? 'exclamation-triangle' : 'video'} me-2"></i>
                            ${cam.name}
                        </h5>
                        <div>
                            <span class="badge bg-light text-dark me-2">
                                ${cam.location}
                            </span>
                            <span class="badge bg-info">
                                <i class="fa fa-users me-1"></i> ${cam.person_count || 0}
                            </span>
                        </div>
                    </div>
                    <div class="position-relative bg-black" style="height: 400px;">
                        <img src="${feedUrl}" 
                             loading="eager"
                             class="w-100 h-100 object-fit-cover"
                             alt="Fight Detection Feed"
                             onerror="this.onerror=null; this.src='https://via.placeholder.com/640x400?text=Camera+Offline'">
                        
                        <div class="position-absolute top-0 start-0 m-3">
                            <span class="badge bg-success shadow-lg">
                                <i class="fa fa-circle me-1"></i> LIVE
                            </span>
                        </div>
                        
                        ${cam.fight_detected ? `
                        <div class="position-absolute top-50 start-50 translate-middle">
                            <div class="alert alert-danger text-center shadow-lg animate__animated animate__pulse animate__infinite">
                                <h3 class="mb-0">
                                    <i class="fa fa-fist-raised me-2"></i>
                                    FIGHT DETECTED!
                                </h3>
                            </div>
                        </div>
                        ` : ''}
                    </div>
                    <div class="card-footer bg-dark text-white">
                        <div class="row align-items-center">
                            <div class="col-6">
                                <small>Status: <span class="text-${cam.fight_detected ? 'danger' : 'success'}">
                                    ${cam.fight_detected ? 'Alert!' : 'Normal'}
                                </span></small>
                            </div>
                            <div class="col-6 text-end">
                                ${cam.fight_detected ? `
                                <button class="btn btn-sm btn-warning me-2" onclick="resolveFightAlert('${cam.uuid}')">
                                    <i class="fa fa-check-circle me-1"></i> Resolve Alert
                                </button>
                                ` : ''}
                                <button class="btn btn-sm btn-outline-light" onclick="deleteFightCamera('${cam.uuid}')">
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

async function deleteFightCamera(uuid) {
    if (!confirm('Are you sure you want to remove this fight detection camera?')) {
        return;
    }

    const token = getAuthToken();
    const userId = getUserId();
    
    if (!userId) {
        showAlert('Please login first', 'danger');
        return;
    }

    try {
        const response = await fetch(`${FIGHT_API_BASE}/delete_camera/${uuid}?user_id=${userId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        const data = await response.json();
        if (data.success) {
            fightCameras.delete(uuid);
            updateCameraList();
            updateCameraFeeds();
            updateStats();
            showAlert('Camera removed successfully', 'success');
        } else {
            showAlert(data.message || 'Failed to remove camera', 'danger');
        }
    } catch (err) {
        console.error('Error deleting camera:', err);
        showAlert('Failed to remove camera', 'danger');
    }
}

// NEW: Resolve fight alert manually
async function resolveFightAlert(uuid) {
    if (!confirm('Clear fight alert and resume normal monitoring?')) {
        return;
    }

    const token = getAuthToken();
    const userId = getUserId();
    
    if (!userId) {
        showAlert('Please login first', 'danger');
        return;
    }

    try {
        const response = await fetch(`${FIGHT_API_BASE}/resolve_fight/${uuid}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ user_id: userId })
        });

        const data = await response.json();
        if (data.success) {
            showAlert('Fight alert cleared! Camera back to normal monitoring.', 'success');
            loadAllCameras(); // Refresh UI
        } else {
            showAlert(data.message || 'Failed to clear alert', 'danger');
        }
    } catch (err) {
        console.error('Error resolving fight:', err);
        showAlert('Failed to clear alert', 'danger');
    }
}

function startFightMonitoring() {
    if (checkFightInterval) clearInterval(checkFightInterval);
    
    checkFightInterval = setInterval(() => {
        const userId = getUserId();
        if (!userId) return;
        
        fightCameras.forEach(async (cam, uuid) => {
            try {
                const token = getAuthToken();
                const response = await fetch(`${FIGHT_API_BASE}/get_cameras?user_id=${userId}`, {
                    headers: {
                        'Authorization': `Bearer ${token}`
                    }
                });
                
                const data = await response.json();
                if (data.success) {
                    const updatedCam = data.cameras.find(c => c.camera_uuid === uuid);
                    if (updatedCam) {
                        const statusChanged = 
                            cam.fight_detected !== updatedCam.fight_detected ||
                            cam.person_count !== updatedCam.person_count;
                        
                        if (statusChanged) {
                            cam.fight_detected = updatedCam.fight_detected || false;
                            cam.person_count = updatedCam.person_count || 0;
                            
                            updateCameraList();
                            updateCameraFeeds();
                            
                            if (updatedCam.fight_detected) {
                                showFightAlert(updatedCam.camera_name, updatedCam.location);
                                loadIncidents();
                            }
                        }
                    }
                }
            } catch (err) {
                console.error('Error checking fight status:', err);
            }
        });
    }, 3000);
}

function showFightAlert(cameraName, location) {
    const alertBanner = document.getElementById('fightAlertBanner');
    const alertText = document.getElementById('fightAlertText');
    
    alertText.textContent = `FIGHT DETECTED at ${location} (${cameraName})`;
    alertBanner.style.display = 'block';
    
    playAlertSound();
    
    setTimeout(() => {
        alertBanner.style.display = 'none';
    }, 10000);
}

function playAlertSound() {
    try {
        const audio = new Audio('https://assets.mixkit.co/sfx/preview/mixkit-alarm-digital-clock-beep-989.mp3');
        audio.volume = 0.7;
        
        const playPromise = audio.play();
        if (playPromise !== undefined) {
            playPromise.catch(error => {
                console.log('Audio autoplay blocked:', error);
                triggerVibration();
            });
        }
    } catch (e) {
        console.log('Audio error:', e);
        triggerVibration();
    }

    triggerVibration();
}

function triggerVibration() {
    if ('vibrate' in navigator) {
        navigator.vibrate([200, 100, 200, 100, 400, 200, 400]);
    }
}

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

function refreshCameraList() {
    loadAllCameras();
    showAlert('Camera list refreshed', 'info');
}
</script>