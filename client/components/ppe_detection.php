<?php
// client/components/ppe_detection.php
?>
<div id="ppeDetectionWrapper" class="ppe-detection-unique-container">
    <div class="container-fluid pt-4 px-4">
        <div class="row g-4">

            <!-- Header -->
            <div class="col-12">
                <div class="bg-light rounded p-4 shadow-sm">
                    <h2 class="mb-4 text-center text-warning fw-bold">
                        <i class="fa fa-hard-hat me-3 fa-2x"></i>PPE Detection System
                    </h2>
                </div>
            </div>

            <!-- Add Camera + List -->
            <div class="row mb-4">
                <div class="col-md-6">
                    <div class="border rounded p-4 bg-white h-100 shadow">
                        <h5 class="mb-3 text-primary"><i class="fa fa-video me-2"></i>Add RTSP Camera</h5>

                        <form id="ppeAddCameraForm">
                            <div class="mb-3">
                                <label class="form-label fw-bold">Camera Name *</label>
                                <input type="text" class="form-control form-control-lg" id="ppeCameraName" placeholder="e.g., Factory Gate" required>
                            </div>
                            <div class="mb-3">
                                <label class="form-label fw-bold">RTSP URL *</label>
                                <input type="text" class="form-control form-control-lg" id="ppeRtspUrl" placeholder="rtsp://..." required>
                            </div>
                            <button type="submit" class="btn btn-primary btn-lg w-100">
                                <i class="fa fa-plus-circle me-2"></i>Add Camera
                            </button>
                        </form>

                        <div id="ppeAddResultBox" class="mt-3"></div>
                    </div>
                </div>

                <div class="col-md-6">
                    <div class="border rounded p-4 bg-white h-100 shadow">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <h5 class="mb-0 text-primary"><i class="fa fa-list me-2"></i>Your PPE Cameras</h5>
                            <span class="badge bg-primary fs-5 px-4 py-2" id="ppeActiveCameraCount">0</span>
                        </div>
                        <div id="ppeCameraList" style="max-height: 400px; overflow-y: auto;">
                            <div class="text-center text-muted py-5">
                                <p>No cameras added yet</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Live Feeds - BADA AUR CLEAR FRAME -->
            <div class="row mb-5">
                <div class="col-12">
                    <div class="border rounded p-4 bg-white shadow">
                        <h5 class="mb-4 text-primary text-center fs-3"><i class="fa fa-eye me-3"></i>Live PPE Camera Feeds</h5>
                        <div class="row g-5 justify-content-center" id="ppeCameraFeedsGrid">
                            <div class="col-12 text-center text-muted py-5">
                                <h4>Add cameras to see live feeds</h4>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

        </div>
    </div>
</div>

<style>
.ppe-detection-unique-container { 
    background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%);
    min-height: 100vh; 
    font-family: 'Segoe UI', sans-serif;
}

/* Ultra premium card */
.card {
    border: 4px solid #ffc107 !important;
    border-radius: 20px !important;
    transition: all 0.5s ease;
    overflow: hidden;
}
.card:hover {
    transform: translateY(-15px) scale(1.03);
    box-shadow: 0 30px 60px rgba(0,0,0,0.4) !important;
}

/* Big crisp image */
.big-live-feed {
    width: 100%;
    height: 700px;
    object-fit: contain;
    background: #000;
    image-rendering: -webkit-optimize-contrast;
    image-rendering: crisp-edges;
}

/* Badges bigger */
.big-badge {
    font-size: 1.8rem !important;
    padding: 15px 30px !important;
    border-radius: 15px;
}
</style>

<script>
const PPE_API_BASE = 'http://localhost:5000/api/ppe';

