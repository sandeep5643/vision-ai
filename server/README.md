"# vision_ai_backend" 


Aapka Requirement Clear Hai.

Normal case (dono cameras thik):
Entry camera → entry_time mark kare
Exit camera → exit_time + time_spent mark kare
Emergency case (Entry camera kharab):
Sirf Exit camera chal raha hai → woh entry + exit dono mark kare (entry_time = exit_time, time_spent = 0, status = partial ya left)
Jab Entry camera wapas thik ho jaye:
Automatic normal behavior wapas — Entry camera entry karega, Exit camera exit karega

Yeh sab automatic ho sakta hai bina manual switch ke!
Smart Code Change (Copy-Paste Kar Do)
generate_ee_frames function mein exit wale part ko aise replace kar do:
-=======================================================================-
else:  # exit camera
    action = "EXIT"
    symbol = "❌"
    color = (0, 0, 255)

    # Check karo entry camera active hai ya nahi (ee_cameras mein koi entry type hai?)
    entry_cameras_active = any(
        cam['camera_type'] == 'entry' and cam.get('streaming', False)
        for cam in ee_cameras.values() if cam['user_id'] == user_id
    )

    # Pehle dekho entry record hai ya nahi
    cur.execute("""
        SELECT id, entry_time FROM entry_exit_logs 
        WHERE student_id=%s AND date=%s AND user_id=%s
    """, (student['id'], today, user_id))
    existing = cur.fetchone()

    if existing and existing['entry_time']:
        # Normal case: Entry already hai → sirf exit update karo
        cur.execute("""
            UPDATE entry_exit_logs 
            SET exit_time=%s, status='left',
                time_spent_minutes=TIMESTAMPDIFF(MINUTE, entry_time, %s),
                updated_at=NOW()
            WHERE student_id=%s AND date=%s AND user_id=%s
        """, (now, now, student['id'], today, user_id))
        overlay_text.append(f"{symbol} {student['name']} → EXIT ({confidence}%)")
        logger.info(f"NORMAL EXIT: {student['name']}")

    else:
        # Emergency case: Entry nahi hai (ya entry camera kharab)
        if entry_cameras_active:
            # Entry camera active hai lekin entry nahi hui → shayad miss hua
            note = "(Missed Entry)"
        else:
            # Entry camera inactive → emergency mode
            note = "(Entry Camera Down - Auto Entry)"

        # Entry + Exit dono mark kar do (same time)
        cur.execute("""
            INSERT INTO entry_exit_logs 
            (student_id, student_name, enrollment, class_name, section, roll_no,
             entry_time, exit_time, date, user_id, status, time_spent_minutes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'partial', 0)
            ON DUPLICATE KEY UPDATE
                exit_time=%s, entry_time=%s, status='partial', time_spent_minutes=0
        """, (
            student['id'], student['name'], enrollment,
            student['class_name'], student['section'], student['roll'],
            now, now, today, user_id,
            now, now
        ))
        overlay_text.append(f"⚠️ {symbol} {student['name']} → AUTO EXIT {note} ({confidence}%)")
        logger.info(f"EMERGENCY AUTO EXIT: {student['name']} {note}")

    conn.commit()


entry_exit_report.php
-===================-
<!-- Entry/Exit Report Content -->
<!-- <div id="entry-exit-report-content" class="page-content" style="display: none;">
    <div class="container-fluid pt-4 px-4">
        <div class="row g-4">
            <div class="col-12">
                <div class="bg-light rounded p-4">
                    <h2 class="mb-4">
                        <i class="fa fa-sign-in-alt me-2"></i>Entry & Exit Report
                    </h2> -->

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

                    <!-- Tumhara purana Statistics & Report Table yahan rahega -->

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
                                            <tr>
                                                <td colspan="10" class="text-center py-5 text-muted">
                                                    <i class="fa fa-spinner fa-spin fa-2x mb-3"></i><br>
                                                    Loading report...
                                                </td>
                                            </tr>
                                        </tbody>
                                    </table>
                                </div>
                                <div class="text-muted small mt-2">
                                    Showing <span id="eeLogCount">0</span> of <span id="eeLogTotal">0</span> records
                                </div>
                            </div>
                        </div>
                    </div>
                    <!-- ========== END LOG TABLE ========== -->

                </div>
            </div>
        </div>
    </div>
