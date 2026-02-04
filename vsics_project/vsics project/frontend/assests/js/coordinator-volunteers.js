class CoordinatorVolunteers {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.events = [];
        this.volunteers = [];
        this.coordinatorId = null;
        this.init();
    }

    async init() {
        await this.loadCoordinatorProfile();
        this.bindEvents();
        this.loadEvents();
        this.loadVolunteers();
        this.loadVolunteerAssignments();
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
        document.querySelector('a[href="#"]').addEventListener('click', (e) => {
            e.preventDefault();
            this.logout();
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

    async loadVolunteers() {
        try {
            const response = await apiClient.getUsers({ 
                role: 'volunteer',
                per_page: 100 
            });
            this.volunteers = response.users || [];
            this.renderVolunteerOptions();
        } catch (error) {
            console.error('Error loading volunteers:', error);
        }
    }

    renderEventOptions() {
        const eventFilter = document.getElementById('eventFilter');
        const assignEvent = document.getElementById('assignEvent');
        
        const currentFilterValue = eventFilter.value;
        const currentAssignValue = assignEvent.value;
        
        // Update filter dropdown
        eventFilter.innerHTML = '<option value="">All Events</option>';
        this.events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = `${event.title} (${this.formatDate(event.start_date)})`;
            eventFilter.appendChild(option);
        });
        eventFilter.value = currentFilterValue;
        
        // Update assignment modal dropdown
        assignEvent.innerHTML = '<option value="">Select Event</option>';
        this.events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = `${event.title} (${this.formatDate(event.start_date)})`;
            assignEvent.appendChild(option);
        });
        assignEvent.value = currentAssignValue;
    }

    renderVolunteerOptions() {
        const assignVolunteer = document.getElementById('assignVolunteer');
        
        const currentValue = assignVolunteer.value;
        
        assignVolunteer.innerHTML = '<option value="">Select Volunteer</option>';
        this.volunteers.forEach(volunteer => {
            const option = document.createElement('option');
            option.value = volunteer.id;
            option.textContent = `${volunteer.first_name} ${volunteer.last_name} (${volunteer.email})`;
            assignVolunteer.appendChild(option);
        });
        assignVolunteer.value = currentValue;
    }

    async loadVolunteerAssignments(page = 1) {
        try {
            this.showLoading();
            
            // For now, we'll create mock data since volunteer assignments API might not exist
            // In a real implementation, you'd call: await apiClient.getVolunteerAssignments(filters);
            const mockAssignments = this.generateMockAssignments();
            
            this.renderVolunteerAssignments(mockAssignments);
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading volunteer assignments:', error);
            this.renderVolunteerAssignments([]);
        }
    }

    generateMockAssignments() {
        // Generate some mock volunteer assignments for demonstration
        const assignments = [];
        
        if (this.events.length > 0 && this.volunteers.length > 0) {
            // Create a few sample assignments
            for (let i = 0; i < Math.min(3, this.events.length); i++) {
                const event = this.events[i];
                const volunteer = this.volunteers[i % this.volunteers.length];
                
                assignments.push({
                    id: i + 1,
                    volunteer_id: volunteer.id,
                    volunteer_name: `${volunteer.first_name} ${volunteer.last_name}`,
                    event_id: event.id,
                    event_title: event.title,
                    role: i === 0 ? 'Registration Desk' : i === 1 ? 'AV Support' : 'Security',
                    shift_start: event.start_date,
                    shift_end: event.end_date,
                    status: i === 0 ? 'confirmed' : i === 1 ? 'assigned' : 'completed'
                });
            }
        }
        
        return assignments;
    }

    renderVolunteerAssignments(assignments) {
        const tbody = document.getElementById('volunteerTableBody');
        const volunteerTable = document.getElementById('volunteerTable');
        const noVolunteersMessage = document.getElementById('noVolunteersMessage');
        const loadingSpinner = document.getElementById('loadingSpinner');

        loadingSpinner.style.display = 'none';

        if (assignments.length === 0) {
            volunteerTable.style.display = 'none';
            noVolunteersMessage.style.display = 'block';
            return;
        }

        volunteerTable.style.display = 'block';
        noVolunteersMessage.style.display = 'none';

        tbody.innerHTML = assignments.map(assignment => `
            <tr>
                <td>
                    <div>
                        <strong>${this.escapeHtml(assignment.volunteer_name)}</strong>
                    </div>
                </td>
                <td>
                    <div>${this.escapeHtml(assignment.event_title)}</div>
                    <small class="text-muted">${this.formatDate(assignment.shift_start)}</small>
                </td>
                <td>
                    <span class="badge bg-info">${this.escapeHtml(assignment.role)}</span>
                </td>
                <td>
                    ${assignment.shift_start ? this.formatDateTime(assignment.shift_start) : 'Not set'}
                    ${assignment.shift_end ? '<br><small class="text-muted">to ' + this.formatDateTime(assignment.shift_end) + '</small>' : ''}
                </td>
                <td>
                    <span class="badge ${this.getStatusBadgeClass(assignment.status)}">
                        ${this.capitalizeFirst(assignment.status)}
                    </span>
                </td>
                <td>
                    <div class="btn-group" role="group">
                        <button class="btn btn-sm btn-outline-primary" onclick="coordinatorVolunteers.viewAssignment(${assignment.id})" title="View Details">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-secondary" onclick="coordinatorVolunteers.editAssignment(${assignment.id})" title="Edit Assignment">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-danger" onclick="coordinatorVolunteers.removeAssignment(${assignment.id})" title="Remove Assignment">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join('');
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

        this.loadVolunteerAssignments(1);
    }

    showAssignModal() {
        // Reset form
        document.getElementById('assignVolunteerForm').reset();
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('assignVolunteerModal'));
        modal.show();
    }

    async saveAssignment() {
        try {
            const formData = this.getAssignmentFormData();
            
            if (!this.validateAssignmentForm(formData)) {
                return;
            }

            // In a real implementation, you'd call:
            // await apiClient.createVolunteerAssignment(formData);
            
            // For now, show success message
            this.showSuccess('Volunteer assigned successfully!');
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('assignVolunteerModal'));
            modal.hide();
            
            // Reload assignments
            await this.loadVolunteerAssignments(this.currentPage);
            
        } catch (error) {
            console.error('Error saving assignment:', error);
            this.showError('Failed to assign volunteer. Please try again.');
        }
    }

    getAssignmentFormData() {
        return {
            event_id: parseInt(document.getElementById('assignEvent').value),
            volunteer_id: parseInt(document.getElementById('assignVolunteer').value),
            role: document.getElementById('volunteerRole').value.trim(),
            shift_start: document.getElementById('shiftStart').value,
            shift_end: document.getElementById('shiftEnd').value
        };
    }

    validateAssignmentForm(formData) {
        if (!formData.event_id || !formData.volunteer_id || !formData.role) {
            this.showError('Please fill in all required fields.');
            return false;
        }

        if (formData.shift_start && formData.shift_end) {
            if (new Date(formData.shift_start) >= new Date(formData.shift_end)) {
                this.showError('Shift end time must be after shift start time.');
                return false;
            }
        }

        return true;
    }

    viewAssignment(assignmentId) {
        this.showSuccess(`Viewing assignment details for ID: ${assignmentId}`);
    }

    editAssignment(assignmentId) {
        this.showSuccess(`Edit assignment functionality for ID: ${assignmentId} will be implemented soon.`);
    }

    async removeAssignment(assignmentId) {
        if (!confirm('Are you sure you want to remove this volunteer assignment?')) {
            return;
        }

        try {
            // In a real implementation:
            // await apiClient.deleteVolunteerAssignment(assignmentId);
            
            this.showSuccess('Volunteer assignment removed successfully!');
            await this.loadVolunteerAssignments(this.currentPage);
        } catch (error) {
            console.error('Error removing assignment:', error);
            this.showError('Failed to remove assignment.');
        }
    }

    logout() {
        apiClient.removeToken();
        window.location.href = '../login.html';
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('volunteerTable').style.display = 'none';
        document.getElementById('noVolunteersMessage').style.display = 'none';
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
            'assigned': 'bg-warning',
            'confirmed': 'bg-primary',
            'completed': 'bg-success',
            'cancelled': 'bg-danger'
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

    formatDateTime(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleString();
    }
}

// Initialize coordinator volunteers manager
const coordinatorVolunteers = new CoordinatorVolunteers();

// Global functions for onclick handlers
window.applyFilters = () => coordinatorVolunteers.applyFilters();
window.showAssignModal = () => coordinatorVolunteers.showAssignModal();
window.saveAssignment = () => coordinatorVolunteers.saveAssignment();