class EventManager {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.editingEventId = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadEvents();
    }

    bindEvents() {
        // Search and filters
        document.getElementById('searchBtn').addEventListener('click', () => this.handleSearch());
        document.getElementById('searchInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleSearch();
        });
        document.getElementById('categoryFilter').addEventListener('change', () => this.handleFilterChange());
        document.getElementById('statusFilter').addEventListener('change', () => this.handleFilterChange());

        // Create event button
        document.getElementById('createEventBtn').addEventListener('click', () => this.showCreateEventModal());

        // Save event button
        document.getElementById('saveEventBtn').addEventListener('click', () => this.handleSaveEvent());

        // Form validation
        document.getElementById('eventForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSaveEvent();
        });
    }

    async loadEvents(page = 1) {
        try {
            this.showLoading();
            
            const filters = {
                page: page,
                per_page: 10,
                format: 'json',
                ...this.currentFilters
            };

            console.log('Loading events with filters:', filters);
            const response = await apiClient.getEvents(filters);
            console.log('Events response:', response);

            this.renderEvents(response.events || []);
            this.renderPagination(response.pagination || {});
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
                    <strong>${this.escapeHtml(event.title)}</strong>
                    <br>
                    <small class="text-muted">${this.escapeHtml(event.description?.substring(0, 50) || '')}${event.description?.length > 50 ? '...' : ''}</small>
                </td>
                <td>
                    <span class="badge category-badge ${this.getCategoryBadgeClass(event.category)}">
                        ${this.escapeHtml(event.category)}
                    </span>
                </td>
                <td>
                    <div>${this.formatDate(event.start_date)}</div>
                    <small class="text-muted">${this.formatTime(event.start_date)} - ${this.formatTime(event.end_date)}</small>
                </td>
                <td>
                    <div>${this.escapeHtml(event.coordinator_name || 'N/A')}</div>
                    <small class="text-muted">Coordinator</small>
                </td>
                <td>
                    <span class="badge status-badge ${this.getStatusBadgeClass(event.status)}">
                        ${this.capitalizeFirst(event.status)}
                    </span>
                </td>
                <td>
                    <div>${event.registered_count || 0}/${event.max_participants || '∞'}</div>
                    <small class="text-muted">Registered</small>
                </td>
                <td>
                    <div class="action-buttons">
                        ${this.renderActionButtons(event)}
                    </div>
                </td>
            </tr>
        `).join('');
    }

    renderActionButtons(event) {
        let buttons = [];

        // View button (always available)
        buttons.push(`
            <button class="btn btn-sm btn-outline-primary" onclick="eventManager.viewEvent(${event.id})" title="View Details">
                <i class="fas fa-eye"></i>
            </button>
        `);

        // Edit button (for pending/approved events)
        if (['pending', 'approved'].includes(event.status)) {
            buttons.push(`
                <button class="btn btn-sm btn-outline-secondary" onclick="eventManager.editEvent(${event.id})" title="Edit Event">
                    <i class="fas fa-edit"></i>
                </button>
            `);
        }

        // Approve button (for pending events)
        if (event.status === 'pending') {
            buttons.push(`
                <button class="btn btn-sm btn-success" onclick="eventManager.approveEvent(${event.id})" title="Approve Event">
                    <i class="fas fa-check"></i>
                </button>
            `);
        }

        // Reject button (for pending events)
        if (event.status === 'pending') {
            buttons.push(`
                <button class="btn btn-sm btn-danger" onclick="eventManager.rejectEvent(${event.id})" title="Reject Event">
                    <i class="fas fa-times"></i>
                </button>
            `);
        }

        // Delete button (for pending/rejected events)
        if (['pending', 'rejected'].includes(event.status)) {
            buttons.push(`
                <button class="btn btn-sm btn-outline-danger" onclick="eventManager.deleteEvent(${event.id})" title="Delete Event">
                    <i class="fas fa-trash"></i>
                </button>
            `);
        }

        return buttons.join('');
    }

    renderPagination(pagination) {
        const paginationElement = document.getElementById('pagination');
        
        if (!pagination || pagination.pages <= 1) {
            paginationElement.innerHTML = '';
            return;
        }

        let paginationHTML = '';

        // Previous button
        if (pagination.page > 1) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="eventManager.loadEvents(${pagination.page - 1})">Previous</a>
                </li>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, pagination.page - 2);
        const endPage = Math.min(pagination.pages, pagination.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === pagination.page ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="eventManager.loadEvents(${i})">${i}</a>
                </li>
            `;
        }

        // Next button
        if (pagination.page < pagination.pages) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="eventManager.loadEvents(${pagination.page + 1})">Next</a>
                </li>
            `;
        }

        paginationElement.innerHTML = paginationHTML;
    }

    handleSearch() {
        const searchTerm = document.getElementById('searchInput').value.trim();
        if (searchTerm) {
            this.currentFilters.search = searchTerm;
        } else {
            delete this.currentFilters.search;
        }
        this.loadEvents(1);
    }

    handleFilterChange() {
        const category = document.getElementById('categoryFilter').value;
        const status = document.getElementById('statusFilter').value;

        if (category) {
            this.currentFilters.category = category;
        } else {
            delete this.currentFilters.category;
        }

        if (status) {
            this.currentFilters.status = status;
        } else {
            delete this.currentFilters.status;
        }

        this.loadEvents(1);
    }

    showCreateEventModal() {
        this.editingEventId = null;
        document.getElementById('eventModalTitle').textContent = 'Create New Event';
        document.getElementById('eventForm').reset();
        
        // Set minimum date to today
        const now = new Date();
        const minDateTime = now.toISOString().slice(0, 16);
        document.getElementById('eventStartDate').min = minDateTime;
        document.getElementById('eventEndDate').min = minDateTime;
        
        const modal = new bootstrap.Modal(document.getElementById('eventModal'));
        modal.show();
    }

    async editEvent(eventId) {
        try {
            const event = await apiClient.getEvent(eventId);
            this.editingEventId = eventId;
            
            document.getElementById('eventModalTitle').textContent = 'Edit Event';
            document.getElementById('eventTitle').value = event.title;
            document.getElementById('eventCategory').value = event.category;
            document.getElementById('eventDescription').value = event.description;
            document.getElementById('eventVenue').value = event.venue;
            document.getElementById('eventMaxParticipants').value = event.max_participants || '';
            
            // Format dates for datetime-local input
            document.getElementById('eventStartDate').value = this.formatDateTimeLocal(event.start_date);
            document.getElementById('eventEndDate').value = this.formatDateTimeLocal(event.end_date);
            
            const modal = new bootstrap.Modal(document.getElementById('eventModal'));
            modal.show();
        } catch (error) {
            console.error('Error loading event for edit:', error);
            this.showError('Failed to load event details.');
        }
    }

    async handleSaveEvent() {
        try {
            const formData = this.getFormData();
            
            if (!this.validateForm(formData)) {
                return;
            }

            const saveBtn = document.getElementById('saveEventBtn');
            const originalText = saveBtn.textContent;
            saveBtn.disabled = true;
            saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Saving...';

            let response;
            if (this.editingEventId) {
                response = await apiClient.updateEvent(this.editingEventId, formData);
            } else {
                response = await apiClient.createEvent(formData);
            }

            console.log('Event saved:', response);
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('eventModal'));
            modal.hide();
            
            // Reload events
            await this.loadEvents(this.currentPage);
            
            this.showSuccess(this.editingEventId ? 'Event updated successfully!' : 'Event created successfully!');
            
        } catch (error) {
            console.error('Error saving event:', error);
            this.showError(error.message || 'Failed to save event. Please try again.');
        } finally {
            const saveBtn = document.getElementById('saveEventBtn');
            saveBtn.disabled = false;
            saveBtn.textContent = 'Save Event';
        }
    }

    getFormData() {
        return {
            title: document.getElementById('eventTitle').value.trim(),
            category: document.getElementById('eventCategory').value,
            description: document.getElementById('eventDescription').value.trim(),
            start_date: document.getElementById('eventStartDate').value,
            end_date: document.getElementById('eventEndDate').value,
            venue: document.getElementById('eventVenue').value.trim(),
            max_participants: parseInt(document.getElementById('eventMaxParticipants').value) || null
        };
    }

    validateForm(formData) {
        // Basic validation
        if (!formData.title || !formData.category || !formData.description || 
            !formData.start_date || !formData.end_date || !formData.venue) {
            this.showError('Please fill in all required fields.');
            return false;
        }

        // Date validation
        const startDate = new Date(formData.start_date);
        const endDate = new Date(formData.end_date);
        const now = new Date();

        if (startDate < now) {
            this.showError('Start date cannot be in the past.');
            return false;
        }

        if (endDate <= startDate) {
            this.showError('End date must be after start date.');
            return false;
        }

        return true;
    }

    async approveEvent(eventId) {
        if (!confirm('Are you sure you want to approve this event?')) {
            return;
        }

        try {
            await apiClient.request(`/events/${eventId}/approve`, { method: 'PUT' });
            this.showSuccess('Event approved successfully!');
            await this.loadEvents(this.currentPage);
        } catch (error) {
            console.error('Error approving event:', error);
            this.showError('Failed to approve event.');
        }
    }

    async rejectEvent(eventId) {
        const reason = prompt('Please provide a reason for rejection (optional):');
        if (reason === null) return; // User cancelled

        try {
            await apiClient.request(`/events/${eventId}/reject`, { 
                method: 'PUT',
                body: JSON.stringify({ reason: reason || 'No reason provided' })
            });
            this.showSuccess('Event rejected successfully!');
            await this.loadEvents(this.currentPage);
        } catch (error) {
            console.error('Error rejecting event:', error);
            this.showError('Failed to reject event.');
        }
    }

    async deleteEvent(eventId) {
        if (!confirm('Are you sure you want to delete this event? This action cannot be undone.')) {
            return;
        }

        try {
            await apiClient.deleteEvent(eventId);
            this.showSuccess('Event deleted successfully!');
            await this.loadEvents(this.currentPage);
        } catch (error) {
            console.error('Error deleting event:', error);
            this.showError('Failed to delete event.');
        }
    }

    async viewEvent(eventId) {
        try {
            const event = await apiClient.getEvent(eventId);
            
            // Create a simple view modal (you can enhance this)
            const modalHTML = `
                <div class="modal fade" id="viewEventModal" tabindex="-1">
                    <div class="modal-dialog modal-lg">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">${this.escapeHtml(event.title)}</h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body">
                                <div class="row">
                                    <div class="col-md-6">
                                        <p><strong>Category:</strong> ${this.escapeHtml(event.category)}</p>
                                        <p><strong>Status:</strong> <span class="badge ${this.getStatusBadgeClass(event.status)}">${this.capitalizeFirst(event.status)}</span></p>
                                        <p><strong>Venue:</strong> ${this.escapeHtml(event.venue)}</p>
                                        <p><strong>Max Participants:</strong> ${event.max_participants || 'Unlimited'}</p>
                                    </div>
                                    <div class="col-md-6">
                                        <p><strong>Start Date:</strong> ${this.formatDateTime(event.start_date)}</p>
                                        <p><strong>End Date:</strong> ${this.formatDateTime(event.end_date)}</p>
                                        <p><strong>Coordinator:</strong> ${this.escapeHtml(event.coordinator_name || 'N/A')}</p>
                                        <p><strong>Registered:</strong> ${event.registered_count || 0}</p>
                                    </div>
                                </div>
                                <div class="mt-3">
                                    <strong>Description:</strong>
                                    <p class="mt-2">${this.escapeHtml(event.description)}</p>
                                </div>
                            </div>
                            <div class="modal-footer">
                                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // Remove existing modal if any
            const existingModal = document.getElementById('viewEventModal');
            if (existingModal) {
                existingModal.remove();
            }
            
            // Add modal to body
            document.body.insertAdjacentHTML('beforeend', modalHTML);
            
            // Show modal
            const modal = new bootstrap.Modal(document.getElementById('viewEventModal'));
            modal.show();
            
            // Remove modal from DOM when hidden
            document.getElementById('viewEventModal').addEventListener('hidden.bs.modal', function() {
                this.remove();
            });
            
        } catch (error) {
            console.error('Error viewing event:', error);
            this.showError('Failed to load event details.');
        }
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('eventsTable').style.display = 'none';
        document.getElementById('noEventsMessage').style.display = 'none';
    }

    showError(message) {
        // Simple alert for now - you can enhance this with a toast notification
        alert('Error: ' + message);
    }

    showSuccess(message) {
        // Simple alert for now - you can enhance this with a toast notification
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
            'completed': 'bg-secondary',
            'cancelled': 'bg-dark'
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

    formatDateTimeLocal(dateString) {
        if (!dateString) return '';
        const date = new Date(dateString);
        return date.toISOString().slice(0, 16);
    }
}

// Initialize event manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.eventManager = new EventManager();
});