<!-- </div>

<script>
document.addEventListener('DOMContentLoaded', function() {
    // ← YE CHANGE KIYA: Naya API base for Entry/Exit
    const API_BASE = 'http://localhost:5000/api/entry-exit';
    let eeCameras = new Map();

    const eeForm = document.getElementById('entryExitCameraForm');
    const eeCameraList = document.getElementById('eeCameraList');
    const eeFeedsGrid = document.getElementById('eeCameraFeedsGrid');
    const eeActiveCount = document.getElementById('eeActiveCameraCount');

    async function loadEECameras() {
        try {
            const token = localStorage.getItem('authToken');
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            
            // ← CHANGE: /api/entry-exit/cameras
            const response = await fetch(`${API_BASE}/cameras?user_id=${user.id}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const data = await response.json();

            if (data.success) {
                eeCameras.clear();
                data.cameras.forEach(cam => {
                    eeCameras.set(cam.uuid || cam.id, cam);  // uuid use kar rahe hain ab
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

        // Delete button handlers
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
        // ← CHANGE: /api/entry-exit/cameras/<uuid>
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

    // Add Camera Form Submit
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
                // ← CHANGE: /api/entry-exit/cameras/add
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
                        camera_type: type  // entry or exit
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

    // Initialize on page load
    loadEECameras();

    // Auto refresh every 30 seconds
    setInterval(() => {
        if (document.getElementById('entry-exit-report-content').style.display !== 'none') {
            loadEECameras();
        }
    }, 30000);



    // ====== ENTRY/EXIT LOG FUNCTIONS ======
let currentLogDate = new Date().toISOString().split('T')[0]; // Today

function updateLogDateDisplay() {
    const dateObj = new Date(currentLogDate);
    const options = { day: 'numeric', month: 'short', year: 'numeric' };
    document.getElementById('eeLogDateDisplay').textContent = 
        `(${dateObj.toLocaleDateString('en-GB', options)})`;
}

async function loadEntryExitLog(date = currentLogDate) {
    try {
        const token = localStorage.getItem('authToken');
        const user = JSON.parse(localStorage.getItem('user') || '{}');

        const response = await fetch(`http://localhost:5000/api/entry-exit/logs?date=${date}&user_id=${user.id}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });

        const data = await response.json();

        const tbody = document.getElementById('eeLogTableBody');
        const countSpan = document.getElementById('eeLogCount');
        const totalSpan = document.getElementById('eeLogTotal');

        if (data.success && data.logs.length > 0) {
            let html = '';
            data.logs.forEach((log, index) => {
                const statusBadge = log.status === 'present' 
                    ? '<span class="badge bg-success">Present</span>' 
                    : log.status === 'left' 
                    ? '<span class="badge bg-danger">Left</span>' 
                    : '<span class="badge bg-warning">Partial</span>';

                const timeSpent = log.time_spent && log.time_spent !== '0.00' ? log.time_spent + ' min' : '-';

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
            totalSpan.textContent = data.logs.length;
        } else {
            tbody.innerHTML = `
                <tr>
                    <td colspan="10" class="text-center py-5 text-muted">
                        <i class="fa fa-info-circle fa-2x mb-3"></i><br>
                        No entry/exit records found for this date
                    </td>
                </tr>
            `;
            countSpan.textContent = '0';
            totalSpan.textContent = '0';
        }

    } catch (err) {
        console.error('Load log error:', err);
        document.getElementById('eeLogTableBody').innerHTML = `
            <tr>
                <td colspan="10" class="text-center text-danger py-4">
                    Failed to load log. Check connection.
                </td>
            </tr>
        `;
    }
}

// Initialize date picker with today
document.getElementById('eeLogDatePicker').value = currentLogDate;

// Event Listeners
document.getElementById('eeLogDatePicker').addEventListener('change', function() {
    currentLogDate = this.value;
    updateLogDateDisplay();
    loadEntryExitLog(currentLogDate);
});

document.getElementById('eeRefreshLogBtn').addEventListener('click', function() {
    loadEntryExitLog(currentLogDate);
});

// Load log on page init
updateLogDateDisplay();
loadEntryExitLog(currentLogDate);

// Auto refresh log every 15 seconds
setInterval(() => {
    if (document.getElementById('entry-exit-report-content').style.display !== 'none') {
        loadEntryExitLog(currentLogDate);
    }
}, 15000);



});
</script> -->









# @ppe_bp.route('/video_feed/<uuid>')
# def ppe_video_feed(uuid):
#     if uuid not in ppe_cameras or uuid not in ppe_captures:
#         return "Camera Not Found or Offline", 404

#     cap = ppe_captures[uuid]
#     cam_name = ppe_cameras[uuid]['name']
#     user_id = ppe_cameras[uuid]['user_id']

#     def generate():
#         last_log_time = 0  # Prevent duplicate logs
#         while uuid in ppe_cameras and ppe_cameras[uuid].get('streaming', False):
#             success, frame = cap.read()
#             if not success:
#                 frame = np.zeros((480, 640, 3), dtype=np.uint8)
#                 cv2.putText(frame, "RECONNECTING...", (150, 240),
#                             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
#             else:
#                 frame = cv2.resize(frame, (640, 480))

#             # Helmet Detection
#             results = helmet_model(frame, conf=0.5)[0]  # Confidence threshold 50%
#             helmet_detected = False
#             person_boxes = []
#             helmet_boxes = []

#             for result in results.boxes:
#                 cls = int(result.cls[0])
#                 conf = float(result.conf[0])
#                 box = result.xyxy[0].cpu().numpy()

#                 label = results.names[cls]

#                 if label.lower() in ['person', 'worker', 'head']:  # Person class
#                     person_boxes.append(box)
#                 elif label.lower() in ['helmet', 'hardhat', 'hard-hat', 'hat']:  # Helmet class
#                     helmet_boxes.append(box)
#                     helmet_detected = True

#                 # Draw bounding box
#                 x1, y1, x2, y2 = map(int, box)
#                 color = (0, 255, 0) if 'helmet' in label.lower() else (0, 0, 255)
#                 cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
#                 cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1-10),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

#             # Violation check: Person without helmet
#             current_time = time.time()
#             if current_time - last_log_time > 10:  # Har 10 sec me ek baar log (spam na ho)
#                 no_helmet_count = 0
#                 for p_box in person_boxes:
#                     p_x1, p_y1, p_x2, p_y2 = p_box
#                     head_area = (p_x1, p_y1 - 100, p_x2, p_y1)  # Head ke upar area
#                     has_helmet = False
#                     for h_box in helmet_boxes:
#                         if (h_box[0] < p_x2 and h_box[2] > p_x1 and
#                             h_box[1] < p_y1 and h_box[3] > p_y1 - 100):
#                             has_helmet = True
#                             break
#                     if not has_helmet:
#                         no_helmet_count += 1

#                 if no_helmet_count > 0:
#                     # Log violation
#                     try:
#                         conn = get_db_connection()
#                         cur = conn.cursor()
#                         cur.execute("""
#                             INSERT INTO ppe_helmet_logs 
#                             (user_id, camera_uuid, camera_name, detection_time, status, person_count)
#                             VALUES (%s, %s, %s, NOW(), 'no_helmet', %s)
#                         """, (user_id, uuid, cam_name, no_helmet_count))
#                         conn.commit()
#                         cur.close()
#                         conn.close()
#                         last_log_time = current_time
#                     except Exception as e:
#                         logger.error(f"DB log error: {e}")

#             # Overlay
#             status_text = "ALL WEARING HELMET" if helmet_detected or len(person_boxes)==0 else "VIOLATION: NO HELMET!"
#             status_color = (0, 255, 0) if "ALL" in status_text else (0, 0, 255)
#             cv2.putText(frame, status_text, (10, 70),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.9, status_color, 3)
#             cv2.putText(frame, f"PPE CAMERA: {cam_name}", (10, 30),
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

#             ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
#             if ret:
#                 yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

#             time.sleep(0.01)

#     return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')