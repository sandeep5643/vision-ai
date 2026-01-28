<?php
// components/mark_attendance.php
?>
<!-- Mark Attendance Content -->
<div id="attendance-content" class="page-content" style="display: none;">
    <div class="container-fluid pt-4 px-4">
        <div class="row g-4">
            <div class="col-12">
                <div class="bg-light rounded p-4">
                    <h2 class="mb-4">
                        <i class="fa fa-calendar-check me-2"></i>Mark Attendance (Face Recognition)
                    </h2>
                    
                    <!-- Auto-Attendance Dashboard Section -->
                    <div class="row mb-4">
                        <div class="col-12">
                            <div class="border rounded p-4 bg-white">
                                <div class="d-flex justify-content-between align-items-center mb-3">
                                    <h5 class="mb-0">
                                        <i class="fa fa-robot me-2"></i>Auto Attendance Dashboard
                                    </h5>
                                    <button type="button" class="btn btn-outline-primary btn-sm" id="refreshAutoDashboardBtn">
                                        <i class="fa fa-sync-alt me-1"></i>Refresh
                                    </button>
                                </div>
                                
                                <div id="autoAttendanceDashboard">
                                    <div class="text-center text-muted py-4">
                                        <i class="fa fa-spinner fa-spin fa-3x mb-3"></i>
                                        <p>Loading auto-attendance dashboard...</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- RTSP Camera Setup Section -->
                    <div class="row mb-4">
                        <div class="col-md-6">
                            <div class="border rounded p-4 bg-white">
                                <h5 class="mb-3">
                                    <i class="fa fa-video-camera me-2"></i>Add RTSP Camera
                                </h5>
                                
                                <!-- Add RTSP Camera Form -->
                                <form id="rtspCameraForm">
                                    <div class="mb-3">
                                        <label for="cameraName" class="form-label">Camera Name *</label>
                                        <input type="text" class="form-control" id="cameraName" 
                                               placeholder="e.g., Main Entrance, Classroom 101" required>
                                        <div class="form-text">Give a descriptive name for this camera</div>
                                    </div>
                                    
                                    <div class="mb-3">
                                        <label for="rtspUrl" class="form-label">RTSP URL *</label>
                                        <input type="text" class="form-control" id="rtspUrl" 
                                               placeholder="e.g., rtsp://username:password@192.168.1.100:554/stream1" required>
                                        <div class="form-text">
                                            Format: rtsp://username:password@ip_address:port/stream_path
                                        </div>
                                    </div>
                                    
                                    <div class="mb-3">
                                        <label for="cameraPosition" class="form-label">Camera Position</label>
                                        <select class="form-select" id="cameraPosition">
                                            <option value="entrance">Entrance</option>
                                            <option value="classroom">Classroom</option>
                                            <option value="corridor">Corridor</option>
                                            <option value="auditorium">Auditorium</option>
                                            <option value="library">Library</option>
                                            <option value="other">Other</option>
                                        </select>
                                    </div>
                                    
                                    <div class="d-grid gap-2">
                                        <button type="submit" class="btn btn-primary" id="addCameraBtn">
                                            <i class="fa fa-plus-circle me-1"></i>Add Camera
                                        </button>
                                    </div>
                                </form>
                            </div>
                        </div>
                        
                        <div class="col-md-6">
                            <!-- Cameras List -->
                            <div class="border rounded p-4 bg-white h-100">
                                <div class="d-flex justify-content-between align-items-center mb-3">
                                    <h5 class="mb-0">
                                        <i class="fa fa-list me-2"></i>Your Cameras
                                    </h5>
                                    <span class="badge bg-primary" id="activeCameraCount">0</span>
                                </div>
                                
                                <div id="cameraList" class="camera-list" style="max-height: 300px; overflow-y: auto;">
                                    <div class="text-center text-muted py-4">
                                        <i class="fa fa-spinner fa-spin fa-3x mb-3"></i>
                                        <p>Loading cameras...</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Camera Previews Section -->
                    <div class="row">
                        <div class="col-12">
                            <div class="border rounded p-4 bg-white">
                                <div class="d-flex justify-content-between align-items-center mb-3">
                                    <h5 class="mb-0">
                                        <i class="fa fa-eye me-2"></i>Live Camera Feeds
                                    </h5>
                                    <button type="button" class="btn btn-outline-success btn-sm" id="refreshCamerasBtn">
                                        <i class="fa fa-sync-alt me-1"></i>Refresh
                                    </button>
                                </div>
                                
                                <!-- Live Video Feeds Grid -->
                                <div class="row g-3" id="cameraFeedsGrid">
                                    <div class="col-md-12 text-center text-muted py-5">
                                        <i class="fa fa-video-camera fa-4x mb-3 opacity-25"></i>
                                        <h5>No cameras added yet</h5>
                                        <p class="mb-0">Add cameras to see live feeds</p>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Auto Attendance Statistics -->
                    <div class="row mt-4">
                        <div class="col-12">
                            <div class="border rounded p-4 bg-white">
                                <h5 class="mb-3">
                                    <i class="fa fa-chart-bar me-2"></i>Auto Attendance Statistics
                                </h5>
                                
                                <div class="row" id="autoAttendanceStats">
                                    <div class="col-md-3 text-center">
                                        <div class="stat-box border rounded p-3">
                                            <div class="stat-icon mb-2">
                                                <i class="fa fa-robot fa-2x text-primary"></i>
                                            </div>
                                            <h4 class="mb-1" id="todayAutoCount">0</h4>
                                            <p class="text-muted mb-0">Today's Auto Attendance</p>
                                        </div>
                                    </div>
                                    
                                    <div class="col-md-3 text-center">
                                        <div class="stat-box border rounded p-3">
                                            <div class="stat-icon mb-2">
                                                <i class="fa fa-user-check fa-2x text-success"></i>
                                            </div>
                                            <h4 class="mb-1" id="uniqueStudentsCount">0</h4>
                                            <p class="text-muted mb-0">Unique Students</p>
                                        </div>
                                    </div>
                                    
                                    <div class="col-md-3 text-center">
                                        <div class="stat-box border rounded p-3">
                                            <div class="stat-icon mb-2">
                                                <i class="fa fa-bullseye fa-2x text-info"></i>
                                            </div>
                                            <h4 class="mb-1" id="avgConfidence">0%</h4>
                                            <p class="text-muted mb-0">Avg Confidence</p>
                                        </div>
                                    </div>
                                    
                                    <div class="col-md-3 text-center">
                                        <div class="stat-box border rounded p-3">
                                            <div class="stat-icon mb-2">
                                                <i class="fa fa-video fa-2x text-warning"></i>
                                            </div>
                                            <h4 class="mb-1" id="activeCamerasCount">0</h4>
                                            <p class="text-muted mb-0">Active Cameras</p>
                                        </div>
                                    </div>
                                </div>
                                
                                <!-- Recent Auto Attendance -->
                                <div class="mt-4">
                                    <h6 class="mb-3">
                                        <i class="fa fa-history me-1"></i>Recent Auto Attendance
                                    </h6>
                                    <div class="table-responsive">
                                        <table class="table table-hover">
                                            <thead class="table-light">
                                                <tr>
                                                    <th>Student</th>
                                                    <th>Class</th>
                                                    <th>Time</th>
                                                    <th>Confidence</th>
                                                    <th>Camera</th>
                                                </tr>
                                            </thead>
                                            <tbody id="recentAttendanceTable">
                                                <tr>
                                                    <td colspan="5" class="text-center text-muted py-3">
                                                        No auto attendance records yet
                                                    </td>
                                                </tr>
                                            </tbody>
                                        </table>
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

