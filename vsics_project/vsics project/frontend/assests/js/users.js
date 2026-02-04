class UserManager {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.editingUserId = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadUsers();
    }

    bindEvents() {
        // Search and filters
        document.getElementById('searchBtn').addEventListener('click', () => this.handleSearch());
        document.getElementById('searchInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleSearch();
        });
        document.getElementById('roleFilter').addEventListener('change', () => this.handleFilterChange());
        document.getElementById('statusFilter').addEventListener('change', () => this.handleFilterChange());

        // Create user button
        document.getElementById('createUserBtn').addEventListener('click', () => this.showCreateUserModal());

        // Save user button
        document.getElementById('saveUserBtn').addEventListener('click', () => this.handleSaveUser());

        // Form validation
        document.getElementById('userForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSaveUser();
        });
    }

    async loadUsers(page = 1) {
        try {
            this.showLoading();
            
            const filters = {
                page: page,
                per_page: 10,
                format: 'json',
                ...this.currentFilters
            };

            console.log('Loading users with filters:', filters);
            const response = await apiClient.getUsers(filters);
            console.log('Users response:', response);

            this.renderUsers(response.users || []);
            this.renderPagination(response.pagination || {});
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading users:', error);
            this.showError('Failed to load users. Please try again.');
        }
    }

    renderUsers(users) {
        const tbody = document.getElementById('usersTableBody');
        const usersTable = document.getElementById('usersTable');
        const noUsersMessage = document.getElementById('noUsersMessage');
        const loadingSpinner = document.getElementById('loadingSpinner');

        loadingSpinner.style.display = 'none';

        if (users.length === 0) {
            usersTable.style.display = 'none';
            noUsersMessage.style.display = 'block';
            return;
        }

        usersTable.style.display = 'block';
        noUsersMessage.style.display = 'none';

        tbody.innerHTML = users.map(user => `
            <tr>
                <td>
                    <div class="d-flex align-items-center">
                        <div class="avatar-circle me-3">
                            ${this.getInitials(user.first_name, user.last_name)}
                        </div>
                        <div>
                            <strong>${this.escapeHtml(user.first_name)} ${this.escapeHtml(user.last_name)}</strong>
                            <br>
                            <small class="text-muted">@${this.escapeHtml(user.username)}</small>
                        </div>
                    </div>
                </td>
                <td>
                    <div>${this.escapeHtml(user.email)}</div>
                    ${user.phone ? `<small class="text-muted">${this.escapeHtml(user.phone)}</small>` : ''}
                </td>
                <td>
                    <span class="badge role-badge ${this.getRoleBadgeClass(user.role)}">
                        ${this.capitalizeFirst(user.role)}
                    </span>
                </td>
                <td>
                    <span class="badge status-badge ${this.getStatusBadgeClass(user.is_active)}">
                        ${user.is_active ? 'Active' : 'Inactive'}
                    </span>
                </td>
                <td>
                    <div>${this.formatDate(user.created_at)}</div>
                    <small class="text-muted">${this.formatTime(user.created_at)}</small>
                </td>
                <td>
                    <div class="action-buttons">
                        ${this.renderActionButtons(user)}
                    </div>
                </td>
            </tr>
        `).join('');
    }

    renderActionButtons(user) {
        let buttons = [];

        // View button (always available)
        buttons.push(`
            <button class="btn btn-sm btn-outline-primary" onclick="userManager.viewUser(${user.id})" title="View Details">
                <i class="fas fa-eye"></i>
            </button>
        `);

        // Edit button (always available for admins)
        buttons.push(`
            <button class="btn btn-sm btn-outline-secondary" onclick="userManager.editUser(${user.id})" title="Edit User">
                <i class="fas fa-edit"></i>
            </button>
        `);

        // Activate/Deactivate button
        if (user.is_active) {
            buttons.push(`
                <button class="btn btn-sm btn-warning" onclick="userManager.deactivateUser(${user.id})" title="Deactivate User">
                    <i class="fas fa-user-slash"></i>
                </button>
            `);
        } else {
            buttons.push(`
                <button class="btn btn-sm btn-success" onclick="userManager.activateUser(${user.id})" title="Activate User">
                    <i class="fas fa-user-check"></i>
                </button>
            `);
        }

        // Delete button (only for inactive users)
        if (!user.is_active) {
            buttons.push(`
                <button class="btn btn-sm btn-outline-danger" onclick="userManager.deleteUser(${user.id})" title="Delete User">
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
                    <a class="page-link" href="#" onclick="userManager.loadUsers(${pagination.page - 1})">Previous</a>
                </li>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, pagination.page - 2);
        const endPage = Math.min(pagination.pages, pagination.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === pagination.page ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="userManager.loadUsers(${i})">${i}</a>
                </li>
            `;
        }

        // Next button
        if (pagination.page < pagination.pages) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="userManager.loadUsers(${pagination.page + 1})">Next</a>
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
        this.loadUsers(1);
    }

    handleFilterChange() {
        const role = document.getElementById('roleFilter').value;
        const status = document.getElementById('statusFilter').value;

        if (role) {
            this.currentFilters.role = role;
        } else {
            delete this.currentFilters.role;
        }

        if (status) {
            this.currentFilters.is_active = status === 'active' ? 'true' : 'false';
        } else {
            delete this.currentFilters.is_active;
        }

        this.loadUsers(1);
    }

    showCreateUserModal() {
        this.editingUserId = null;
        document.getElementById('userModalTitle').textContent = 'Create New User';
        document.getElementById('userForm').reset();
        document.getElementById('userIsActive').checked = true;
        document.getElementById('passwordField').style.display = 'block';
        document.getElementById('userPassword').required = true;
        
        const modal = new bootstrap.Modal(document.getElementById('userModal'));
        modal.show();
    }

    async editUser(userId) {
        try {
            const user = await apiClient.getUser(userId);
            this.editingUserId = userId;
            
            document.getElementById('userModalTitle').textContent = 'Edit User';
            document.getElementById('userFirstName').value = user.first_name;
            document.getElementById('userLastName').value = user.last_name;
            document.getElementById('userUsername').value = user.username;
            document.getElementById('userEmail').value = user.email;
            document.getElementById('userPhone').value = user.phone || '';
            document.getElementById('userRole').value = user.role;
            document.getElementById('userIsActive').checked = user.is_active;
            
            // Hide password field for editing
            document.getElementById('passwordField').style.display = 'none';
            document.getElementById('userPassword').required = false;
            
            const modal = new bootstrap.Modal(document.getElementById('userModal'));
            modal.show();
        } catch (error) {
            console.error('Error loading user for edit:', error);
            this.showError('Failed to load user details.');
        }
    }

    async handleSaveUser() {
        try {
            const formData = this.getFormData();
            
            if (!this.validateForm(formData)) {
                return;
            }

            const saveBtn = document.getElementById('saveUserBtn');
            const originalText = saveBtn.textContent;
            saveBtn.disabled = true;
            saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Saving...';

            let response;
            if (this.editingUserId) {
                response = await apiClient.updateUser(this.editingUserId, formData);
            } else {
                response = await apiClient.createUser(formData);
            }

            console.log('User saved:', response);
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('userModal'));
            modal.hide();
            
            // Reload users
            await this.loadUsers(this.currentPage);
            
            this.showSuccess(this.editingUserId ? 'User updated successfully!' : 'User created successfully!');
            
        } catch (error) {
            console.error('Error saving user:', error);
            this.showError(error.message || 'Failed to save user. Please try again.');
        } finally {
            const saveBtn = document.getElementById('saveUserBtn');
            saveBtn.disabled = false;
            saveBtn.textContent = 'Save User';
        }
    }

    getFormData() {
        const formData = {
            first_name: document.getElementById('userFirstName').value.trim(),
            last_name: document.getElementById('userLastName').value.trim(),
            username: document.getElementById('userUsername').value.trim(),
            email: document.getElementById('userEmail').value.trim(),
            phone: document.getElementById('userPhone').value.trim() || null,
            role: document.getElementById('userRole').value,
            is_active: document.getElementById('userIsActive').checked
        };

        // Only include password for new users
        if (!this.editingUserId) {
            formData.password = document.getElementById('userPassword').value;
        }

        return formData;
    }

    validateForm(formData) {
        // Basic validation
        if (!formData.first_name || !formData.last_name || !formData.username || 
            !formData.email || !formData.role) {
            this.showError('Please fill in all required fields.');
            return false;
        }

        // Email validation
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(formData.email)) {
            this.showError('Please enter a valid email address.');
            return false;
        }

        // Password validation for new users
        if (!this.editingUserId && (!formData.password || formData.password.length < 6)) {
            this.showError('Password must be at least 6 characters long.');
            return false;
        }

        return true;
    }

    async activateUser(userId) {
        if (!confirm('Are you sure you want to activate this user?')) {
            return;
        }

        try {
            await apiClient.updateUser(userId, { is_active: true });
            this.showSuccess('User activated successfully!');
            await this.loadUsers(this.currentPage);
        } catch (error) {
            console.error('Error activating user:', error);
            this.showError('Failed to activate user.');
        }
    }

    async deactivateUser(userId) {
        if (!confirm('Are you sure you want to deactivate this user?')) {
            return;
        }

        try {
            await apiClient.updateUser(userId, { is_active: false });
            this.showSuccess('User deactivated successfully!');
            await this.loadUsers(this.currentPage);
        } catch (error) {
            console.error('Error deactivating user:', error);
            this.showError('Failed to deactivate user.');
        }
    }

    async deleteUser(userId) {
        if (!confirm('Are you sure you want to delete this user? This action cannot be undone.')) {
            return;
        }

        try {
            await apiClient.deleteUser(userId);
            this.showSuccess('User deleted successfully!');
            await this.loadUsers(this.currentPage);
        } catch (error) {
            console.error('Error deleting user:', error);
            this.showError('Failed to delete user.');
        }
    }

    async viewUser(userId) {
        try {
            const user = await apiClient.getUser(userId);
            
            // Create a simple view modal
            const modalHTML = `
                <div class="modal fade" id="viewUserModal" tabindex="-1">
                    <div class="modal-dialog modal-lg">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">
                                    <div class="avatar-circle me-3 d-inline-flex">
                                        ${this.getInitials(user.first_name, user.last_name)}
                                    </div>
                                    ${this.escapeHtml(user.first_name)} ${this.escapeHtml(user.last_name)}
                                </h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body">
                                <div class="row">
                                    <div class="col-md-6">
                                        <p><strong>Username:</strong> @${this.escapeHtml(user.username)}</p>
                                        <p><strong>Email:</strong> ${this.escapeHtml(user.email)}</p>
                                        <p><strong>Phone:</strong> ${this.escapeHtml(user.phone || 'Not provided')}</p>
                                    </div>
                                    <div class="col-md-6">
                                        <p><strong>Role:</strong> <span class="badge ${this.getRoleBadgeClass(user.role)}">${this.capitalizeFirst(user.role)}</span></p>
                                        <p><strong>Status:</strong> <span class="badge ${this.getStatusBadgeClass(user.is_active)}">${user.is_active ? 'Active' : 'Inactive'}</span></p>
                                        <p><strong>Joined:</strong> ${this.formatDateTime(user.created_at)}</p>
                                    </div>
                                </div>
                                ${user.last_login ? `
                                    <div class="mt-3">
                                        <p><strong>Last Login:</strong> ${this.formatDateTime(user.last_login)}</p>
                                    </div>
                                ` : ''}
                            </div>
                            <div class="modal-footer">
                                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                                <button type="button" class="btn btn-primary" onclick="userManager.editUser(${user.id}); bootstrap.Modal.getInstance(document.getElementById('viewUserModal')).hide();">Edit User</button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // Remove existing modal if any
            const existingModal = document.getElementById('viewUserModal');
            if (existingModal) {
                existingModal.remove();
            }
            
            // Add modal to body
            document.body.insertAdjacentHTML('beforeend', modalHTML);
            
            // Show modal
            const modal = new bootstrap.Modal(document.getElementById('viewUserModal'));
            modal.show();
            
            // Remove modal from DOM when hidden
            document.getElementById('viewUserModal').addEventListener('hidden.bs.modal', function() {
                this.remove();
            });
            
        } catch (error) {
            console.error('Error viewing user:', error);
            this.showError('Failed to load user details.');
        }
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('usersTable').style.display = 'none';
        document.getElementById('noUsersMessage').style.display = 'none';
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

    getInitials(firstName, lastName) {
        const first = firstName ? firstName.charAt(0).toUpperCase() : '';
        const last = lastName ? lastName.charAt(0).toUpperCase() : '';
        return first + last;
    }

    getRoleBadgeClass(role) {
        const classes = {
            'admin': 'bg-danger',
            'coordinator': 'bg-primary',
            'volunteer': 'bg-success',
            'participant': 'bg-info'
        };
        return classes[role] || 'bg-secondary';
    }

    getStatusBadgeClass(isActive) {
        return isActive ? 'bg-success' : 'bg-secondary';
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

// Initialize user manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.userManager = new UserManager();
});