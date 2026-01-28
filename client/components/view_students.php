<?php
// components/view_students.php
?>
<!-- View Students Content -->
<div id="view-students-content" class="page-content" style="display: none;">
    <div class="container-fluid pt-4 px-4">
        <div class="row g-4">
            <div class="col-12">
                <div class="bg-light rounded p-4">
                    <h2 class="mb-4">
                        <i class="fa fa-users me-2"></i>View Students
                    </h2>
                    
                    <!-- Statistics Cards -->
                    <div class="row mb-4">
                        <div class="col-xl-3 col-md-6">
                            <div class="card bg-primary text-white mb-4">
                                <div class="card-body">
                                    <div class="d-flex justify-content-between">
                                        <div>
                                            <div class="text-xs font-weight-bold text-uppercase mb-1">
                                                Total Students</div>
                                            <div class="h5 mb-0" id="totalStudentsCount">0</div>
                                        </div>
                                        <div class="col-auto">
                                            <i class="fa fa-users fa-2x"></i>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="col-xl-3 col-md-6">
                            <div class="card bg-success text-white mb-4">
                                <div class="card-body">
                                    <div class="d-flex justify-content-between">
                                        <div>
                                            <div class="text-xs font-weight-bold text-uppercase mb-1">
                                                Active Students</div>
                                            <div class="h5 mb-0" id="activeStudentsCount">0</div>
                                        </div>
                                        <div class="col-auto">
                                            <i class="fa fa-user-check fa-2x"></i>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="col-xl-3 col-md-6">
                            <div class="card bg-warning text-white mb-4">
                                <div class="card-body">
                                    <div class="d-flex justify-content-between">
                                        <div>
                                            <div class="text-xs font-weight-bold text-uppercase mb-1">
                                                Face Images</div>
                                            <div class="h5 mb-0" id="faceImagesCount">0</div>
                                        </div>
                                        <div class="col-auto">
                                            <i class="fa fa-camera fa-2x"></i>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="col-xl-3 col-md-6">
                            <div class="card bg-info text-white mb-4">
                                <div class="card-body">
                                    <div class="d-flex justify-content-between">
                                        <div>
                                            <div class="text-xs font-weight-bold text-uppercase mb-1">
                                                Classes</div>
                                            <div class="h5 mb-0" id="classesCount">0</div>
                                        </div>
                                        <div class="col-auto">
                                            <i class="fa fa-graduation-cap fa-2x"></i>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="row mb-3">
                        <div class="col-md-6">
                            <div class="input-group">
                                <input type="text" class="form-control" placeholder="Search students by name, class, roll..." id="studentSearch">
                                <button class="btn btn-primary" type="button" onclick="searchStudents()">
                                    <i class="fa fa-search"></i>
                                </button>
                            </div>
                        </div>
                        <div class="col-md-6 text-end">
                            <button class="btn btn-outline-secondary ms-2" onclick="loadStudents()">
                                <i class="fa fa-refresh me-1"></i>Refresh
                            </button>
                        </div>
                    </div>
                    
                    <div class="table-responsive">
                        <table class="table table-striped table-hover">
                            <thead class="table-dark">
                                <tr>
                                    <th>#</th>
                                    <th>Name</th>
                                    <th>Class</th>
                                    <th>Section</th>
                                    <th>Roll No</th>
                                    <th>Enrollment</th>
                                    <th>Phone</th>
                                    <th>Face Images</th>
                                    <th>Registered By</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody id="studentsTableBody">
                                <tr>
                                    <td colspan="10" class="text-center text-muted py-4">
                                        <i class="fa fa-spinner fa-spin me-2"></i>Loading students...
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                    
                    <!-- Pagination -->
                    <div class="row mt-3">
                        <div class="col-md-6">
                            <div class="text-muted" id="paginationInfo">
                                Showing 0 of 0 students
                            </div>
                        </div>
                        <div class="col-md-6">
                            <nav aria-label="Student pagination">
                                <ul class="pagination justify-content-end" id="pagination">
                                    <!-- Pagination will be generated here -->
                                </ul>
                            </nav>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<!-- Edit Student Modal -->
