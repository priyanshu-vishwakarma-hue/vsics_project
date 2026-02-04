class CertificateManager {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.events = [];
        this.users = [];
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadEvents();
        this.loadUsers();
        this.loadCertificates();
    }

    bindEvents() {
        // Search and filter buttons
        document.getElementById('searchBtn').addEventListener('click', () => this.handleSearch());
        document.getElementById('searchInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.handleSearch();
        });
        document.getElementById('filterBtn').addEventListener('click', () => this.handleFilterChange());
        
        // Generate certificates button
        document.getElementById('generateCertificatesBtn').addEventListener('click', () => this.showGenerateCertificatesModal());
        
        // Save generate certificates button
        document.getElementById('saveGenerateBtn').addEventListener('click', () => this.handleGenerateCertificates());

        // Form validation
        document.getElementById('generateCertificatesForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleGenerateCertificates();
        });
    }

    async loadEvents() {
        try {
            const response = await apiClient.getEvents({ format: 'json', per_page: 100 });
            this.events = response.events || [];
            this.renderEventOptions();
        } catch (error) {
            console.error('Error loading events:', error);
        }
    }

    async loadUsers() {
        try {
            const response = await apiClient.getUsers({ format: 'json', per_page: 100 });
            this.users = response.users || [];
        } catch (error) {
            console.error('Error loading users:', error);
        }
    }

    renderEventOptions() {
        const eventFilter = document.getElementById('eventFilter');
        const generateEventSelect = document.getElementById('generateEventSelect');
        
        const currentFilterValue = eventFilter.value;
        const currentGenerateValue = generateEventSelect.value;
        
        // Update filter dropdown
        eventFilter.innerHTML = '<option value="">All Events</option>';
        this.events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = `${event.title} (${this.formatDate(event.start_date)})`;
            eventFilter.appendChild(option);
        });
        eventFilter.value = currentFilterValue;
        
        // Update generate modal dropdown
        generateEventSelect.innerHTML = '<option value="">Select Event</option>';
        this.events.forEach(event => {
            const option = document.createElement('option');
            option.value = event.id;
            option.textContent = `${event.title} (${this.formatDate(event.start_date)})`;
            generateEventSelect.appendChild(option);
        });
        generateEventSelect.value = currentGenerateValue;
    }

    async loadCertificates(page = 1) {
        try {
            this.showLoading();
            
            const filters = {
                page: page,
                per_page: 10,
                format: 'json',
                ...this.currentFilters
            };

            console.log('Loading certificates with filters:', filters);
            const response = await apiClient.getCertificates(filters);
            console.log('Certificates response:', response);

            this.renderCertificates(response.certificates || []);
            this.renderPagination(response.pagination || {});
            this.currentPage = page;

        } catch (error) {
            console.error('Error loading certificates:', error);
            this.showError('Failed to load certificates. Please try again.');
        }
    }

    renderCertificates(certificates) {
        const tbody = document.getElementById('certificateTableBody');
        const certificateTable = document.getElementById('certificateTable');
        const noCertificateMessage = document.getElementById('noCertificateMessage');
        const loadingSpinner = document.getElementById('loadingSpinner');

        loadingSpinner.style.display = 'none';

        if (certificates.length === 0) {
            certificateTable.style.display = 'none';
            noCertificateMessage.style.display = 'block';
            return;
        }

        certificateTable.style.display = 'block';
        noCertificateMessage.style.display = 'none';

        tbody.innerHTML = certificates.map(certificate => `
            <tr>
                <td>
                    <code>${this.escapeHtml(certificate.certificate_number)}</code>
                </td>
                <td>
                    <div>
                        <strong>${this.escapeHtml(certificate.user_name || 'N/A')}</strong>
                        <br>
                        <small class="text-muted">${this.escapeHtml(certificate.user_email || '')}</small>
                    </div>
                </td>
                <td>
                    ${this.escapeHtml(certificate.event_title || 'N/A')}
                </td>
                <td>
                    ${this.formatDate(certificate.issue_date)}
                </td>
                <td>
                    <span class="badge status-badge ${this.getStatusBadgeClass(certificate.status)}">
                        ${this.capitalizeFirst(certificate.status)}
                    </span>
                </td>
                <td>
                    <div class="action-buttons">
                        ${this.renderActionButtons(certificate)}
                    </div>
                </td>
            </tr>
        `).join('');
    }

    renderActionButtons(certificate) {
        let buttons = [];

        // Download button (only for issued certificates)
        if (certificate.status === 'issued') {
            buttons.push(`
                <button class="btn btn-sm btn-primary" onclick="certificateManager.downloadCertificate(${certificate.id})" title="Download Certificate">
                    <i class="fas fa-download"></i>
                </button>
            `);
        }

        // View button (always available)
        buttons.push(`
            <button class="btn btn-sm btn-outline-info" onclick="certificateManager.viewCertificate(${certificate.id})" title="View Details">
                <i class="fas fa-eye"></i>
            </button>
        `);

        // Email button (only for issued certificates)
        if (certificate.status === 'issued') {
            buttons.push(`
                <button class="btn btn-sm btn-outline-secondary" onclick="certificateManager.emailCertificate(${certificate.id})" title="Email Certificate">
                    <i class="fas fa-envelope"></i>
                </button>
            `);
        }

        // Approve button (for pending certificates)
        if (certificate.status === 'pending') {
            buttons.push(`
                <button class="btn btn-sm btn-success" onclick="certificateManager.approveCertificate(${certificate.id})" title="Approve Certificate">
                    <i class="fas fa-check"></i>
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
                    <a class="page-link" href="#" onclick="certificateManager.loadCertificates(${pagination.page - 1})">Previous</a>
                </li>
            `;
        }

        // Page numbers
        const startPage = Math.max(1, pagination.page - 2);
        const endPage = Math.min(pagination.pages, pagination.page + 2);

        for (let i = startPage; i <= endPage; i++) {
            paginationHTML += `
                <li class="page-item ${i === pagination.page ? 'active' : ''}">
                    <a class="page-link" href="#" onclick="certificateManager.loadCertificates(${i})">${i}</a>
                </li>
            `;
        }

        // Next button
        if (pagination.page < pagination.pages) {
            paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="certificateManager.loadCertificates(${pagination.page + 1})">Next</a>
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

        this.loadCertificates(1);
    }

    handleFilterChange() {
        const eventId = document.getElementById('eventFilter').value;
        const status = document.getElementById('statusFilter').value;

        this.currentFilters = {};

        if (eventId) {
            this.currentFilters.event_id = eventId;
        }

        if (status) {
            this.currentFilters.status = status;
        }

        this.loadCertificates(1);
    }

    showGenerateCertificatesModal() {
        document.getElementById('generateCertificatesForm').reset();
        document.getElementById('participantsList').innerHTML = '';
        
        const modal = new bootstrap.Modal(document.getElementById('generateCertificatesModal'));
        modal.show();
    }

    async loadEventParticipants() {
        const eventId = document.getElementById('generateEventSelect').value;
        const participantsList = document.getElementById('participantsList');
        
        if (!eventId) {
            participantsList.innerHTML = '<p class="text-muted">Please select an event first.</p>';
            return;
        }

        try {
            // Get event participants (users who attended the event)
            const attendanceResponse = await apiClient.getEventAttendance(eventId);
            const attendees = attendanceResponse.attendance || [];
            
            if (attendees.length === 0) {
                participantsList.innerHTML = '<p class="text-muted">No participants found for this event.</p>';
                return;
            }

            // Filter only attended participants
            const attendedParticipants = attendees.filter(att => att.status === 'present');
            
            if (attendedParticipants.length === 0) {
                participantsList.innerHTML = '<p class="text-muted">No participants marked as present for this event.</p>';
                return;
            }

            // Render participant checkboxes
            participantsList.innerHTML = `
                <div class="mb-3">
                    <div class="form-check">
                        <input class="form-check-input" type="checkbox" id="selectAllParticipants" onchange="certificateManager.toggleAllParticipants()">
                        <label class="form-check-label" for="selectAllParticipants">
                            <strong>Select All (${attendedParticipants.length} participants)</strong>
                        </label>
                    </div>
                </div>
                <div class="participant-list">
                    ${attendedParticipants.map(participant => `
                        <div class="form-check">
                            <input class="form-check-input participant-checkbox" type="checkbox" value="${participant.user_id}" id="participant_${participant.user_id}">
                            <label class="form-check-label" for="participant_${participant.user_id}">
                                ${this.escapeHtml(participant.user_name)} (${this.escapeHtml(participant.user_email)})
                            </label>
                        </div>
                    `).join('')}
                </div>
            `;

        } catch (error) {
            console.error('Error loading event participants:', error);
            participantsList.innerHTML = '<p class="text-danger">Error loading participants. Please try again.</p>';
        }
    }

    toggleAllParticipants() {
        const selectAll = document.getElementById('selectAllParticipants');
        const checkboxes = document.querySelectorAll('.participant-checkbox');
        
        checkboxes.forEach(checkbox => {
            checkbox.checked = selectAll.checked;
        });
    }

    async handleGenerateCertificates() {
        try {
            const eventId = document.getElementById('generateEventSelect').value;
            const selectedParticipants = Array.from(document.querySelectorAll('.participant-checkbox:checked'))
                .map(checkbox => parseInt(checkbox.value));

            if (!eventId) {
                this.showError('Please select an event.');
                return;
            }

            if (selectedParticipants.length === 0) {
                this.showError('Please select at least one participant.');
                return;
            }

            const saveBtn = document.getElementById('saveGenerateBtn');
            const originalText = saveBtn.textContent;
            saveBtn.disabled = true;
            saveBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Generating...';

            const response = await apiClient.generateCertificates(parseInt(eventId), selectedParticipants);

            console.log('Certificates generated:', response);
            
            // Close modal
            const modal = bootstrap.Modal.getInstance(document.getElementById('generateCertificatesModal'));
            modal.hide();
            
            // Reload certificates
            await this.loadCertificates(this.currentPage);
            
            let message = `Generated ${response.certificates ? response.certificates.length : 0} certificates successfully!`;
            if (response.errors && response.errors.length > 0) {
                message += `\n\nWarnings:\n${response.errors.join('\n')}`;
            }
            
            this.showSuccess(message);
            
        } catch (error) {
            console.error('Error generating certificates:', error);
            this.showError(error.message || 'Failed to generate certificates. Please try again.');
        } finally {
            const saveBtn = document.getElementById('saveGenerateBtn');
            saveBtn.disabled = false;
            saveBtn.textContent = 'Generate Certificates';
        }
    }

    async downloadCertificate(certificateId) {
        try {
            const response = await apiClient.downloadCertificate(certificateId);
            
            // Create blob and download
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `certificate_${certificateId}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            this.showSuccess('Certificate downloaded successfully!');
        } catch (error) {
            console.error('Error downloading certificate:', error);
            this.showError('Failed to download certificate.');
        }
    }

    async emailCertificate(certificateId) {
        if (!confirm('Are you sure you want to email this certificate to the participant?')) {
            return;
        }

        try {
            await apiClient.emailCertificate(certificateId);
            this.showSuccess('Certificate emailed successfully!');
        } catch (error) {
            console.error('Error emailing certificate:', error);
            this.showError('Failed to email certificate.');
        }
    }

    async approveCertificate(certificateId) {
        if (!confirm('Are you sure you want to approve this certificate?')) {
            return;
        }

        try {
            await apiClient.approveCertificate(certificateId);
            this.showSuccess('Certificate approved successfully!');
            await this.loadCertificates(this.currentPage);
        } catch (error) {
            console.error('Error approving certificate:', error);
            this.showError('Failed to approve certificate.');
        }
    }

    async viewCertificate(certificateId) {
        try {
            // Get certificate details from the current list
            const certificates = document.querySelectorAll('#certificateTableBody tr');
            let certificateData = null;
            
            // Find the certificate in the current table
            certificates.forEach(row => {
                const viewBtn = row.querySelector(`button[onclick*="viewCertificate(${certificateId})"]`);
                if (viewBtn) {
                    const cells = row.querySelectorAll('td');
                    certificateData = {
                        id: certificateId,
                        certificate_number: cells[0].textContent.trim(),
                        user_name: cells[1].querySelector('strong').textContent.trim(),
                        user_email: cells[1].querySelector('small').textContent.trim(),
                        event_title: cells[2].textContent.trim(),
                        issue_date: cells[3].textContent.trim(),
                        status: cells[4].textContent.trim()
                    };
                }
            });
            
            if (certificateData) {
                // Show certificate details in a formatted alert
                const details = `Certificate Details:
                
Certificate Number: ${certificateData.certificate_number}
Participant: ${certificateData.user_name}
Email: ${certificateData.user_email}
Event: ${certificateData.event_title}
Issue Date: ${certificateData.issue_date}
Status: ${certificateData.status}`;
                
                alert(details);
            } else {
                this.showError('Certificate details not found.');
            }
        } catch (error) {
            console.error('Error viewing certificate:', error);
            this.showError('Failed to load certificate details.');
        }
    }

    // Utility methods
    showLoading() {
        document.getElementById('loadingSpinner').style.display = 'flex';
        document.getElementById('certificateTable').style.display = 'none';
        document.getElementById('noCertificateMessage').style.display = 'none';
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

    getStatusBadgeClass(status) {
        const classes = {
            'pending': 'bg-warning',
            'issued': 'bg-success',
            'rejected': 'bg-danger'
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
}

// Initialize certificate manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.certificateManager = new CertificateManager();
    
    // Add event listener for event selection in generate modal
    document.getElementById('generateEventSelect').addEventListener('change', function() {
        window.certificateManager.loadEventParticipants();
    });
});