let ppeCameras = new Map();

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('ppeAddCameraForm');
    const resultBox = document.getElementById('ppeAddResultBox');

    if (!form) return;

    function getAuthToken() {
        let token = localStorage.getItem('authToken') || localStorage.getItem('token');
        if (!token) {
            const userData = localStorage.getItem('user');
            if (userData) {
                try {
                    const user = JSON.parse(userData);
                    token = user.token || user.authToken;
                } catch (e) {}
            }
        }
        return token || '';
    }

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const name = document.getElementById('ppeCameraName').value.trim();
        const url = document.getElementById('ppeRtspUrl').value.trim();

        if (!name || !url) {
            showResult('Both fields are required', 'warning');
            return;
        }

        const token = getAuthToken();
        if (!token) {
            showResult('Please login again (no token found)', 'danger');
            return;
        }

        showResult('Adding camera...', 'info');

        try {
            const response = await fetch(`${PPE_API_BASE}/add_camera`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ name, rtsp_url: url })
            });

            const data = await response.json();

            if (data.success) {
                showResult(`✅ ${data.camera_name} added and live!`, 'success');
                form.reset();

                ppeCameras.set(data.camera_id, {
                    uuid: data.camera_id,
                    name: data.camera_name,
                    streaming: true
                });

                updateCameraList();
                updateCameraFeeds();
            } else {
                showResult(`❌ ${data.message}`, 'danger');
            }
        } catch (err) {
            console.error('Add camera error:', err);
            showResult('Network error. Check connection.', 'danger');
        }
    });

    function showResult(msg, type) {
        resultBox.innerHTML = `
            <div class="alert alert-${type} alert-dismissible fade show mt-3">
                ${msg}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>`;
    }

    function updateCameraList() {
        const list = document.getElementById('ppeCameraList');
        const count = document.getElementById('ppeActiveCameraCount');

        if (ppeCameras.size === 0) {
            list.innerHTML = `<div class="text-center text-muted py-5"><p>No cameras added yet</p></div>`;
            count.textContent = '0';
            return;
        }

        let html = '';
        ppeCameras.forEach(cam => {
            html += `
                <div class="camera-list-item border-bottom py-3 d-flex justify-content-between align-items-center">
                    <div>
                        <strong class="fs-5">${cam.name}</strong><br>
                        <small class="text-success fw-bold"><i class="fa fa-circle me-1"></i>LIVE</small>
                    </div>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteCamera('${cam.uuid}')">
                        <i class="fa fa-trash"></i>
                    </button>
                </div>`;
        });

        list.innerHTML = html;
        count.textContent = ppeCameras.size;
    }

    function updateCameraFeeds() {
        const grid = document.getElementById('ppeCameraFeedsGrid');

        if (ppeCameras.size === 0) {
            grid.innerHTML = `<div class="col-12 text-center text-muted py-5"><h4>Add cameras to see live feeds</h4></div>`;
            return;
        }

        let html = '';
        ppeCameras.forEach(cam => {
            html += `
                <div class="col-12 col-lg-10 mx-auto mb-5">
                    <div class="card border-warning shadow-lg h-100">
                        <div class="card-header bg-warning text-dark text-center py-4">
                            <h3 class="mb-0 fw-bold"><i class="fa fa-hard-hat me-3"></i>${cam.name}</h3>
                        </div>
                        <div class="position-relative bg-black">
                            <img src="${PPE_API_BASE}/video_feed/${cam.uuid}?t=${Date.now()}" 
                                 loading="eager"
                                 class="big-live-feed"
                                 alt="Live Feed">
                            <!-- BIG LIVE Badge -->
                            <div class="position-absolute top-0 start-0 m-4">
                                <span class="badge bg-success big-badge shadow-lg">● LIVE</span>
                            </div>
                            <!-- Violation Badge -->
                            <div class="position-absolute top-0 end-0 m-4">
                                <span class="badge bg-danger big-badge shadow-lg" id="violation-badge-${cam.uuid}" style="display:none;">⚠ VIOLATION</span>
                            </div>
                        </div>
                        <div class="card-footer bg-dark text-white text-center py-4">
                            <h5 class="mb-0 fw-bold">PPE Detection Active • Real-time Monitoring</h5>
                        </div>
                    </div>
                </div>`;
        });

        grid.innerHTML = html;
    }

    window.deleteCamera = function(uuid) {
        if (confirm('Delete this PPE camera?')) {
            ppeCameras.delete(uuid);
            updateCameraList();
            updateCameraFeeds();
        }
    };

    updateCameraList();
    updateCameraFeeds();

    // Aapke existing JS mein ye functions add karen

async function updatePPEReport(cameraUuid) {
    try {
        const token = getAuthToken();
        const response = await fetch(`${PPE_API_BASE}/get_report/${cameraUuid}`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Display report in a modal or side panel
            const reportDiv = document.getElementById(`ppe-report-${cameraUuid}`);
            if (reportDiv) {
                let html = `
                    <div class="ppe-report-card bg-white border rounded p-3 shadow-sm">
                        <h6 class="mb-3"><i class="fa fa-file-text me-2"></i>Live Detection Report</h6>
                        <div class="bg-light p-3 rounded mb-3" style="font-family: monospace; white-space: pre-line;">
                            ${data.report || "No data"}
                        </div>
                        <div class="row text-center">
                            <div class="col-4">
                                <span class="badge bg-primary">👥 ${data.person_count}</span>
                            </div>
                            <div class="col-4">
                                <span class="badge bg-danger">⚠ ${data.violation_count}</span>
                            </div>
                            <div class="col-4">
                                <small class="text-muted">${new Date(data.timestamp * 1000).toLocaleTimeString()}</small>
                            </div>
                        </div>
                    </div>
                `;
                reportDiv.innerHTML = html;
            }
            
            // Update violation badge if needed
            const violationBadge = document.getElementById(`violation-badge-${cameraUuid}`);
            if (violationBadge) {
                if (data.violation_count > 0) {
                    violationBadge.style.display = 'block';
                    violationBadge.textContent = `⚠ ${data.violation_count} VIOLATIONS`;
                } else {
                    violationBadge.style.display = 'none';
                }
            }
        }
    } catch (err) {
        console.error('Failed to fetch PPE report:', err);
    }
}

// Periodic update for each camera
setInterval(() => {
    ppeCameras.forEach(cam => {
        updatePPEReport(cam.uuid);
    });
}, 5000); // Update every 5 seconds
});
</script>