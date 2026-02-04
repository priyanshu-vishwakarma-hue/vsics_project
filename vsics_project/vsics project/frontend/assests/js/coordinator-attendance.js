class CoordinatorAttendance {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.events = [];
        this.selectedAttendance = null;
        this.coordinatorId = null;
        this.init();
    }

    async init() {
        await this.loadCoordinatorProfile();
        this.bindEvents();
        this.loadEvents();
        this.loadAttendance();
    }

    async loadCoordinatorProfile() {
        try {
            const profile = await apiClient.getProfile();
            this.coordinatorId = profile.user.id;
        } catch (error) {
            console.error('Error loading coordinator profile:', error);
        }
    }

    bindEvents() {
        // Logout functionality
        document.getElementById('logoutBtn').addEventListener('click', (e) => {
            e.preventDefault();
            this.logout();
        });

        // Event filter change
        document.getElementById('eventFilter').addEventListener('change', () => this.loadStats());

        // Save attendance button
        document.getElementById('saveAttendanceBtn').addEventListener('click', () => this.handleSaveAttendance());

        // Form validation
        document.getElementById('attendanceForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSaveAttendance();
        });
    }

    async loadEvents() {
        try {
            // Load only coordinator's events
            const response = await apiClient.getEvents({ 
                coordinator_id: this.coordinatorId,
                per_page: 100 
            });
            this.events = response.events || [];
            this.renderEventOptions();
        } catch (error) {
            console.error('Error loading events:', error);
        }
    }

    renderEventOptions() {
        const eventFilter = document.getElementById('eventFilter');
        const currentValue = eventFilter.value;
        
        eventFilter.innerHTML = '<option value="">All Events</option>';
        
        this.events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = `${event.title} (${this.formatDate(event.start_date)})`;
            eventFilter.appendChild(option);
        });
        
        // Restore previous selection
        eventFilter.value = currentValue;
    }

    async loadAttendance(page = 1) {
        try {
            this.showLoading();
            
            // Build filters to include only coordinator's events
            const filters = {
                page: page,
                per_page: 10,
                ...this.currentFilters
            };

            console.log('Loading attendance with filters:', filters);
            const response = await apiClient.getAllAttendance(filters);
            console.log('Attendance response:', response);

            let attendances = response.attendances || [];
            
            // Filter attendance to only show coordinator's events
            if (this.events.length > 0) {
                const coordinatorEventIds = this.events.map(event => event.id);
                attendances = attendances.filter(attendance => 
                    coordinatorEventIds.includes(attendance.event_id)
                );
            }

            this.renderAttendance(attendances);
            this.renderPagination(response);
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading attendance:', error);
            this.showError('Failed to load attendance records. Please try again.');
            // Show empty state instead of error
            this.renderAttendance([]);
        }
    }

    async loadStats() {
        try {
            const eventId = document.getElementById('eventFilter').value;
            
            if (eventId) {
                // Load stats for specific event
                const response = await apiClient.getAttendanceStats(eventId);
                this.renderStats(response);
            } else {
                // Load stats for all coordinator's events
                // This would need API enhancement to support coordinator-specific stats
                // For now, calculate from loaded attendance data
                this.calculateStatsFromData();
            }
        } catch (error) {
            console.error('Error loading stats:', error);
            // Don't show error for stats, just hide the cards
            document.getElementById('statsCards').style.display = 'none';
        }
    }

    calculateStatsFromData() {
        // This is a simplified calculation - in a real app, this should be done server-side
        const attendanceRows = document.querySelectorAll('#attendanceTableBody tr');
        let totalRecords = attendanceRows.length;
        let presentCount = 0;
        let absentCount = 0;

        attendanceRows.forEach(row => {
            const statusBadge = row.querySelector('.status-badge');
            if (statusBadge) {
                const status = statusBadge.textContent.toLowerCase().trim();
                if (status === 'present' || status === 'late') {
                    presentCount++;
                } else if (status === 'absent') {
                    absentCount++;
                }
            }
        });

        const attendanceRate = totalRecords > 0 ? (presentCount / totalRecords * 100) : 0;

        this.renderStats({
            total_records: totalRecords,
            present: presentCount,
            absent: absentCount,
            attendance_rate: attendanceRate
        });
    }

    renderStats(stats) {
        document.getElementById('totalRecords').textContent = stats.total_records || 0;
        document.getElementById('presentCount').textContent = stats.present || 0;
        document.getElementById('absentCount').textContent = stats.absent || 0;
        document.getElementById('attendanceRate').textContent = `${Math.round(stats.attendance_rate || 0)}%`;
        
        // Show stats cards if there are records
        if (stats.total_records > 0) {
            document.getElementById('statsCards').style.display = 'block';
        } else {
            document.getElementById('statsCards').style.display = 'none';
        }
    }

    renderAttendance(attendances) {
        const tbody = document.getElementById('attendanceTableBody');
        const attendanceTable = document.getElementById('attendanceTable');
        const noAttendanceMessage = document.getElementById('noAttendanceMessage');
        const loadingSpinner = document.getElementById('loadingSpinner');

        loadingSpinner.style.display = 'none';

        if (attendances.length === 0) {
            attendanceTable.style.display = 'none';
            noAttendanceMessage.style.display = 'block';
            return;
        }

        attendanceTable.style.display = 'block';
        noAttendanceMessage.style.display = 'none';

        tbody.innerHTML = attendances.map(attendance => `
            <tr>
                <td>
                    <div>
                        <strong>${this.escapeHtml(attendance.user_name)}</strong>
                    </div>
                </td>
                <td>
                    <div>${this.escapeHtml(attendance.event_title)}</div>
                    <small class="text-muted">${this.formatDate(this.getEventDate(attendance.event_id))}</small>
                </td>
                <td>
                    <span class="badge status-badge ${this.getStatusBadgeClass(attendance.status)}">
                        ${this.capitalizeFirst(attendance.status)}
                    </span>
                </td>
                <td>
                    ${attendance.check_in ? this.formatDateTime(attendance.check_in) : '-'}
                </td>
                <td>
                    ${attendance.check_out ? this.formatDateTime(attendance.check_out) : '-'}
                </td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="coordinatorAttendance.editAttendance(${attendance.id}, ${attendance.user_id}, ${attendance.event_id}, '${attendance.status}')" title="Edit Attendance">
                        <i class="fas fa-edit"></i>
                    </button>
                </td>
            </tr>
        `).join('');

        // Calculate and show stats
        this.calculateStatsFromData();
    }

    renderPagination(response) {
        const paginationElement = document.getElementById('pagination');
        
        if (!response || response.pages <= 1) {
            paginationElement.innerHTML = '';
            return;
        }

        let paginationHTML = '';

        // Previous button
        if (response.page > 1) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="coordinatorAttendance.loadAttendance(${response.page - 1})">Previous</a>
                </li>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, response.page - 2);
        const endPage = Math.min(response.pages, response.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === response.page ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="coordinatorAttendance.loadAttendance(${i})">${i}</a>
                </li>
            `;
        }

        // Next button
        if (response.page < response.pages) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="coordinatorAttendance.loadAttendance(${response.page + 1})">Next</a>
                </li>
            `;
        }

        paginationElement.innerHTML = paginationHTML;
    }

    applyFilters() {
        const eventId = document.getElementById('eventFilter').value;
        const status = document.getElementById('statusFilter').value;

        this.currentFilters = {};

        if (eventId) {
            this.currentFilters.event_id = eventId;
        }

        if (status) {
            this.currentFilters.status = status;
        }

        this.loadAttendance(1);
        this.loadStats();
    }

    async exportAttendance() {
        try {
            const eventId = document.getElementById('eventFilter').value;
            
            const exportBtn = event.target;
            const originalText = exportBtn.innerHTML;
            exportBtn.disabled = true;
            exportBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Exporting...';

            const response = await apiClient.exportAttendance(eventId || null, 'csv');
            
            // Create download link
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `attendance_export_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            this.showSuccess('Attendance exported successfully!');

        } catch (error) {
            console.error('Error exporting attendance:', error);
            this.showError('Failed to export attendance. Please try again.');
        } finally {
            const exportBtn = event.target;
            exportBtn.disabled = false;
            exportBtn.innerHTML = '<i class="fas fa-download me-1"></i>Export';
        }
    }

    editAttendance(attendanceId, userId, eventId, currentStatus) {
        this.selectedAttendance = {
            id: attendanceId,
            user_id: userId,
            event_id: eventId
        };

        // Find user and event names
        const event = this.events.find(e => e.id === eventId);
        
        document.getElementById('participantName').value = 'Loading...';
        document.getElementById('eventName').value = event ? event.title : 'Unknown Event';
        document.getElementById('attendanceStatus').value = currentStatus;

        // Load user details
        this.loadUserDetails(userId);

        const modal = new bootstrap.Modal(document.getElementById('attendanceModal'));
        modal.show();
    }

    async loadUserDetails(userId) {
        try {
            const user = await apiClient.getUser(userId);
            document.getElementById('participantName').value = `${user.first_name} ${user.last_name}`;
        } catch (error) {
            console.error('Error loading user details:', error);
            document.getElementById('participantName').value = 'Unknown User';
        }
    }

    async handleSaveAttendance() {
        try {
            if (!this.selectedAttendance) {
                this.showError('No attendance record selected.');
                return;
            }

            const status = document.getElementById('attendanceStatus').value;
            
            if (!status) {
                this.showError('Please select an attendance status.');
                return;
            }

            const saveBtn = document.getElementById('saveAttendanceBtn');
            const originalText = saveBtn.textContent;
            saveBtn.disabled = true;
            saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Saving...';

            await apiClient.markAttendance(
                this.selectedAttendance.event_id,
                this.selectedAttendance.user_id,
                status
            );

            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('attendanceModal'));
            modal.hide();
            
            // Reload attendance
            await this.loadAttendance(this.currentPage);
            
            this.showSuccess('Attendance updated successfully!');
            
        } catch (error) {
            console.error('Error saving attendance:', error);
            this.showError(error.message || 'Failed to save attendance. Please try again.');
        } finally {
            const saveBtn = document.getElementById('saveAttendanceBtn');
            saveBtn.disabled = false;
            saveBtn.textContent = 'Save Attendance';
        }
    }

    logout() {
        apiClient.removeToken();
        window.location.href = '../login.html';
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('attendanceTable').style.display = 'none';
        document.getElementById('noAttendanceMessage').style.display = 'none';
    }

    showError(message) {
        alert('Error: ' + message);
    }

    showSuccess(message) {
        alert('Success: ' + message);
    }

    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    getStatusBadgeClass(status) {
        const classes = {
            'present': 'bg-success',
            'absent': 'bg-danger',
            'late': 'bg-warning'
        };
        return classes[status] || 'bg-secondary';
    }

    capitalizeFirst(str) {
        if (!str) return '';
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    formatDate(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleDateString();
    }

    formatTime(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    formatDateTime(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleString();
    }

    getEventDate(eventId) {
        const event = this.events.find(e => e.id === eventId);
        return event ? event.start_date : null;
    }
}

// Initialize coordinator attendance manager
const coordinatorAttendance = new CoordinatorAttendance();

// Global functions for onclick handlers
window.applyFilters = () => coordinatorAttendance.applyFilters();
window.loadAttendance = (page) => coordinatorAttendance.loadAttendance(page);
window.exportAttendance = () => coordinatorAttendance.exportAttendance();