<div class="modal fade" id="editStudentModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-lg">
        <div class="modal-content">
            <div class="modal-header">
                <h5 class="modal-title">Edit Student</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
                <form id="editStudentForm">
                    <input type="hidden" id="editStudentId">
                    <div class="row">
                        <div class="col-md-6">
                            <div class="mb-3">
                                <label for="editStudentName" class="form-label">Full Name *</label>
                                <input type="text" class="form-control" id="editStudentName" required>
                            </div>
                            
                            <div class="mb-3">
                                <label for="editStudentClass" class="form-label">Class *</label>
                                <select class="form-control" id="editStudentClass" required>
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
                                <label for="editStudentSection" class="form-label">Section</label>
                                <select class="form-control" id="editStudentSection">
                                    <option value="A">A</option>
                                    <option value="B">B</option>
                                    <option value="C">C</option>
                                    <option value="D">D</option>
                                </select>
                            </div>
                        </div>
                        
                        <div class="col-md-6">
                            <div class="mb-3">
                                <label for="editStudentRoll" class="form-label">Roll Number *</label>
                                <input type="number" class="form-control" id="editStudentRoll" required>
                            </div>
                            
                            <div class="mb-3">
                                <label for="editStudentPhone" class="form-label">Phone Number</label>
                                <input type="tel" class="form-control" id="editStudentPhone">
                            </div>
                            
                            <div class="mb-3">
                                <label for="editStudentEmail" class="form-label">Email Address</label>
                                <input type="email" class="form-control" id="editStudentEmail">
                            </div>
                        </div>
                    </div>
                    
                    <div class="mb-3">
                        <label for="editStudentAddress" class="form-label">Address</label>
                        <textarea class="form-control" id="editStudentAddress" rows="3"></textarea>
                    </div>
                    
                    <div class="alert alert-info">
                        <i class="fa fa-info-circle me-2"></i>
                        <strong>Note:</strong> Enrollment number cannot be changed as it's automatically generated.
                    </div>
                </form>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                <button type="button" class="btn btn-primary" onclick="updateStudent()">
                    <i class="fa fa-save me-1"></i>Update Student
                </button>
            </div>
        </div>
    </div>
</div>

<script>
// Global variables
let allStudents = [];
let currentStudents = [];
let currentPage = 1;
const studentsPerPage = 10;

document.addEventListener('DOMContentLoaded', function() {
    console.log('👥 View Students Component Loaded');
    
    // Load students when page becomes active
    window.addEventListener('pageChanged', function(event) {
        if (event.detail.pageId === 'view-students') {
            loadStudents();
        }
    });
    
    // Search on enter key
    document.getElementById('studentSearch').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchStudents();
        }
    });
    
    // Initial load
    loadStudents();
});

