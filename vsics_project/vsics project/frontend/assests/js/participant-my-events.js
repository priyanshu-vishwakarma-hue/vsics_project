class ParticipantMyEvents {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.participantId = null;
        this.init();
    }

    async init() {
        await this.loadParticipantProfile();
        this.loadMyEvents();
        this.loadEventStats();
    }

    async loadParticipantProfile() {
        try {
            const profile = await apiClient.getProfile();
            this.participantId = profile.user.id;
        } catch (error) {
            console.error('Error loading participant profile:', error);
        }
    }

    async loadMyEvents(page = 1) {
        try {
            this.showLoading();
            
            // For now, we'll create mock data since participant events API might not exist
            // In a real implementation, you'd call: await apiClient.getParticipantEvents(filters);
            const mockEvents = this.generateMockEvents();
            
            this.renderEvents(mockEvents);
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading my events:', error);
            this.renderEvents([]);
        }
    }

    generateMockEvents() {
        // Generate some mock events for demonstration
        const events = [
            {
                id: 1,
                title: 'Cultural Fest 2024',
                category: 'Cultural',
                start_date: '2024-02-15T10:00:00',
                end_date: '2024-02-15T18:00:00',
                venue: 'Main Hall',
                status: 'registered',
                registration_date: '2024-01-15T09:30:00',
                attendance_status: null
            },
            {
                id: 2,
                title: 'Tech Symposium',
                category: 'Technical',
                start_date: '2024-01-20T09:00:00',
                end_date: '2024-01-20T17:00:00',
                venue: 'Auditorium',
                status: 'completed',
                registration_date: '2024-01-05T14:20:00',
                attendance_status: 'present'
            },
            {
                id: 3,
                title: 'Sports Tournament',
                category: 'Sports',
                start_date: '2024-03-01T08:00:00',
                end_date: '2024-03-01T16:00:00',
                venue: 'Sports Complex',
                status: 'registered',
                registration_date: '2024-01-18T11:45:00',
                attendance_status: null
            },
            {
                id: 4,
                title: 'Academic Workshop',
                category: 'Academic',
                start_date: '2024-01-10T14:00:00',
                end_date: '2024-01-10T17:00:00',
                venue: 'Conference Room',
                status: 'completed',
                registration_date: '2024-01-01T10:00:00',
                attendance_status: 'present'
            }
        ];
        
        return events;
    }

    async loadEventStats() {
        try {
            const events = this.generateMockEvents();
            
            const registered = events.filter(e => e.status === 'registered').length;
            const upcoming = events.filter(e => new Date(e.start_date) > new Date()).length;
            const completed = events.filter(e => e.status === 'completed').length;
            const attended = events.filter(e => e.attendance_status === 'present').length;

            document.getElementById('registeredCount').textContent = registered;
            document.getElementById('upcomingCount').textContent = upcoming;
            document.getElementById('completedCount').textContent = completed;
            document.getElementById('attendedCount').textContent = attended;
        } catch (error) {
            console.error('Error loading event stats:', error);
        }
    }

    renderEvents(events) {
        const tbody = document.getElementById('eventsTableBody');
        const eventsTable = document.getElementById('eventsTable');
        const noEventsMessage = document.getElementById('noEventsMessage');
        const loadingSpinner = document.getElementById('loadingSpinner');

        loadingSpinner.style.display = 'none';

        if (events.length === 0) {
            eventsTable.style.display = 'none';
            noEventsMessage.style.display = 'block';
            return;
        }

        eventsTable.style.display = 'block';
        noEventsMessage.style.display = 'none';

        tbody.innerHTML = events.map(event => `
            <tr>
                <td>
                    <div>
                        <strong>${this.escapeHtml(event.title)}</strong>
                        <br>
                        <small class="text-muted">Registered: ${this.formatDate(event.registration_date)}</small>
                    </div>
                </td>
                <td>
                    <span class="badge ${this.getCategoryBadgeClass(event.category)}">
                        ${this.escapeHtml(event.category)}
                    </span>
                </td>
                <td>
                    <div>
                        <strong>${this.formatDate(event.start_date)}</strong>
                        <br>
                        <small class="text-muted">${this.formatTime(event.start_date)} - ${this.formatTime(event.end_date)}</small>
                    </div>
                </td>
                <td>${this.escapeHtml(event.venue)}</td>
                <td>
                    <span class="badge ${this.getStatusBadgeClass(event.status)}">
                        ${this.capitalizeFirst(event.status)}
                    </span>
                    ${event.attendance_status ? `<br><small class="text-muted">Attended: ${this.capitalizeFirst(event.attendance_status)}</small>` : ''}
                </td>
                <td>
                    <div class="btn-group" role="group">
                        <button class="btn btn-sm btn-outline-primary" onclick="participantMyEvents.viewEvent(${event.id})" title="View Details">
                            <i class="fas fa-eye"></i>
                        </button>
                        ${this.renderActionButtons(event)}
                    </div>
                </td>
            </tr>
        `).join('');
    }

    renderActionButtons(event) {
        let buttons = [];

        // Certificate button (for completed events with attendance)
        if (event.status === 'completed' && event.attendance_status === 'present') {
            buttons.push(`
                <button class="btn btn-sm btn-success" onclick="participantMyEvents.downloadCertificate(${event.id})" title="Download Certificate">
                    <i class="fas fa-certificate"></i>
                </button>
            `);
        }

        // Cancel registration button (for upcoming events)
        if (event.status === 'registered' && new Date(event.start_date) > new Date()) {
            buttons.push(`
                <button class="btn btn-sm btn-outline-danger" onclick="participantMyEvents.cancelRegistration(${event.id})" title="Cancel Registration">
                    <i class="fas fa-times"></i>
                </button>
            `);
        }

        return buttons.join('');
    }

    applyFilters() {
        const status = document.getElementById('statusFilter').value;
        const category = document.getElementById('categoryFilter').value;

        this.currentFilters = {};

        if (status) {
            this.currentFilters.status = status;
        }

        if (category) {
            this.currentFilters.category = category;
        }

        this.loadMyEvents(1);
    }

    clearFilters() {
        document.getElementById('statusFilter').value = '';
        document.getElementById('categoryFilter').value = '';
        this.currentFilters = {};
        this.loadMyEvents(1);
    }

    refreshEvents() {
        this.loadMyEvents(this.currentPage);
        this.loadEventStats();
    }

    viewEvent(eventId) {
        window.location.href = `../events.html?event_id=${eventId}`;
    }

    async downloadCertificate(eventId) {
        try {
            // In a real implementation:
            // const response = await apiClient.downloadCertificate(eventId);
            this.showSuccess('Certificate download will be available soon!');
        } catch (error) {
            console.error('Error downloading certificate:', error);
            this.showError('Failed to download certificate.');
        }
    }

    async cancelRegistration(eventId) {
        if (!confirm('Are you sure you want to cancel your registration for this event?')) {
            return;
        }

        try {
            // In a real implementation:
            // await apiClient.cancelEventRegistration(eventId);
            this.showSuccess('Registration cancelled successfully!');
            this.refreshEvents();
        } catch (error) {
            console.error('Error cancelling registration:', error);
            this.showError('Failed to cancel registration.');
        }
    }

    showAvailableEvents() {
        window.location.href = '../events.html';
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('eventsTable').style.display = 'none';
        document.getElementById('noEventsMessage').style.display = 'none';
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

    getCategoryBadgeClass(category) {
        const classes = {
            'Cultural': 'bg-info',
            'Technical': 'bg-primary',
            'Sports': 'bg-success',
            'Academic': 'bg-warning'
        };
        return classes[category] || 'bg-secondary';
    }

    getStatusBadgeClass(status) {
        const classes = {
            'registered': 'bg-primary',
            'completed': 'bg-success',
            'cancelled': 'bg-danger',
            'attended': 'bg-info'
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
}

// Initialize participant my events manager
const participantMyEvents = new ParticipantMyEvents();

// Global functions for onclick handlers
window.applyFilters = () => participantMyEvents.applyFilters();
window.clearFilters = () => participantMyEvents.clearFilters();
window.refreshEvents = () => participantMyEvents.refreshEvents();
window.showAvailableEvents = () => participantMyEvents.showAvailableEvents();