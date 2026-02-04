class AnnouncementManager {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.editingAnnouncementId = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadAnnouncements();
    }

    bindEvents() {
        // Create announcement button
        document.getElementById('createAnnouncementBtn').addEventListener('click', () => this.showCreateAnnouncementModal());
        
        // Save announcement button
        document.getElementById('saveAnnouncementBtn').addEventListener('click', () => this.handleSaveAnnouncement());

        // Filter buttons
        document.getElementById('filterBtn').addEventListener('click', () => this.handleFilterChange());

        // Form validation
        document.getElementById('announcementForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSaveAnnouncement();
        });
    }

    async loadAnnouncements(page = 1) {
        try {
            this.showLoading();
            
            const filters = {
                page: page,
                per_page: 10,
                format: 'json',
                ...this.currentFilters
            };

            console.log('Loading announcements with filters:', filters);
            const response = await apiClient.getAnnouncements(filters);
            console.log('Announcements response:', response);

            this.renderAnnouncements(response.announcements || []);
            this.renderPagination(response.pagination || {});
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading announcements:', error);
            this.showError('Failed to load announcements. Please try again.');
        }
    }

    renderAnnouncements(announcements) {
        const container = document.getElementById('announcementsContainer');
        const noAnnouncementMessage = document.getElementById('noAnnouncementMessage');
        const loadingSpinner = document.getElementById('loadingSpinner');

        loadingSpinner.style.display = 'none';

        if (announcements.length === 0) {
            container.style.display = 'none';
            noAnnouncementMessage.style.display = 'block';
            return;
        }

        container.style.display = 'block';
        noAnnouncementMessage.style.display = 'none';

        container.innerHTML = announcements.map(announcement => `
            <div class="announcement-card">
                <div class="d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                        <h5>
                            <i class="fas ${this.getPriorityIcon(announcement.priority)} me-2 ${this.getPriorityColor(announcement.priority)}"></i>
                            ${this.escapeHtml(announcement.title)}
                            <span class="badge ${this.getPriorityBadgeClass(announcement.priority)} ms-2">${this.capitalizeFirst(announcement.priority)}</span>
                        </h5>
                        <p class="mb-2">${this.escapeHtml(announcement.content)}</p>
                        <div class="d-flex justify-content-between align-items-center">
                            <small class="text-muted">
                                <i class="fas fa-clock me-1"></i>Posted on ${this.formatDate(announcement.created_at)} | 
                                <i class="fas fa-user me-1"></i>${this.escapeHtml(announcement.author_name || 'Unknown')}
                            </small>
                            <div class="d-flex align-items-center">
                                <span class="badge bg-info me-2">${this.capitalizeFirst(announcement.target_audience)}</span>
                                ${announcement.is_active ? '<span class="badge bg-success">Active</span>' : '<span class="badge bg-secondary">Inactive</span>'}
                            </div>
                        </div>
                    </div>
                    <div class="ms-3">
                        <div class="btn-group-vertical">
                            <button class="btn btn-sm btn-outline-secondary mb-1" onclick="announcementManager.editAnnouncement(${announcement.id})" title="Edit Announcement">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-outline-danger" onclick="announcementManager.deleteAnnouncement(${announcement.id})" title="Delete Announcement">
                                <i class="fas fa-trash"></i>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');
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
                    <a class="page-link" href="#" onclick="announcementManager.loadAnnouncements(${pagination.page - 1})">Previous</a>
                </li>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, pagination.page - 2);
        const endPage = Math.min(pagination.pages, pagination.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === pagination.page ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="announcementManager.loadAnnouncements(${i})">${i}</a>
                </li>
            `;
        }

        // Next button
        if (pagination.page < pagination.pages) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="announcementManager.loadAnnouncements(${pagination.page + 1})">Next</a>
                </li>
            `;
        }

        paginationElement.innerHTML = paginationHTML;
    }

    handleFilterChange() {
        const priority = document.getElementById('priorityFilter').value;
        const targetAudience = document.getElementById('audienceFilter').value;

        this.currentFilters = {};

        if (priority) {
            this.currentFilters.priority = priority;
        }

        if (targetAudience) {
            this.currentFilters.target_audience = targetAudience;
        }

        this.loadAnnouncements(1);
    }

    showCreateAnnouncementModal() {
        this.editingAnnouncementId = null;
        document.getElementById('announcementModalTitle').textContent = 'Create New Announcement';
        document.getElementById('announcementForm').reset();
        document.getElementById('announcementPriority').value = 'medium';
        document.getElementById('announcementAudience').value = 'all';
        document.getElementById('announcementActive').checked = true;
        
        const modal = new bootstrap.Modal(document.getElementById('announcementModal'));
        modal.show();
    }

    async editAnnouncement(announcementId) {
        try {
            // Find the announcement in the current list
            const announcementsContainer = document.getElementById('announcementsContainer');
            const announcementCards = announcementsContainer.querySelectorAll('.announcement-card');
            
            // For now, we'll use a simple approach since we don't have a getAnnouncement endpoint
            // In a real implementation, you'd fetch the announcement details
            this.editingAnnouncementId = announcementId;
            
            document.getElementById('announcementModalTitle').textContent = 'Edit Announcement';
            
            // You would normally load the announcement data here
            // const announcement = await apiClient.getAnnouncement(announcementId);
            // Then populate the form fields
            
            const modal = new bootstrap.Modal(document.getElementById('announcementModal'));
            modal.show();
        } catch (error) {
            console.error('Error loading announcement for edit:', error);
            this.showError('Failed to load announcement details.');
        }
    }

    async handleSaveAnnouncement() {
        try {
            const formData = this.getFormData();
            
            if (!this.validateForm(formData)) {
                return;
            }

            const saveBtn = document.getElementById('saveAnnouncementBtn');
            const originalText = saveBtn.textContent;
            saveBtn.disabled = true;
            saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Saving...';

            let response;
            if (this.editingAnnouncementId) {
                response = await apiClient.updateAnnouncement(this.editingAnnouncementId, formData);
            } else {
                response = await apiClient.createAnnouncement(formData);
            }

            console.log('Announcement saved:', response);
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('announcementModal'));
            modal.hide();
            
            // Reload announcements
            await this.loadAnnouncements(this.currentPage);
            
            this.showSuccess(this.editingAnnouncementId ? 'Announcement updated successfully!' : 'Announcement created successfully!');
            
        } catch (error) {
            console.error('Error saving announcement:', error);
            this.showError(error.message || 'Failed to save announcement. Please try again.');
        } finally {
            const saveBtn = document.getElementById('saveAnnouncementBtn');
            saveBtn.disabled = false;
            saveBtn.textContent = 'Save Announcement';
        }
    }

    getFormData() {
        return {
            title: document.getElementById('announcementTitle').value.trim(),
            content: document.getElementById('announcementContent').value.trim(),
            priority: document.getElementById('announcementPriority').value,
            target_audience: document.getElementById('announcementAudience').value,
            is_active: document.getElementById('announcementActive').checked
        };
    }

    validateForm(formData) {
        // Basic validation
        if (!formData.title || !formData.content) {
            this.showError('Please fill in all required fields.');
            return false;
        }

        if (formData.title.length < 3) {
            this.showError('Title must be at least 3 characters long.');
            return false;
        }

        if (formData.content.length < 10) {
            this.showError('Content must be at least 10 characters long.');
            return false;
        }

        return true;
    }

    async deleteAnnouncement(announcementId) {
        if (!confirm('Are you sure you want to delete this announcement? This action cannot be undone.')) {
            return;
        }

        try {
            await apiClient.deleteAnnouncement(announcementId);
            this.showSuccess('Announcement deleted successfully!');
            await this.loadAnnouncements(this.currentPage);
        } catch (error) {
            console.error('Error deleting announcement:', error);
            this.showError('Failed to delete announcement.');
        }
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('announcementsContainer').style.display = 'none';
        document.getElementById('noAnnouncementMessage').style.display = 'none';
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

    getPriorityIcon(priority) {
        const icons = {
            'urgent': 'fa-exclamation-triangle',
            'high': 'fa-exclamation-circle',
            'medium': 'fa-info-circle',
            'low': 'fa-check-circle'
        };
        return icons[priority] || 'fa-info-circle';
    }

    getPriorityColor(priority) {
        const colors = {
            'urgent': 'text-danger',
            'high': 'text-warning',
            'medium': 'text-primary',
            'low': 'text-success'
        };
        return colors[priority] || 'text-primary';
    }

    getPriorityBadgeClass(priority) {
        const classes = {
            'urgent': 'bg-danger',
            'high': 'bg-warning',
            'medium': 'bg-primary',
            'low': 'bg-success'
        };
        return classes[priority] || 'bg-primary';
    }

    capitalizeFirst(str) {
        if (!str) return '';
        return str.charAt(0).toUpperCase() + str.slice(1);
    }

    formatDate(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleDateString();
    }
}

// Initialize announcement manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.announcementManager = new AnnouncementManager();
});