<style>
.camera-card {
    border: 1px solid #dee2e6;
    border-radius: 8px;
    overflow: hidden;
    transition: all 0.3s;
    margin-bottom: 1rem;
}

.camera-card:hover {
    box-shadow: 0 0.5rem 1rem rgba(0, 0, 0, 0.15);
}

.camera-header {
    background: #f8f9fa;
    padding: 0.75rem 1rem;
    border-bottom: 1px solid #dee2e6;
}

.camera-body {
    padding: 1rem;
}

.video-feed-container {
    position: relative;
    width: 100%;
    height: 300px;
    background: #000;
    border-radius: 4px;
    overflow: hidden;
    margin-bottom: 1rem;
}

.video-feed {
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.video-placeholder {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    background: #212529;
}

.camera-status-indicator {
    position: absolute;
    top: 8px;
    left: 8px;
    padding: 2px 8px;
    border-radius: 12px;
    font-size: 11px;
    font-weight: bold;
    z-index: 10;
    background: rgba(0, 0, 0, 0.7);
    color: white;
}

.camera-controls {
    position: absolute;
    bottom: 8px;
    left: 8px;
    z-index: 10;
}

.camera-list-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.75rem;
    border-bottom: 1px solid #dee2e6;
    transition: background 0.2s;
}

.camera-list-item:hover {
    background: #f8f9fa;
}

.camera-list-item:last-child {
    border-bottom: none;
}

.loading-spinner {
    width: 40px;
    height: 40px;
    border: 4px solid #f3f3f3;
    border-top: 4px solid #3498db;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

.stat-box {
    transition: all 0.3s;
}

.stat-box:hover {
    transform: translateY(-5px);
    box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
}

.stat-icon {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
}
</style>

<script>
// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('📹 RTSP Camera System Loaded');
    
    // Camera Management Variables
    let allCameras = new Map();
    const API_BASE_URL = 'http://localhost:5000/api/school';
    let videoStreams = new Map();
    let face_recognition_active = {};
    
    // DOM Elements
    const cameraForm = document.getElementById('rtspCameraForm');
    const cameraList = document.getElementById('cameraList');
    const cameraFeedsGrid = document.getElementById('cameraFeedsGrid');
    const activeCameraCount = document.getElementById('activeCameraCount');
    const refreshCamerasBtn = document.getElementById('refreshCamerasBtn');
    const addCameraBtn = document.getElementById('addCameraBtn');
    const refreshAutoDashboardBtn = document.getElementById('refreshAutoDashboardBtn');
    const autoAttendanceDashboard = document.getElementById('autoAttendanceDashboard');
    
    // Statistics elements
    const todayAutoCount = document.getElementById('todayAutoCount');
    const uniqueStudentsCount = document.getElementById('uniqueStudentsCount');
    const avgConfidence = document.getElementById('avgConfidence');
    const activeCamerasCount = document.getElementById('activeCamerasCount');
    const recentAttendanceTable = document.getElementById('recentAttendanceTable');
    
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
    console.log(`✅ User authenticated: ${user.username}`);
    
    // Simple API Request Function
    async function apiRequest(endpoint, method = 'GET', data = null) {
        try {
            const token = getAuthToken();
            const url = `${API_BASE_URL}${endpoint}`;
            const headers = {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            };
            
            const fetchOptions = {
                method: method,
                headers: headers,
                mode: 'cors',
                credentials: 'omit'
            };
            
            if (data && (method === 'POST' || method === 'PUT')) {
                fetchOptions.body = JSON.stringify(data);
            }
            
            console.log(`🌐 API Request: ${method} ${url}`);
            
            const response = await fetch(url, fetchOptions);
            
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(`HTTP ${response.status}: ${errorText}`);
            }
            
            const result = await response.json();
            return result;
            
        } catch (error) {
            console.error('❌ API Request failed:', error);
            showToast(`Error: ${error.message}`, 'danger');
            throw error;
        }
    }
    
