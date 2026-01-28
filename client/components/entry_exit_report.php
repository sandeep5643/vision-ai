<!-- Entry/Exit Report Content -->
<div id="entry-exit-report-content" class="page-content" style="display: none;">
    <div class="container-fluid pt-4 px-4">
        <div class="row g-4">
            <div class="col-12">
                <div class="bg-light rounded p-4">
                    <h2 class="mb-4">
                        <i class="fa fa-sign-in-alt me-2"></i>Entry & Exit Report
                    </h2>

                    <!-- RTSP Camera Setup Section -->
                    <div class="row mb-4">
                        <div class="col-md-6">
                            <div class="border rounded p-4 bg-white">
                                <h5 class="mb-3">
                                    <i class="fa fa-video me-2"></i>Add RTSP Camera
                                </h5>

                                <form id="entryExitCameraForm">
                                    <div class="mb-3">
                                        <label for="eeCameraName" class="form-label">Camera Name *</label>
                                        <input type="text" class="form-control" id="eeCameraName"
                                               placeholder="e.g., Main Gate Entry, Back Gate Exit" required>
                                    </div>

                                    <div class="mb-3">
                                        <label for="eeRtspUrl" class="form-label">RTSP URL *</label>
                                        <input type="text" class="form-control" id="eeRtspUrl"
                                               placeholder="rtsp://username:password@ip:port/stream" required>
                                        <div class="form-text">Format: rtsp://user:pass@192.168.1.100:554/stream</div>
                                    </div>

                                    <div class="mb-3">
                                        <label for="eeCameraType" class="form-label">Camera Type *</label>
                                        <select class="form-select" id="eeCameraType" required>
                                            <option value="entry">Entry Camera</option>
                                            <option value="exit">Exit Camera</option>
                                        </select>
                                        <small class="text-muted">General cameras Entry/Exit ke liye use nahi honge</small>
                                    </div>

                                    <div class="d-grid">
                                        <button type="submit" class="btn btn-primary" id="addEECameraBtn">
                                            <i class="fa fa-plus-circle me-1"></i>Add Camera
                                        </button>
                                    </div>
                                </form>
                            </div>
                        </div>

                        <div class="col-md-6">
                            <div class="border rounded p-4 bg-white h-100">
                                <div class="d-flex justify-content-between align-items-center mb-3">
                                    <h5 class="mb-0">
                                        <i class="fa fa-list me-2"></i>Your Entry/Exit Cameras
                                    </h5>
                                    <span class="badge bg-primary" id="eeActiveCameraCount">0</span>
                                </div>

                                <div id="eeCameraList" class="camera-list" style="max-height: 300px; overflow-y: auto;">
                                    <div class="text-center text-muted py-4">
                                        <i class="fa fa-spinner fa-spin fa-3x mb-3"></i>
                                        <p>Loading cameras...</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- Live Feeds of Entry & Exit Cameras -->
                    <div class="row mb-4">
                        <div class="col-12">
                            <div class="border rounded p-4 bg-white">
                                <h5 class="mb-3">
                                    <i class="fa fa-eye me-2"></i>Live Entry & Exit Camera Feeds
                                </h5>
                                <div class="row g-3" id="eeCameraFeedsGrid">
                                    <div class="col-12 text-center text-muted py-5">
                                        <i class="fa fa-video-slash fa-4x mb-3 opacity-25"></i>
                                        <h5>No Entry/Exit cameras configured</h5>
                                        <p>Add cameras and select Entry or Exit type</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <!-- ========== ENTRY/EXIT LOG TABLE ========== -->
                    <div class="row mb-4">
                        <div class="col-12">
                            <div class="bg-white rounded p-4 shadow-sm border">
                                <div class="d-flex justify-content-between align-items-center mb-3">
                                    <h5 class="mb-0">
                                        <i class="fa fa-list-alt me-2"></i>Entry & Exit Log 
                                        <span class="text-muted fs-6" id="eeLogDateDisplay">(Loading...)</span>
                                    </h5>
                                    <div class="d-flex gap-2">
                                        <input type="date" class="form-control form-control-sm" id="eeLogDatePicker" style="width:150px;">
                                        <button class="btn btn-sm btn-primary" id="eeRefreshLogBtn">
                                            <i class="fa fa-sync-alt me-1"></i>Refresh
                                        </button>
                                    </div>
                                </div>

                                <div class="table-responsive">
                                    <table class="table table-hover table-bordered align-middle">
                                        <thead class="table-light">
                                            <tr>
                                                <th>SR.</th>
                                                <th>STUDENT NAME</th>
                                                <th>CLASS</th>
                                                <th>SECTION</th>
                                                <th>ROLL NO</th>
                                                <th>ENROLLMENT</th>
                                                <th>ENTRY TIME</th>
                                                <th>EXIT TIME</th>
                                                <th>TIME SPENT</th>
                                                <th>STATUS</th>
                                            </tr>
                                        </thead>
                                        <tbody id="eeLogTableBody">
                                            <!-- Data yahan load hoga -->
                                        </tbody>
                                    </table>
                                </div>
                                <div class="text-muted small mt-2">
                                    Showing <span id="eeLogCount">0</span> records
                                </div>
                            </div>
                        </div>
                    </div>
                    <!-- ========== END LOG TABLE ========== -->

                </div>
            </div>
        </div>
    </div>
