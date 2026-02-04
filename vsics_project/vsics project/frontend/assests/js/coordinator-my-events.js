class CoordinatorMyEvents {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.events = [];
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadMyEvents();
    }

    bindEvents() {
        // Logout functionality
        document.getElementById('logoutBtn').addEventListener('click', (e) => {
            e.preventDefault();
            this.logout();
        });
    }

    async loadMyEvents(page = 1) {
        try {
            this.showLoading();
            
            // Get current user profile to get coordinator ID
            const profile = await apiClient.getProfile();
            const coordinatorId = profile.user.id;
            
            const filters = {
                page: page,
                per_page: 10,
                coordinator_id: coordinatorId,
                ...this.currentFilters
            };

            console.log('Loading coordinator events with filters:', filters);
            const response = await apiClient.getEvents(filters);
            console.log('Events response:', response);

            this.events = response.events || [];
            this.renderEvents(this.events);
            this.renderPagination(response);
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading events:', error);
            this.showError('Failed to load events. Please try again.');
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
                        <small class="text-muted">${this.escapeHtml(event.description.substring(0, 50))}...</small>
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
                    <span class="badge bg-info">
                        ${event.registered_count || 0}/${event.max_participants}
                    </span>
                </td>
                <td>
                    <span class="badge status-badge ${this.getStatusBadgeClass(event.status)}">
                        ${this.capitalizeFirst(event.status)}
                    </span>
                </td>
                <td>
                    <div class="btn-group" role="group">
                        <button class="btn btn-sm btn-outline-primary" onclick="coordinatorMyEvents.viewEvent(${event.id})" title="View Details">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-sm btn-outline-secondary" onclick="coordinatorMyEvents.editEvent(${event.id})" title="Edit Event">
                            <i class="fas fa-edit"></i>
                        </button>
                        ${event.status === 'pending' ? `
                            <button class="btn btn-sm btn-outline-danger" onclick="coordinatorMyEvents.deleteEvent(${event.id})" title="Delete Event">
                                <i class="fas fa-trash"></i>
                            </button>
                        ` : ''}
                    </div>
                </td>
            </tr>
        `).join('');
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
                    <a class="page-link" href="#" onclick="coordinatorMyEvents.loadMyEvents(${response.page - 1})">Previous</a>
                </li>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, response.page - 2);
        const endPage = Math.min(response.pages, response.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === response.page ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="coordinatorMyEvents.loadMyEvents(${i})">${i}</a>
                </li>
            `;
        }

        // Next button
        if (response.page < response.pages) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="coordinatorMyEvents.loadMyEvents(${response.page + 1})">Next</a>
                </li>
            `;
        }

        paginationElement.innerHTML = paginationHTML;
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

    async viewEvent(eventId) {
        try {
            const event = await apiClient.getEvent(eventId);
            this.showEventDetails(event);
        } catch (error) {
            console.error('Error loading event details:', error);
            this.showError('Failed to load event details.');
        }
    }

    showEventDetails(event) {
        const modalBody = document.getElementById('eventDetailsBody');
        modalBody.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <h6><strong>Event Information</strong></h6>
                    <p><strong>Title:</strong> ${this.escapeHtml(event.title)}</p>
                    <p><strong>Category:</strong> <span class="badge ${this.getCategoryBadgeClass(event.category)}">${event.category}</span></p>
                    <p><strong>Status:</strong> <span class="badge ${this.getStatusBadgeClass(event.status)}">${this.capitalizeFirst(event.status)}</span></p>
                    <p><strong>Venue:</strong> ${this.escapeHtml(event.venue)}</p>
                </div>
                <div class="col-md-6">
                    <h6><strong>Schedule & Capacity</strong></h6>
                    <p><strong>Start Date:</strong> ${this.formatDateTime(event.start_date)}</p>
                    <p><strong>End Date:</strong> ${this.formatDateTime(event.end_date)}</p>
                    <p><strong>Max Participants:</strong> ${event.max_participants}</p>
                    <p><strong>Registered:</strong> ${event.registered_count || 0}</p>
                </div>
            </div>
            <div class="row mt-3">
                <div class="col-12">
                    <h6><strong>Description</strong></h6>
                    <p>${this.escapeHtml(event.description)}</p>
                </div>
            </div>
        `;

        const modal = new bootstrap.Modal(document.getElementById('eventDetailsModal'));
        modal.show();
    }

    editEvent(eventId) {
        // Redirect to edit event page (to be created)
        window.location.href = `coordinator-edit-event.html?id=${eventId}`;
    }

    async deleteEvent(eventId) {
        if (!confirm('Are you sure you want to delete this event? This action cannot be undone.')) {
            return;
        }

        try {
            await apiClient.deleteEvent(eventId);
            this.showSuccess('Event deleted successfully!');
            this.loadMyEvents(this.currentPage);
        } catch (error) {
            console.error('Error deleting event:', error);
            this.showError('Failed to delete event. Please try again.');
        }
    }

    logout() {
        apiClient.removeToken();
        window.location.href = '../login.html';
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
            'pending': 'bg-warning',
            'approved': 'bg-success',
            'rejected': 'bg-danger',
            'completed': 'bg-info',
            'cancelled': 'bg-secondary'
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
}

// Initialize the coordinator my events manager
const coordinatorMyEvents = new CoordinatorMyEvents();

// Global functions for onclick handlers
window.applyFilters = () => coordinatorMyEvents.applyFilters();
window.loadMyEvents = (page) => coordinatorMyEvents.loadMyEvents(page);