// Load Auto Attendance Dashboard
// Load Auto Attendance Dashboard
async function loadAutoAttendanceDashboard() {
    try {
        const user = JSON.parse(localStorage.getItem('user') || '{}');
        const today = new Date().toISOString().split('T')[0];
        
        console.log('📊 Loading auto attendance dashboard...');
        
        // Load dashboard data
        const result = await apiRequest(`/attendance/auto-dashboard?date=${today}`);
        
        console.log('Dashboard API Response:', result);
        
        if (result.success && result.dashboard) {
            const dashboard = result.dashboard;
            
            // ✅ FIXED: Update statistics with proper data access
            if (todayAutoCount) {
                todayAutoCount.textContent = dashboard.summary.total_auto_attendance || 0;
            }
            
            if (uniqueStudentsCount) {
                uniqueStudentsCount.textContent = dashboard.summary.unique_students_auto || 0;
            }
            
            if (avgConfidence) {
                const avgConf = dashboard.summary.average_confidence || 0;
                avgConfidence.textContent = `${avgConf}%`;
            }
            
            // ✅ FIXED: YAHI IMPORTANT HAI - "Your Cameras" ke count ka use karo
            if (activeCamerasCount) {
                // "Your Cameras" section se count lo
                const totalCameras = allCameras.size;
                
                // Camera feeds mein check karo kaunse cameras ke streams running hain
                let activeCameraCountFromFeeds = 0;
                
                allCameras.forEach(camera => {
                    if (camera.streaming) {
                        activeCameraCountFromFeeds++;
                    }
                });
                
                // Active cameras count set karo
                const activeCount = Math.max(activeCameraCountFromFeeds, (dashboard.active_cameras_count || 0));
                activeCamerasCount.textContent = activeCount;
                
                console.log(`📊 Cameras: ${activeCount} active out of ${totalCameras} total`);
            }
            
            // ✅ FIXED: Update recent attendance table
            // ✅ FIXED: Recent Auto Attendance - Sirf Unique Students (latest detection)
if (recentAttendanceTable && dashboard.recent_attendance && dashboard.recent_attendance.length > 0) {
    // Step 1: Sort by time descending (latest first)
    const sortedRecords = dashboard.recent_attendance.sort((a, b) => {
        return b.time.localeCompare(a.time); // Latest time first
    });

    // Step 2: Unique students by enrollment - latest record rakho
    const uniqueStudents = new Map();
    sortedRecords.forEach(record => {
        const enrollment = record.enrollment;
        if (enrollment && !uniqueStudents.has(enrollment)) {
            uniqueStudents.set(enrollment, record);
        }
    });

    // Step 3: Generate HTML from unique records
    if (uniqueStudents.size > 0) {
        let tableHTML = '';
        uniqueStudents.forEach(record => {
            const cameraName = record.camera_name || 'Unknown Camera';
            const classSection = record.class_name || '';
            const section = record.section ? '-' + record.section : '';
            
            tableHTML += `
                <tr>
                    <td>
                        <div class="fw-bold">${record.student_name || 'Unknown'}</div>
                        <small class="text-muted">${record.enrollment || 'N/A'}</small>
                    </td>
                    <td>${classSection}${section}</td>
                    <td>
                        <span class="badge bg-light text-dark">
                            <i class="fa fa-clock me-1"></i>${record.time || 'N/A'}
                        </span>
                    </td>
                    <td>
                        <span class="badge bg-${record.confidence > 80 ? 'success' : record.confidence > 60 ? 'warning' : 'danger'}">
                            ${Math.round(record.confidence || 0)}%
                        </span>
                    </td>
                    <td>
                        <small class="text-muted">
                            <i class="fa fa-video me-1"></i>${cameraName}
                        </small>
                    </td>
                </tr>
            `;
        });
        
        recentAttendanceTable.innerHTML = tableHTML;
    } else {
        recentAttendanceTable.innerHTML = `
            <tr>
                <td colspan="5" class="text-center text-muted py-3">
                    No auto attendance records yet
                </td>
            </tr>
        `;
    }
} else {
    recentAttendanceTable.innerHTML = `
        <tr>
            <td colspan="5" class="text-center text-muted py-3">
                No auto attendance records yet
            </td>
        </tr>
    `;
}
            
            // ✅ SIMPLIFIED: Dashboard update with camera status
            if (autoAttendanceDashboard) {
                const comparison = dashboard.comparison || {};
                const cameraStats = dashboard.camera_stats || [];
                
                // Camera count from "Your Cameras" section
                const totalCameraCount = allCameras.size;
                let activeCameraCountFromUI = 0;
                allCameras.forEach(camera => {
                    if (camera.streaming === true) {
                        activeCameraCountFromUI++;
                    }
                });
                
                // Calculate camera statistics
                const cameraStatsHTML = cameraStats.map(cam => {
                    const successRate = cam.total_detections > 0 
                        ? ((cam.attendance_marked / cam.total_detections) * 100).toFixed(1) 
                        : '0.0';
                    
                    return `
                        <tr>
                            <td>
                                <i class="fa fa-video me-1"></i>
                                ${cam.camera_name || 'Unknown Camera'}
                            </td>
                            <td>${cam.total_detections || 0}</td>
                            <td>${cam.unique_students || 0}</td>
                            <td>${cam.attendance_marked || 0}</td>
                            <td>
                                <div class="progress" style="height: 8px;">
                                    <div class="progress-bar ${successRate > 70 ? 'bg-success' : successRate > 40 ? 'bg-warning' : 'bg-danger'}" 
                                         style="width: ${successRate}%">
                                    </div>
                                </div>
                                <small>${successRate}%</small>
                            </td>
                        </tr>
                    `;
                }).join('');
                
                autoAttendanceDashboard.innerHTML = `
                    <div class="row">
                        <!-- Summary Cards -->
                        <div class="col-md-4 mb-3">
                            <div class="card border-primary">
                                <div class="card-body">
                                    <h5 class="card-title">
                                        <i class="fa fa-robot me-2"></i>Auto Attendance
                                    </h5>
                                    <div class="d-flex align-items-center">
                                        <h2 class="mb-0">${dashboard.summary.total_auto_attendance || 0}</h2>
                                        <div class="ms-auto">
                                            <span class="badge bg-primary">
                                                ${comparison.auto_percentage || 0}%
                                            </span>
                                        </div>
                                    </div>
                                    <p class="text-muted mb-0">
                                        ${comparison.auto_count || 0} auto vs ${comparison.manual_count || 0} manual
                                    </p>
                                </div>
                            </div>
                        </div>
                        
                        <div class="col-md-4 mb-3">
                            <div class="card border-success">
                                <div class="card-body">
                                    <h5 class="card-title">
                                        <i class="fa fa-chart-line me-2"></i>Performance
                                    </h5>
                                    <h2 class="mb-1">${dashboard.summary.average_confidence || 0}%</h2>
                                    <p class="text-muted mb-0">Average Confidence Score</p>
                                    <div class="small mt-2">
                                        <i class="fa fa-clock me-1"></i>
                                        First: ${dashboard.summary.first_detection || 'N/A'} |
                                        Last: ${dashboard.summary.last_detection || 'N/A'}
                                    </div>
                                </div>
                            </div>
                        </div>
                        
                        <div class="col-md-4 mb-3">
                            <div class="card border-info">
                                <div class="card-body">
                                    <h5 class="card-title">
                                        <i class="fa fa-video me-2"></i>Cameras
                                    </h5>
                                    <div class="d-flex align-items-center mb-2">
                                        <h2 class="mb-0">${activeCameraCountFromUI}</h2>
                
                                    </div>
                                    <p class="text-muted mb-0">Active Cameras</p>
                                    <div class="mt-2">
                                        <span class="badge bg-success me-1 mb-1">
                                            <i class="fa fa-play me-1"></i>${activeCameraCountFromUI} Streaming
                                        </span>
                                        <span class="badge bg-info me-1 mb-1">
                                            <i class="fa fa-robot me-1"></i>${dashboard.active_cameras_count || 0} Auto-Attendance
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Camera Stats Table -->
                    <div class="mt-4">
                        <h6 class="mb-3">
                            <i class="fa fa-video-camera me-1"></i>Camera Performance
                        </h6>
                        <div class="table-responsive">
                            <table class="table table-sm">
                                <thead class="table-light">
                                    <tr>
                                        <th>Camera</th>
                                        <th>Detections</th>
                                        <th>Unique Students</th>
                                        <th>Attendance Marked</th>
                                        <th>Success Rate</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${cameraStatsHTML || '<tr><td colspan="5" class="text-center">No camera performance data</td></tr>'}
                                </tbody>
                            </table>
                        </div>
                    </div>
                    
                    <!-- Live Camera Status -->
                    <div class="alert alert-light border mt-3">
                        <h6 class="mb-2">
                            <i class="fa fa-tv me-2"></i>Live Camera Status
                        </h6>
                        <div class="row small">
                            <div class="col-md-6">
                                <div class="d-flex align-items-center mb-1">
                                    <span class="badge bg-success me-2">ONLINE</span>
                                    <span>Camera stream is active</span>
                                </div>
                                <div class="d-flex align-items-center mb-1">
                                    <span class="badge bg-danger me-2">OFFLINE</span>
                                    <span>Camera stream is inactive</span>
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="d-flex align-items-center mb-1">
                                    <span class="badge bg-info me-2">AUTO</span>
                                    <span>Auto-attendance enabled</span>
                                </div>
                                <div class="d-flex align-items-center mb-1">
                                    <span class="badge bg-secondary me-2">MANUAL</span>
                                    <span>Manual attendance only</span>
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            }
            
            console.log('✅ Auto attendance dashboard loaded');
            
        } else {
            console.error('❌ Dashboard response error:', result);
            throw new Error(result.message || 'Failed to load dashboard');
        }
        
    } catch (error) {
        console.error('❌ Error loading auto dashboard:', error);
        showToast('Failed to load auto dashboard: ' + error.message, 'danger');
        
        if (autoAttendanceDashboard) {
            autoAttendanceDashboard.innerHTML = `
                <div class="text-center text-muted py-4">
                    <i class="fa fa-exclamation-triangle fa-3x mb-3 opacity-25"></i>
                    <p>Error loading dashboard</p>
                    <small>${error.message}</small>
                    <button class="btn btn-sm btn-primary mt-2" onclick="loadAutoAttendanceDashboard()">
                        Retry
                    </button>
                </div>
            `;
        }
        
        // Fallback for statistics - "Your Cameras" ke count se calculate karo
        if (todayAutoCount) todayAutoCount.textContent = '0';
        if (uniqueStudentsCount) uniqueStudentsCount.textContent = '0';
        if (avgConfidence) avgConfidence.textContent = '0%';
        if (activeCamerasCount) {
            // Simple logic: Count cameras with streaming status
            let activeCount = 0;
            allCameras.forEach(camera => {
                if (camera.streaming) {
                    activeCount++;
                }
            });
            activeCamerasCount.textContent = activeCount;
        }
        
        if (recentAttendanceTable) {
            recentAttendanceTable.innerHTML = `
                <tr>
                    <td colspan="5" class="text-center text-muted py-3">
                        Error loading recent attendance
                    </td>
                </tr>
            `;
        }
    }
}
    
    // Initialize the system
async function initializeSystem() {
    console.log('🔄 Initializing Camera System...');
    
    try {
        // Load cameras from server first
        await loadCamerasFromServer();
        
        // Then load auto attendance dashboard
        await loadAutoAttendanceDashboard();
        
        console.log('✅ Camera System initialized successfully');
        showToast('Camera System Ready! Add cameras to start auto-attendance.', 'info', 4000);
        
    } catch (error) {
        console.error('❌ Error initializing system:', error);
        showToast('Error initializing system. Please refresh the page.', 'danger');
    }
}
    
    // Load cameras from server (existing function remains same)
    async function loadCamerasFromServer() {
        try {
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            const userId = user.id || 3;
            
            console.log(`🔍 Loading cameras for user ID: ${userId}`);
            
            const result = await apiRequest(`/cameras?user_id=${userId}`);
            
            if (result.success) {
                allCameras.clear();
                
                result.cameras.forEach(camera => {
                    allCameras.set(camera.id, camera);
                });
                
                updateCameraList();
                updateCameraFeedsGrid();
                
                console.log(`✅ Loaded ${result.cameras.length} cameras`);
                
            } else {
                throw new Error(result.message || 'Failed to load cameras');
            }
            
        } catch (error) {
            console.error('❌ Error loading cameras:', error);
            showToast('Failed to load cameras: ' + error.message, 'danger');
            
            if (cameraList) {
                cameraList.innerHTML = `
                    <div class="text-center text-muted py-4">
                        <i class="fa fa-exclamation-triangle fa-3x mb-3 opacity-25"></i>
                        <p>Error loading cameras</p>
                        <small>${error.message}</small>
                    </div>
                `;
            }
        }
    }
    


function updateCameraList() {
    if (!cameraList) return;
   
    if (allCameras.size === 0) {
        cameraList.innerHTML = `
            <div class="text-center text-muted py-4">
                <i class="fa fa-video-camera fa-3x mb-3 opacity-25"></i>
                <p>No cameras added yet</p>
                <small>Add RTSP cameras to start</small>
            </div>
        `;
        activeCameraCount.textContent = '0';
        activeCameraCount.className = 'badge bg-secondary';
        return;
    }
   
    let html = '';
   
    allCameras.forEach(camera => {
        const isStreaming = camera.streaming ? 'ONLINE' : 'OFFLINE';
        const streamingClass = camera.streaming ? 'success' : 'danger';
       
        html += `
            <div class="camera-list-item">
                <div style="flex: 1;">
                    <div class="d-flex align-items-center">
                        <div class="fw-bold">${camera.name}</div>
                        <span class="badge bg-${streamingClass} ms-2">${isStreaming}</span>
                        <span class="badge bg-info ms-1">AUTO</span>
                    </div>
                    <div class="small text-muted mt-1">
                        <i class="fa fa-id-card me-1"></i>${camera.id.substring(0, 8)}...
                    </div>
                </div>
                <div class="d-flex gap-2">
                    <button type="button" class="btn btn-sm btn-outline-success start-stream-btn"
                            data-camera-id="${camera.id}" title="Start Stream">
                        <i class="fa fa-play"></i>
                    </button>
                    <button type="button" class="btn btn-sm btn-outline-danger delete-camera-btn"
                            data-camera-id="${camera.id}" title="Delete Camera">
                        <i class="fa fa-trash"></i>
                    </button>
                </div>
            </div>
        `;
    });
   
    cameraList.innerHTML = html;

    // ✅ YEH NAYA CODE ADD KARO (purani line ke jagah)
    let streamingCount = 0;
    allCameras.forEach(camera => {
        if (camera.streaming) streamingCount++;
    });

    activeCameraCount.textContent = streamingCount;

    // Badge color dynamically set karo
    if (streamingCount > 0) {
        activeCameraCount.className = 'badge bg-success';
    } else {
        activeCameraCount.className = 'badge bg-secondary';
    }
   
    // IMPORTANT: Jab bhi camera list update ho, dashboard bhi update karo
    setTimeout(() => {
        updateActiveCameraCountInDashboard();
    }, 100);
   
    // Add event listeners to buttons
    document.querySelectorAll('.start-stream-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const cameraId = this.getAttribute('data-camera-id');
            startVideoStream(cameraId);
        });
    });
   
    document.querySelectorAll('.delete-camera-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const cameraId = this.getAttribute('data-camera-id');
            deleteCamera(cameraId);
        });
    });
}

// Helper function to update active camera count in dashboard
function updateActiveCameraCountInDashboard() {
    if (!activeCamerasCount) return;
    
    // Count cameras with streaming status
    let activeCount = 0;
    allCameras.forEach(camera => {
        if (camera.streaming) {
            activeCount++;
        }
    });
    
    activeCamerasCount.textContent = activeCount;
    console.log(`📊 Updated active cameras count: ${activeCount}`);
}
    
    // Update Camera Feeds Grid (existing function remains same, but add auto-attendance indicators)
    function updateCameraFeedsGrid() {
        if (!cameraFeedsGrid) return;
        
        if (allCameras.size === 0) {
            cameraFeedsGrid.innerHTML = `
                <div class="col-md-12 text-center text-muted py-5">
                    <i class="fa fa-video-camera fa-4x mb-3 opacity-25"></i>
                    <h5>No cameras added</h5>
                    <p class="mb-0">Add RTSP cameras to see live feeds</p>
                </div>
            `;
            return;
        }
        
        let html = '';
        
        allCameras.forEach(camera => {
            const isStreaming = camera.streaming ? 'ONLINE' : 'OFFLINE';
            const streamingClass = camera.streaming ? 'success' : 'danger';
            
            html += `
                <div class="col-md-6 col-lg-4">
                    <div class="camera-card">
                        <div class="camera-header">
                            <div class="d-flex justify-content-between align-items-center">
                                <div>
                                    <h6 class="mb-0 fw-bold">${camera.name}</h6>
                                    <small class="text-muted">ID: ${camera.id.substring(0, 8)}...</small>
                                </div>
                                <div>
                                    <span class="badge bg-${streamingClass} me-1">${isStreaming}</span>
                                    <span class="badge bg-info">
                                        <i class="fa fa-robot me-1"></i>AUTO
                                    </span>
                                </div>
                            </div>
                        </div>
                        <div class="camera-body">
                            <!-- LIVE Video Feed -->
                            <div class="video-feed-container">
                                <div class="video-placeholder" id="video-placeholder-${camera.id}">
                                    <div class="text-center">
                                        <div class="loading-spinner mb-2"></div>
                                        <p class="mb-0">Loading stream...</p>
                                        <small class="mt-2 d-block">
                                            <button class="btn btn-sm btn-primary start-feed-btn" 
                                                    data-camera-id="${camera.id}">
                                                Click to Start
                                            </button>
                                        </small>
                                    </div>
                                </div>
                                <img id="video-feed-${camera.id}" class="video-feed" 
                                     style="display: none;" alt="${camera.name} live feed">
                                <div class="camera-status-indicator" id="status-${camera.id}">
                                    ${isStreaming}
                                </div>
                                <div class="camera-controls">
                                    <button type="button" class="btn btn-sm btn-outline-light stop-stream-btn" 
                                            data-camera-id="${camera.id}" style="display: none;">
                                        <i class="fa fa-stop"></i> Stop
                                    </button>
                                </div>
                            </div>
                            
                            <!-- Auto-Attendance Indicator -->
                            <div class="alert alert-info alert-sm py-2 mt-2 mb-3">
                                <div class="d-flex justify-content-between align-items-center">
                                    <small>
                                        <i class="fa fa-robot me-1"></i>
                                        <strong>Auto-Attendance:</strong> ACTIVE
                                    </small>
                                    <span class="badge bg-success">
                                        <i class="fa fa-user-check me-1"></i>Auto
                                    </span>
                                </div>
                            </div>
                            
                            <!-- Camera Info -->
                            <div class="small text-muted mb-2">
                                <i class="fa fa-link me-1"></i>
                                <span class="font-monospace">${camera.url.substring(0, 35)}...</span>
                            </div>
                            
                            <!-- Camera Controls -->
                            <div class="d-flex gap-2">
                                <button type="button" class="btn btn-sm btn-outline-primary w-100 start-feed-grid-btn" 
                                        data-camera-id="${camera.id}">
                                    <i class="fa fa-play me-1"></i>Start Stream
                                </button>
                                <button type="button" class="btn btn-sm btn-outline-danger delete-camera-grid-btn" 
                                        data-camera-id="${camera.id}">
                                    <i class="fa fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });
        
        cameraFeedsGrid.innerHTML = html;
        
        // Add event listeners
        document.querySelectorAll('.start-feed-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const cameraId = this.getAttribute('data-camera-id');
                startVideoStream(cameraId);
            });
        });
        
        document.querySelectorAll('.start-feed-grid-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const cameraId = this.getAttribute('data-camera-id');
                startVideoStream(cameraId);
            });
        });
        
        document.querySelectorAll('.stop-stream-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const cameraId = this.getAttribute('data-camera-id');
                stopVideoStream(cameraId);
            });
        });
        
        document.querySelectorAll('.delete-camera-grid-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const cameraId = this.getAttribute('data-camera-id');
                deleteCamera(cameraId);
            });
        });
    }
    
    // Start Video Stream (existing function remains same)
    function startVideoStream(cameraId) {
        const camera = allCameras.get(cameraId);
        if (!camera) {
            showToast('Camera not found!', 'warning');
            return;
        }
        
        console.log(`▶️ Starting video stream for camera: ${camera.name} (${cameraId})`);
        
        const videoImg = document.getElementById(`video-feed-${cameraId}`);
        const placeholder = document.getElementById(`video-placeholder-${cameraId}`);
        const statusIndicator = document.getElementById(`status-${cameraId}`);
        const stopBtn = document.querySelector(`.stop-stream-btn[data-camera-id="${cameraId}"]`);
        
        if (!videoImg || !placeholder) {
            console.error('❌ Video elements not found');
            return;
        }
        
        // Stop any existing stream
        if (videoStreams.has(cameraId)) {
            clearInterval(videoStreams.get(cameraId));
            videoStreams.delete(cameraId);
        }
        
        // Show loading state
        placeholder.innerHTML = `
            <div class="text-center">
                <div class="loading-spinner mb-2"></div>
                <p class="mb-0">Connecting to live stream...</p>
            </div>
        `;
        
        // Create video feed URL
        const videoUrl = `http://localhost:5000/api/school/video_feed/${cameraId}`;
        console.log(`📹 Video feed URL: ${videoUrl}`);
        
        // Method 1: Direct img src with MJPEG
        videoImg.src = videoUrl;
        videoImg.style.display = 'block';
        placeholder.style.display = 'none';
        
        // Update status
        if (statusIndicator) {
            statusIndicator.textContent = 'LIVE';
            statusIndicator.className = 'camera-status-indicator';
            statusIndicator.classList.add('bg-success');
        }
        
        // Show stop button
        if (stopBtn) {
            stopBtn.style.display = 'block';
        }
        
        // Store stream reference
        videoStreams.set(cameraId, videoImg);
        
        // Error handling
        videoImg.onerror = function() {
            console.error(`❌ Video stream error for camera ${cameraId}`);
            
            if (placeholder) {
                placeholder.style.display = 'flex';
                placeholder.innerHTML = `
                    <div class="text-center">
                        <i class="fa fa-exclamation-triangle fa-2x mb-2 text-warning"></i>
                        <p class="mb-0">Stream Error</p>
                        <small>Failed to load live stream</small>
                        <button class="btn btn-sm btn-primary mt-2 retry-stream-btn" 
                                data-camera-id="${cameraId}">
                            Retry
                        </button>
                    </div>
                `;
                videoImg.style.display = 'none';
                
                // Add retry listener
                placeholder.querySelector('.retry-stream-btn').addEventListener('click', function() {
                    startVideoStream(cameraId);
                });
            }
            
            if (statusIndicator) {
                statusIndicator.textContent = 'ERROR';
                statusIndicator.className = 'camera-status-indicator';
                statusIndicator.classList.add('bg-danger');
            }
            
            // Hide stop button
            if (stopBtn) {
                stopBtn.style.display = 'none';
            }
        };
        
        showToast(`Live stream started for ${camera.name}`, 'success');
        
        // Health check
        const healthCheck = setInterval(async () => {
            try {
                const response = await fetch(`http://localhost:5000/api/school/health`);
                if (!response.ok) {
                    throw new Error('Server health check failed');
                }
            } catch (error) {
                console.error('❌ Stream health check failed:', error);
                clearInterval(healthCheck);
                videoImg.onerror();
            }
        }, 30000);
        
        videoStreams.set(cameraId + '_health', healthCheck);
    }
    
    // Stop Video Stream (existing function remains same)
    function stopVideoStream(cameraId) {
        const camera = allCameras.get(cameraId);
        if (!camera) return;
        
        console.log(`⏹️ Stopping video stream for camera: ${camera.name}`);
        
        const videoImg = document.getElementById(`video-feed-${cameraId}`);
        const placeholder = document.getElementById(`video-placeholder-${cameraId}`);
        const statusIndicator = document.getElementById(`status-${cameraId}`);
        const stopBtn = document.querySelector(`.stop-stream-btn[data-camera-id="${cameraId}"]`);
        
        // Clear intervals
        if (videoStreams.has(cameraId + '_health')) {
            clearInterval(videoStreams.get(cameraId + '_health'));
            videoStreams.delete(cameraId + '_health');
        }
        
        if (videoStreams.has(cameraId)) {
            videoStreams.delete(cameraId);
        }
        
        // Reset video element
        if (videoImg) {
            videoImg.src = '';
            videoImg.style.display = 'none';
        }
        
        // Show placeholder
        if (placeholder) {
            placeholder.style.display = 'flex';
            placeholder.innerHTML = `
                <div class="text-center">
                    <i class="fa fa-video-camera fa-3x mb-2"></i>
                    <p class="mb-0">Stream Stopped</p>
                    <button class="btn btn-sm btn-primary mt-2 start-feed-btn" 
                            data-camera-id="${cameraId}">
                        Start Stream
                    </button>
                </div>
            `;
            
            // Add event listener to restart button
            placeholder.querySelector('.start-feed-btn').addEventListener('click', function() {
                startVideoStream(cameraId);
            });
        }
        
        // Update status
        if (statusIndicator) {
            statusIndicator.textContent = 'STOPPED';
            statusIndicator.className = 'camera-status-indicator';
            statusIndicator.classList.add('bg-secondary');
        }
        
        // Hide stop button
        if (stopBtn) {
            stopBtn.style.display = 'none';
        }
        
        showToast(`Stream stopped for ${camera.name}`, 'info');
    }
    
    // Add New Camera (existing function remains same)
    async function addNewCamera(cameraData) {
        try {
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            const userId = user.id || 3;
            
            console.log('📤 Adding camera with data:', cameraData);
            
            const result = await apiRequest('/cameras/add', 'POST', {
                name: cameraData.name,
                rtsp_url: cameraData.rtspUrl,
                user_id: parseInt(userId),
                position: cameraData.position
            });
            
            console.log('Add camera response:', result);
            
            if (result.success) {
                if (result.camera) {
                    allCameras.set(result.camera.id, result.camera);
                }
                
                showToast(`✅ Camera "${cameraData.name}" added successfully!`, 'success');

                await loadAutoAttendanceDashboard();

                return result.camera_id;
            } else {
                throw new Error(result.message || 'Failed to add camera');
            }
            
        } catch (error) {
            console.error('❌ Error adding camera:', error);
            showToast('❌ Error adding camera: ' + error.message, 'danger');
            return null;
        }
    }
    
    // Delete Camera (existing function remains same)
    async function deleteCamera(cameraId) {
        const camera = allCameras.get(cameraId);
        if (!camera) {
            showToast('Camera not found!', 'warning');
            return;
        }
        
        if (!confirm(`Are you sure you want to delete camera "${camera.name}"?`)) {
            return;
        }
        
        try {
            const user = JSON.parse(localStorage.getItem('user') || '{}');
            const userId = user.id || 3;
            
            // Stop stream if running
            stopVideoStream(cameraId);
            
            const result = await apiRequest(`/cameras/${cameraId}?user_id=${userId}`, 'DELETE');
            
            if (result.success) {
                console.log(`🗑️ Camera deleted: ${camera.name}`);
                showToast(`Camera "${camera.name}" deleted successfully!`, 'success');
                
                // Remove from local map
                allCameras.delete(cameraId);

                await loadAutoAttendanceDashboard();
                
                // Update UI immediately
                updateCameraList();
                updateCameraFeedsGrid();
                
                // Reload dashboard
                loadAutoAttendanceDashboard();
                
            } else {
                throw new Error(result.message);
            }
            
        } catch (error) {
            console.error(`❌ Error deleting camera ${cameraId}:`, error);
            showToast(`Error deleting camera: ${error.message}`, 'danger');
        }
    }
    
    // Show Toast Notification
    function showToast(message, type = 'info', duration = 3000) {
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
                    <div class="toast-body">${message}</div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement, { delay: duration });
        toast.show();
        
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }
    
    // Event Listeners
    if (cameraForm) {
        cameraForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            // Get form data
            const cameraName = document.getElementById('cameraName').value.trim();
            const rtspUrl = document.getElementById('rtspUrl').value.trim();
            const cameraPosition = document.getElementById('cameraPosition').value;
            
            // Validate
            if (!cameraName || !rtspUrl) {
                showToast('Please fill in all required fields', 'warning');
                return;
            }
            
            // Show loading
            const originalBtnText = addCameraBtn.innerHTML;
            addCameraBtn.innerHTML = '<i class="fa fa-spinner fa-spin me-1"></i>Adding...';
            addCameraBtn.disabled = true;
            
            try {
                // Add camera
                const cameraData = {
                    name: cameraName,
                    rtspUrl: rtspUrl,
                    position: cameraPosition
                };
                
                const cameraId = await addNewCamera(cameraData);
                
                if (cameraId) {
                    // Reset form
                    cameraForm.reset();
                    document.getElementById('cameraPosition').value = 'entrance';
                    
                    // Update UI immediately
                    updateCameraList();
                    updateCameraFeedsGrid();
                    
                    // Reload dashboard
                    loadAutoAttendanceDashboard();
                    
                    // Auto-start stream after 1 second
                    setTimeout(() => {
                        startVideoStream(cameraId);
                    }, 1000);
                }
                
            } catch (error) {
                console.error('❌ Error:', error);
            } finally {
                addCameraBtn.innerHTML = originalBtnText;
                addCameraBtn.disabled = false;
            }
        });
    }
    
    if (refreshCamerasBtn) {
        refreshCamerasBtn.addEventListener('click', async function() {
            const originalBtnText = refreshCamerasBtn.innerHTML;
            refreshCamerasBtn.innerHTML = '<i class="fa fa-spinner fa-spin me-1"></i>Refreshing...';
            refreshCamerasBtn.disabled = true;
            
            // Stop all streams
            videoStreams.forEach((stream, cameraId) => {
                stopVideoStream(cameraId);
            });
            
            await loadCamerasFromServer();
            
            refreshCamerasBtn.innerHTML = originalBtnText;
            refreshCamerasBtn.disabled = false;
        });
    }
    
    if (refreshAutoDashboardBtn) {
        refreshAutoDashboardBtn.addEventListener('click', async function() {
            const originalBtnText = refreshAutoDashboardBtn.innerHTML;
            refreshAutoDashboardBtn.innerHTML = '<i class="fa fa-spinner fa-spin me-1"></i>Refreshing...';
            refreshAutoDashboardBtn.disabled = true;
            
            await loadAutoAttendanceDashboard();
            
            refreshAutoDashboardBtn.innerHTML = originalBtnText;
            refreshAutoDashboardBtn.disabled = false;

            showToast('Dashboard refreshed successfully!', 'success');
        });
    }
    
    // Auto-refresh dashboard every 30 seconds
    setInterval(() => {
        if (document.getElementById('attendance-content').style.display !== 'none') {
            loadAutoAttendanceDashboard();
        }
    }, 30000);
    
    // Initialize the system
    initializeSystem();
    
    console.log('✅ RTSP Camera System ready');
});
</script>