</div>

<script>
document.addEventListener('DOMContentLoaded', function() {
    const API_BASE = 'http://localhost:5000/api/entry-exit';
    let eeCameras = new Map();

    // ====== CAMERA FUNCTIONS (unchanged rahega) ======
    const eeForm = document.getElementById('entryExitCameraForm');
    const eeCameraList = document.getElementById('eeCameraList');
    const eeFeedsGrid = document.getElementById('eeCameraFeedsGrid');
    const eeActiveCount = document.getElementById('eeActiveCameraCount');

    async function loadEECameras() {
        try {
            const token = localStorage.getItem('authToken');
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            
            const response = await fetch(`${API_BASE}/cameras?user_id=${user.id}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const data = await response.json();

            if (data.success) {
                eeCameras.clear();
                data.cameras.forEach(cam => {
                    eeCameras.set(cam.uuid || cam.id, cam);
                });
                updateEECameraList();
                updateEEFeeds();
            }
        } catch (err) {
            console.error('EE Cameras load error:', err);
            eeCameraList.innerHTML = `<div class="text-center text-danger py-4"><p>Failed to load cameras</p></div>`;
        }
    }

    function updateEECameraList() {
        if (eeCameras.size === 0) {
            eeCameraList.innerHTML = `<div class="text-center text-muted py-4"><p>No Entry/Exit cameras added yet</p></div>`;
            eeActiveCount.textContent = '0';
            return;
        }

        let html = '';
        let activeCount = 0;

        eeCameras.forEach(cam => {
            const color = cam.camera_type === 'entry' ? 'success' : 'danger';
            const icon = cam.camera_type === 'entry' ? 'sign-in-alt' : 'sign-out-alt';
            const title = cam.camera_type === 'entry' ? 'Entry' : 'Exit';

            html += `
                <div class="camera-list-item">
                    <div style="flex:1">
                        <div class="fw-bold">
                            <i class="fa fa-${icon} text-${color} me-2"></i>${cam.name}
                        </div>
                        <small class="text-muted">
                            <span class="badge bg-${color}">${title.toUpperCase()}</span>
                            ${cam.streaming ? '<span class="badge bg-success ms-2">LIVE</span>' : '<span class="badge bg-secondary ms-2">OFFLINE</span>'}
                        </small>
                    </div>
                    <button class="btn btn-sm btn-outline-danger delete-ee-camera" data-uuid="${cam.uuid}">
                        <i class="fa fa-trash"></i>
                    </button>
                </div>
            `;

            if (cam.streaming) activeCount++;
        });

        eeCameraList.innerHTML = html;
        eeActiveCount.textContent = activeCount;

        document.querySelectorAll('.delete-ee-camera').forEach(btn => {
            btn.addEventListener('click', async function() {
                const uuid = this.dataset.uuid;
                if (confirm('Delete this Entry/Exit camera?')) {
                    await deleteCamera(uuid);
                    loadEECameras();
                }
            });
        });
    }

    async function deleteCamera(uuid) {
        const token = localStorage.getItem('authToken');
        await fetch(`${API_BASE}/cameras/${uuid}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
    }

    function updateEEFeeds() {
        const entryCams = Array.from(eeCameras.values()).filter(c => c.camera_type === 'entry');
        const exitCams = Array.from(eeCameras.values()).filter(c => c.camera_type === 'exit');

        if (entryCams.length === 0 && exitCams.length === 0) {
            eeFeedsGrid.innerHTML = `
                <div class="col-12 text-center text-muted py-5">
                    <i class="fa fa-video-slash fa-4x mb-3 opacity-25"></i>
                    <h5>No Entry/Exit cameras configured</h5>
                    <p>Add cameras above and select Entry or Exit type</p>
                </div>`;
            return;
        }

        let html = '';
        [...entryCams, ...exitCams].forEach(cam => {
            const color = cam.camera_type === 'entry' ? 'success' : 'danger';
            const icon = cam.camera_type === 'entry' ? 'sign-in-alt' : 'sign-out-alt';
            const title = cam.camera_type === 'entry' ? 'Entry' : 'Exit';

            html += `
                <div class="col-md-6 col-lg-4">
                    <div class="card border-${color} shadow-sm">
                        <div class="card-header bg-${color} text-white">
                            <i class="fa fa-${icon} me-2"></i>${title} Camera
                            <span class="badge bg-light text-${color} ms-2">${cam.name}</span>
                        </div>
                        <div class="p-0 position-relative">
                            <img src="${API_BASE}/video_feed/${cam.uuid}" 
                                 class="img-fluid" 
                                 style="height:300px; width:100%; object-fit:cover; background:#000;"
                                 onerror="this.src='https://via.placeholder.com/640x300/${color === 'success' ? '198754' : 'dc3545'}/ffffff?text=${title}+Camera+Offline'">
                            <div class="position-absolute top-0 start-0 m-2">
                                <span class="badge bg-${cam.streaming ? 'success' : 'secondary'}">
                                    ${cam.streaming ? 'LIVE' : 'OFFLINE'}
                                </span>
                            </div>
                        </div>
                        <div class="card-footer bg-light">
                            <small class="text-muted">
                                <i class="fa fa-video me-1"></i>Auto detection active
                            </small>
                        </div>
                    </div>
                </div>
            `;
        });

        eeFeedsGrid.innerHTML = html;
    }

    if (eeForm) {
        eeForm.addEventListener('submit', async function(e) {
            e.preventDefault();

            const name = document.getElementById('eeCameraName').value.trim();
            const url = document.getElementById('eeRtspUrl').value.trim();
            const type = document.getElementById('eeCameraType').value;

            if (!name || !url || !type) {
                alert('All fields are required');
                return;
            }

            const token = localStorage.getItem('authToken');
            const user = JSON.parse(localStorage.getItem('user') || '{}');

            try {
                const response = await fetch(`${API_BASE}/cameras/add`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    },
                    body: JSON.stringify({
                        name: name,
                        rtsp_url: url,
                        user_id: user.id,
                        camera_type: type
                    })
                });

                const result = await response.json();
                if (result.success) {
                    alert('Camera added successfully!');
                    eeForm.reset();
                    loadEECameras();
                } else {
                    alert('Error: ' + (result.message || 'Failed to add camera'));
                }
            } catch (err) {
                console.error('Add camera error:', err);
                alert('Network error. Check console.');
            }
        });
    }

    loadEECameras();
    setInterval(() => {
        if (document.getElementById('entry-exit-report-content').style.display !== 'none') {
            loadEECameras();
        }
    }, 30000);

    // ====== ENTRY/EXIT LOG FUNCTIONS (UPDATED) ======
    let currentLogDate = new Date().toISOString().split('T')[0]; // Today by default

    function formatDateForDisplay(dateStr) {
        const date = new Date(dateStr);
        const options = { day: 'numeric', month: 'long', year: 'numeric' };
        return date.toLocaleDateString('en-GB', options); // e.g., 24 December 2025
    }

    function updateLogDateDisplay() {
        document.getElementById('eeLogDateDisplay').textContent = 
            `(${formatDateForDisplay(currentLogDate)})`;
    }

    function clearTable() {
        document.getElementById('eeLogTableBody').innerHTML = `
            <tr>
                <td colspan="10" class="text-center py-5 text-muted">
                    <i class="fa fa-spinner fa-spin fa-2x mb-3"></i><br>
                    Loading data for ${formatDateForDisplay(currentLogDate)}...
                </td>
            </tr>
        `;
        document.getElementById('eeLogCount').textContent = '0';
    }

    async function loadEntryExitLog(date) {
        clearTable(); // ← Purana data hide kar do

        try {
            const token = localStorage.getItem('authToken');
            const user = JSON.parse(localStorage.getItem('user') || '{}');

            const response = await fetch(`http://localhost:5000/api/entry-exit/logs?date=${date}&user_id=${user.id}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });

            const data = await response.json();

            const tbody = document.getElementById('eeLogTableBody');
            const countSpan = document.getElementById('eeLogCount');

            if (data.success && data.logs && data.logs.length > 0) {
                let html = '';
                data.logs.forEach((log, index) => {
                    const statusBadge = log.status === 'present' 
                        ? '<span class="badge bg-success">Present</span>' 
                        : log.status === 'left' 
                        ? '<span class="badge bg-danger">Left</span>' 
                        : '<span class="badge bg-warning text-dark">Partial</span>';

                    const timeSpent = log.time_spent && parseFloat(log.time_spent) > 0 
                        ? `${parseFloat(log.time_spent).toFixed(1)} min` 
                        : '-';

                    html += `
                        <tr>
                            <td>${index + 1}</td>
                            <td><strong>${log.student_name || '-'}</strong></td>
                            <td>${log.class_name || '-'}</td>
                            <td>${log.section || '-'}</td>
                            <td>${log.roll_no || '-'}</td>
                            <td>${log.enrollment || '-'}</td>
                            <td>${log.entry_time || '-'}</td>
                            <td>${log.exit_time || '-'}</td>
                            <td>${timeSpent}</td>
                            <td>${statusBadge}</td>
                        </tr>
                    `;
                });
                tbody.innerHTML = html;
                countSpan.textContent = data.logs.length;
            } else {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="10" class="text-center py-5 text-muted">
                            <i class="fa fa-info-circle fa-2x mb-3"></i><br>
                            No entry/exit records found for ${formatDateForDisplay(date)}
                        </td>
                    </tr>
                `;
                countSpan.textContent = '0';
            }
        } catch (err) {
            console.error('Load log error:', err);
            document.getElementById('eeLogTableBody').innerHTML = `
                <tr>
                    <td colspan="10" class="text-center text-danger py-4">
                        <i class="fa fa-exclamation-triangle"></i><br>
                        Failed to load data. Please try again.
                    </td>
                </tr>
            `;
            document.getElementById('eeLogCount').textContent = '0';
        }
    }

    // Initialize: Set today date and load today's data
    document.getElementById('eeLogDatePicker').value = currentLogDate;
    updateLogDateDisplay();
    loadEntryExitLog(currentLogDate);

    // Date change → clear old + load new
    document.getElementById('eeLogDatePicker').addEventListener('change', function() {
        currentLogDate = this.value;
        updateLogDateDisplay();
        loadEntryExitLog(currentLogDate);
    });

    // Refresh button
    document.getElementById('eeRefreshLogBtn').addEventListener('click', function() {
        loadEntryExitLog(currentLogDate);
    });

    // Auto refresh every 15 seconds (only current date)
    setInterval(() => {
        if (document.getElementById('entry-exit-report-content').style.display !== 'none') {
            loadEntryExitLog(currentLogDate);
        }
    }, 15000);
});
</script>