// Load students from API
async function loadStudents() {
    console.log('📥 Loading students data from API...');
    const tableBody = document.getElementById('studentsTableBody');
    
    try {
        const token = localStorage.getItem('authToken');
        if (!token) {
            throw new Error('No authentication token found');
        }
        
        tableBody.innerHTML = `
            <tr>
                <td colspan="10" class="text-center text-muted py-4">
                    <i class="fa fa-spinner fa-spin me-2"></i>Loading students data...
                </td>
            </tr>
        `;
        
        const response = await fetch('http://localhost:5000/api/school/students', {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (response.status === 401) {
            throw new Error('Authentication failed');
        }
        
        const data = await response.json();
        
        if (data.success) {
            allStudents = data.students;
            currentStudents = [...allStudents];
            updateStatistics();
            displayStudents();
            console.log(`✅ Loaded ${allStudents.length} students`);
        } else {
            throw new Error(data.message || 'Failed to load students');
        }
        
    } catch (error) {
        console.error('❌ Error loading students:', error);
        tableBody.innerHTML = `
            <tr>
                <td colspan="10" class="text-center text-danger py-4">
                    <i class="fa fa-exclamation-triangle me-2"></i>Error loading students: ${error.message}
                </td>
            </tr>
        `;
        
        if (error.message === 'Authentication failed') {
            setTimeout(() => {
                window.location.href = 'login.php';
            }, 2000);
        }
    }
}

// Update statistics cards
function updateStatistics() {
    const totalStudents = allStudents.length;
    const activeStudents = allStudents.filter(s => s.is_active !== false).length;
    const totalFaceImages = allStudents.reduce((sum, student) => sum + (student.face_images_count || 0), 0);
    const uniqueClasses = new Set(allStudents.map(s => s.class)).size;
    
    document.getElementById('totalStudentsCount').textContent = totalStudents;
    document.getElementById('activeStudentsCount').textContent = activeStudents;
    document.getElementById('faceImagesCount').textContent = totalFaceImages;
    document.getElementById('classesCount').textContent = uniqueClasses;
}

// Display students in table
function displayStudents() {
    const tableBody = document.getElementById('studentsTableBody');
    const searchTerm = document.getElementById('studentSearch').value.toLowerCase();
    
    // Filter students based on search
    let filteredStudents = currentStudents;
    if (searchTerm) {
        filteredStudents = currentStudents.filter(student => 
            student.name.toLowerCase().includes(searchTerm) ||
            student.class.toString().includes(searchTerm) ||
            student.roll.toString().includes(searchTerm) ||
            student.enrollment.toLowerCase().includes(searchTerm) ||
            (student.phone && student.phone.includes(searchTerm))
        );
    }
    
    // Pagination
    const totalPages = Math.ceil(filteredStudents.length / studentsPerPage);
    const startIndex = (currentPage - 1) * studentsPerPage;
    const endIndex = Math.min(startIndex + studentsPerPage, filteredStudents.length);
    const pageStudents = filteredStudents.slice(startIndex, endIndex);
    
    if (pageStudents.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="10" class="text-center text-muted py-4">
                    <i class="fa fa-users me-2"></i>No students found
                </td>
            </tr>
        `;
    } else {
        let html = '';
        pageStudents.forEach((student, index) => {
            const actualIndex = startIndex + index + 1;
            html += `
                <tr>
                    <td>${actualIndex}</td>
                    <td>
                        <strong>${student.name}</strong>
                        ${student.email ? `<br><small class="text-muted">${student.email}</small>` : ''}
                    </td>
                    <td>${student.class}</td>
                    <td>${student.section || 'N/A'}</td>
                    <td>${student.roll}</td>
                    <td><code>${student.enrollment}</code></td>
                    <td>${student.phone || 'N/A'}</td>
                    <td>
                        <span class="badge ${student.face_images_count > 0 ? 'bg-success' : 'bg-warning'}">
                            ${student.face_images_count || 0} images
                        </span>
                    </td>
                    <td>
                        <small>${student.registered_by}</small>
                        <br>
                        <small class="text-muted">${student.registration_date ? new Date(student.registration_date).toLocaleDateString() : 'N/A'}</small>
                    </td>
                    <td>
                        <button class="btn btn-sm btn-outline-primary me-1" onclick="viewStudent(${student.id})" title="View Details">
                            <i class="fa fa-eye"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-warning me-1" onclick="editStudent(${student.id})" title="Edit">
                            <i class="fa fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="deleteStudent(${student.id})" title="Delete">
                            <i class="fa fa-trash"></i>
                        </button>
                    </td>
                </tr>
            `;
        });
        tableBody.innerHTML = html;
    }
    
    // Update pagination info
    document.getElementById('paginationInfo').textContent = 
        `Showing ${startIndex + 1}-${endIndex} of ${filteredStudents.length} students`;
    
    // Generate pagination
    generatePagination(totalPages);
}

// Generate pagination buttons
function generatePagination(totalPages) {
    const pagination = document.getElementById('pagination');
    let html = '';
    
    if (totalPages <= 1) {
        pagination.innerHTML = '';
        return;
    }
    
    // Previous button
    html += `
        <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(${currentPage - 1})">Previous</a>
        </li>
    `;
    
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        html += `
            <li class="page-item ${currentPage === i ? 'active' : ''}">
                <a class="page-link" href="#" onclick="changePage(${i})">${i}</a>
            </li>
        `;
    }
    
    // Next button
    html += `
        <li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
            <a class="page-link" href="#" onclick="changePage(${currentPage + 1})">Next</a>
        </li>
    `;
    
    pagination.innerHTML = html;
}

// Change page
function changePage(page) {
    const totalPages = Math.ceil(currentStudents.length / studentsPerPage);
    if (page < 1 || page > totalPages) return;
    
    currentPage = page;
    displayStudents();
    
    // Scroll to top of table
    document.querySelector('.table-responsive').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'start' 
    });
}

// Search students
function searchStudents() {
    currentPage = 1;
    displayStudents();
}

// View student details
function viewStudent(studentId) {
    const student = allStudents.find(s => s.id === studentId);
    if (student) {
        // Create modal to show student details
        const modalHtml = `
            <div class="modal fade" id="studentDetailsModal" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">Student Details</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            <div class="row">
                                <div class="col-md-6">
                                    <h6>Personal Information</h6>
                                    <p><strong>Name:</strong> ${student.name}</p>
                                    <p><strong>Class:</strong> ${student.class}</p>
                                    <p><strong>Section:</strong> ${student.section || 'N/A'}</p>
                                    <p><strong>Roll No:</strong> ${student.roll}</p>
                                    <p><strong>Enrollment:</strong> <code>${student.enrollment}</code></p>
                                </div>
                                <div class="col-md-6">
                                    <h6>Contact Information</h6>
                                    <p><strong>Phone:</strong> ${student.phone || 'N/A'}</p>
                                    <p><strong>Email:</strong> ${student.email || 'N/A'}</p>
                                    <p><strong>Address:</strong> ${student.address || 'N/A'}</p>
                                </div>
                            </div>
                            <div class="row mt-3">
                                <div class="col-12">
                                    <h6>Registration Details</h6>
                                    <p><strong>Registered By:</strong> ${student.registered_by}</p>
                                    <p><strong>Registration Date:</strong> ${student.registration_date ? new Date(student.registration_date).toLocaleString() : 'N/A'}</p>
                                    <p><strong>Face Images:</strong> <span class="badge ${student.face_images_count > 0 ? 'bg-success' : 'bg-warning'}">${student.face_images_count || 0} images</span></p>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                            <button type="button" class="btn btn-primary" onclick="editStudent(${student.id})">
                                <i class="fa fa-edit me-1"></i>Edit Student
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Remove existing modal if any
        const existingModal = document.getElementById('studentDetailsModal');
        if (existingModal) {
            existingModal.remove();
        }
        
        // Add new modal and show it
        document.body.insertAdjacentHTML('beforeend', modalHtml);
        const modal = new bootstrap.Modal(document.getElementById('studentDetailsModal'));
        modal.show();
    }
}

// Edit student - Open modal with student data
function editStudent(studentId) {
    const student = allStudents.find(s => s.id === studentId);
    if (!student) {
        showToast('Student not found', 'danger');
        return;
    }
    
    console.log('📝 Editing student:', student);
    
    // Fill form with student data
    document.getElementById('editStudentId').value = student.id;
    document.getElementById('editStudentName').value = student.name;
    document.getElementById('editStudentClass').value = student.class;
    document.getElementById('editStudentSection').value = student.section || 'A';
    document.getElementById('editStudentRoll').value = student.roll;
    document.getElementById('editStudentPhone').value = student.phone || '';
    document.getElementById('editStudentEmail').value = student.email || '';
    document.getElementById('editStudentAddress').value = student.address || '';
    
    // Show edit modal
    const editModal = new bootstrap.Modal(document.getElementById('editStudentModal'));
    editModal.show();
}

// Update student using PUT API
async function updateStudent() {
    const studentId = document.getElementById('editStudentId').value;
    const student = allStudents.find(s => s.id == studentId);
    
    if (!student) {
        showToast('Student not found', 'danger');
        return;
    }
    
    // Get form data
    const formData = {
        name: document.getElementById('editStudentName').value.trim(),
        class: document.getElementById('editStudentClass').value,
        section: document.getElementById('editStudentSection').value,
        roll: parseInt(document.getElementById('editStudentRoll').value),
        phone: document.getElementById('editStudentPhone').value.trim(),
        email: document.getElementById('editStudentEmail').value.trim(),
        address: document.getElementById('editStudentAddress').value.trim()
    };
    
    console.log('📝 Updating student:', { studentId, ...formData });
    
    // Validate required fields
    if (!formData.name || !formData.class || !formData.roll) {
        showToast('Please fill all required fields (Name, Class, Roll Number)', 'warning');
        return;
    }
    
    try {
        const token = localStorage.getItem('authToken');
        if (!token) {
            throw new Error('No authentication token found');
        }
        
        const updateBtn = document.querySelector('#editStudentModal .btn-primary');
        const originalText = updateBtn.innerHTML;
        updateBtn.innerHTML = '<i class="fa fa-spinner fa-spin me-1"></i>Updating...';
        updateBtn.disabled = true;
        
        // Call UPDATE API
        const response = await fetch(`http://localhost:5000/api/school/students/${studentId}`, {
            method: 'PUT',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        if (response.status === 401) {
            throw new Error('Authentication failed');
        }
        
        const data = await response.json();
        
        if (data.success) {
            showToast(`✅ Student "${formData.name}" updated successfully`, 'success');
            console.log('🎓 Student updated:', data.student);
            
            // Close modal
            const editModal = bootstrap.Modal.getInstance(document.getElementById('editStudentModal'));
            editModal.hide();
            
            // Reload students list
            loadStudents();
        } else {
            throw new Error(data.message || 'Failed to update student');
        }
        
    } catch (error) {
        console.error('❌ Error updating student:', error);
        showToast(`❌ Error updating student: ${error.message}`, 'danger');
        
        if (error.message === 'Authentication failed') {
            setTimeout(() => {
                window.location.href = 'login.php';
            }, 2000);
        }
    } finally {
        // Reset button state
        const updateBtn = document.querySelector('#editStudentModal .btn-primary');
        updateBtn.innerHTML = '<i class="fa fa-save me-1"></i>Update Student';
        updateBtn.disabled = false;
    }
}

// Delete student
async function deleteStudent(studentId) {
    const student = allStudents.find(s => s.id === studentId);
    if (!student) return;
    
    if (!confirm(`Are you sure you want to delete student:\n\n${student.name}\nClass: ${student.class}${student.section ? `-${student.section}` : ''}\nRoll No: ${student.roll}\n\nThis action cannot be undone!`)) {
        return;
    }
    
    try {
        const token = localStorage.getItem('authToken');
        if (!token) {
            throw new Error('No authentication token found');
        }
        
        const response = await fetch(`http://localhost:5000/api/school/students/${studentId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        if (response.status === 401) {
            throw new Error('Authentication failed');
        }
        
        const data = await response.json();
        
        if (data.success) {
            showToast(`✅ Student "${student.name}" deleted successfully`, 'success');
            // Reload students list
            loadStudents();
        } else {
            throw new Error(data.message || 'Failed to delete student');
        }
        
    } catch (error) {
        console.error('❌ Error deleting student:', error);
        showToast(`❌ Error deleting student: ${error.message}`, 'danger');
        
        if (error.message === 'Authentication failed') {
            setTimeout(() => {
                window.location.href = 'login.php';
            }, 2000);
        }
    }
}

// Show toast notification
function showToast(message, type = 'info') {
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
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    toastElement.addEventListener('hidden.bs.toast', () => {
        toastElement.remove();
    });
}
</script>

<style>
.table th {
    font-weight: 600;
    font-size: 0.875rem;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.badge {
    font-size: 0.75rem;
}

.card {
    border: none;
    border-radius: 0.5rem;
}

.page-item.active .page-link {
    background-color: #0d6efd;
    border-color: #0d6efd;
}

.btn-sm {
    padding: 0.25rem 0.5rem;
    font-size: 0.875rem;
}

/* Edit modal styles */
#editStudentModal .modal-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

#editStudentModal .modal-title {
    font-weight: 600;
}
</style>