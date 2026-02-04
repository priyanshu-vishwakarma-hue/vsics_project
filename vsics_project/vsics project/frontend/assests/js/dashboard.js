// Shared Dashboard Functionality with Real API Integration

class DashboardManager {
    constructor(role) {
        this.role = role;
        // Use the global apiClient instance - make sure it exists
        this.apiClient = typeof apiClient !== 'undefined' ? apiClient : null;
        this.userData = null;
    }

    async init() {
        try {
            // Ensure apiClient exists
            if (!this.apiClient) {
                console.error('ApiClient not available in DashboardManager');
                this.apiClient = typeof apiClient !== 'undefined' ? apiClient : null;
                if (!this.apiClient) {
                    this.showError('API client not initialized. Please refresh the page.');
                    return;
                }
            }
            
            // Ensure token is loaded from localStorage
            const token = localStorage.getItem('auth_token');
            console.log('Dashboard init - localStorage token:', token ? token.substring(0, 30) + '...' : 'NONE');
            
            if (!token) {
                console.log('No token in localStorage, redirecting to login');
                window.location.href = '../login.html';
                return;
            }
            
            // Make sure apiClient has the token
            if (!this.apiClient.token) {
                console.log('ApiClient missing token, setting it now');
                this.apiClient.token = token;
            }
            
            console.log('Dashboard initializing for role:', this.role);

            // Load user profile
            await this.loadUserProfile();
            
            // Load role-specific data
            switch(this.role) {
                case 'admin':
                    await this.loadAdminDashboard();
                    break;
                case 'coordinator':
                    await this.loadCoordinatorDashboard();
                    break;
                case 'volunteer':
                    await this.loadVolunteerDashboard();
                    break;
                case 'participant':
                    await this.loadParticipantDashboard();
                    break;
            }
            
            console.log('Dashboard loaded successfully');
        } catch (error) {
            console.error('Dashboard initialization error:', error);
            this.showError('Failed to load dashboard data: ' + error.message);
        }
    }

    async loadUserProfile() {
        try {
            console.log('Loading user profile...');
            const response = await this.apiClient.getProfile();
            this.userData = response.user;
            
            console.log('User profile loaded:', this.userData);
            
            // Update welcome message
            const welcomeText = document.querySelector('.navbar-text');
            if (welcomeText && this.userData) {
                welcomeText.textContent = `Welcome, ${this.userData.first_name}!`;
            }
        } catch (error) {
            console.error('Failed to load user profile:', error);
            // If profile fails, might be auth issue (401 Unauthorized or 422 Invalid Token)
            if (error.message.includes('401') || error.message.includes('422') || 
                error.message.includes('Unauthorized') || error.message.includes('Invalid token')) {
                console.log('Authentication error detected, clearing token and redirecting to login');
                this.apiClient.removeToken();
                window.location.href = '../login.html';
            }
            throw error;
        }
    }

    // Admin Dashboard Functions
    async loadAdminDashboard() {
        await Promise.all([
            this.loadAdminStats(),
            this.loadPendingEvents(),
            this.loadAdminCharts()
        ]);
    }

    async loadAdminStats() {
        // In real implementation, these would be API calls
        // For now, using mock data
        this.updateStat('totalEvents', 42);
        this.updateStat('totalUsers', 256);
        this.updateStat('pendingEvents', 5);
        this.updateStat('totalParticipants', 1024);
    }

    async loadPendingEvents() {
        // Mock pending events data
        const pendingEvents = [
            {
                id: 1,
                title: 'Annual Cultural Fest',
                category: 'Cultural',
                coordinator: 'Dr. Sharma',
                start_date: '2023-12-15'
            },
            {
                id: 2,
                title: 'Coding Competition',
                category: 'Technical',
                coordinator: 'Prof. Gupta',
                start_date: '2023-11-20'
            }
        ];

        const tbody = document.querySelector('#pendingEventsTable tbody');
        if (tbody) {
            tbody.innerHTML = pendingEvents.map(event => `
                <tr>
                    <td>${event.title}</td>
                    <td><span class="badge bg-info">${event.category}</span></td>
                    <td>${event.coordinator}</td>
                    <td>${event.start_date}</td>
                    <td>
                        <button class="btn btn-sm btn-success me-1" onclick="dashboardManager.approveEvent(${event.id})">
                            <i class="fas fa-check me-1"></i>Approve
                        </button>
                        <button class="btn btn-sm btn-danger" onclick="dashboardManager.rejectEvent(${event.id})">
                            <i class="fas fa-times me-1"></i>Reject
                        </button>
                    </td>
                </tr>
            `).join('');
        }
    }

    async loadAdminCharts() {
        // Initialize charts if Chart.js is available
        if (typeof Chart !== 'undefined') {
            this.initAdminCharts();
        }
    }

    initAdminCharts() {
        // Events by category chart
        const eventsByCategoryCtx = document.getElementById('eventsByCategoryChart');
        if (eventsByCategoryCtx) {
            new Chart(eventsByCategoryCtx.getContext('2d'), {
                type: 'pie',
                data: {
                    labels: ['Cultural', 'Sports', 'Technical'],
                    datasets: [{
                        data: [15, 12, 15],
                        backgroundColor: ['#4e73df', '#1cc88a', '#36b9cc']
                    }]
                },
                options: {
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        }

        // Users by role chart
        const usersByRoleCtx = document.getElementById('usersByRoleChart');
        if (usersByRoleCtx) {
            new Chart(usersByRoleCtx.getContext('2d'), {
                type: 'bar',
                data: {
                    labels: ['Admin', 'Coordinator', 'Volunteer', 'Participant'],
                    datasets: [{
                        label: 'User Count',
                        data: [3, 12, 45, 196],
                        backgroundColor: '#4e73df'
                    }]
                },
                options: {
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    },
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        }
    }

    async approveEvent(eventId) {
        try {
            // In real implementation: await this.apiClient.updateEvent(eventId, { status: 'approved' });
            this.showSuccess(`Event ${eventId} approved successfully`);
            await this.loadPendingEvents();
        } catch (error) {
            this.showError('Failed to approve event');
        }
    }

    async rejectEvent(eventId) {
        try {
            // In real implementation: await this.apiClient.updateEvent(eventId, { status: 'rejected' });
            this.showSuccess(`Event ${eventId} rejected`);
            await this.loadPendingEvents();
        } catch (error) {
            this.showError('Failed to reject event');
        }
    }

    // Coordinator Dashboard Functions
    async loadCoordinatorDashboard() {
        await Promise.all([
            this.loadCoordinatorStats(),
            this.loadMyEvents(),
            this.loadRecentAnnouncements(),
            this.loadCoordinatorCharts()
        ]);
    }

    async loadCoordinatorStats() {
        try {
            // Load real stats from API
            const [eventsResponse, attendanceResponse, volunteersResponse] = await Promise.all([
                this.apiClient.getEvents({ coordinator_id: this.userData.id, format: 'json' }),
                this.apiClient.getAllAttendance({ format: 'json' }),
                this.apiClient.getUsers({ role: 'volunteer', format: 'json' })
            ]);

            const myEvents = eventsResponse.events || [];
            const pendingEvents = myEvents.filter(event => event.status === 'pending');
            
            // Calculate total participants from all coordinator's events
            let totalParticipants = 0;
            for (const event of myEvents) {
                if (event.participants_count) {
                    totalParticipants += event.participants_count;
                }
            }

            this.updateStat('myEvents', myEvents.length);
            this.updateStat('totalParticipantsCoord', totalParticipants);
            this.updateStat('pendingApprovals', pendingEvents.length);
            this.updateStat('totalVolunteers', volunteersResponse.users ? volunteersResponse.users.length : 0);
        } catch (error) {
            console.error('Error loading coordinator stats:', error);
            // Fallback to default values
            this.updateStat('myEvents', 0);
            this.updateStat('totalParticipantsCoord', 0);
            this.updateStat('pendingApprovals', 0);
            this.updateStat('totalVolunteers', 0);
        }
    }

    async loadMyEvents() {
        try {
            const response = await this.apiClient.getEvents({ 
                coordinator_id: this.userData.id, 
                format: 'json',
                per_page: 10 
            });
            const myEvents = response.events || [];

            const tbody = document.querySelector('#myEventsTable tbody');
            if (tbody) {
                if (myEvents.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="6" class="text-center text-muted">
                                <i class="fas fa-calendar-times fa-2x mb-2"></i>
                                <p>No events found. <a href="coordinator-create-event.html">Create your first event</a></p>
                            </td>
                        </tr>
                    `;
                } else {
                    tbody.innerHTML = myEvents.map(event => `
                        <tr>
                            <td>${this.escapeHtml(event.title)}</td>
                            <td><span class="badge bg-info">${this.escapeHtml(event.category)}</span></td>
                            <td>${this.formatDate(event.start_date)}</td>
                            <td>${event.participants_count || 0}</td>
                            <td><span class="badge ${this.getStatusBadgeClass(event.status)}">${this.capitalizeFirst(event.status)}</span></td>
                            <td>
                                <button class="btn btn-sm btn-primary me-1" onclick="dashboardManager.viewEvent(${event.id})">
                                    <i class="fas fa-eye me-1"></i>View
                                </button>
                                <button class="btn btn-sm btn-secondary" onclick="dashboardManager.editEvent(${event.id})">
                                    <i class="fas fa-edit me-1"></i>Edit
                                </button>
                            </td>
                        </tr>
                    `).join('');
                }
            }
        } catch (error) {
            console.error('Error loading my events:', error);
            const tbody = document.querySelector('#myEventsTable tbody');
            if (tbody) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="6" class="text-center text-danger">
                            <i class="fas fa-exclamation-triangle fa-2x mb-2"></i>
                            <p>Failed to load events. Please try again.</p>
                        </td>
                    </tr>
                `;
            }
        }
    }

    async loadCoordinatorCharts() {
        if (typeof Chart !== 'undefined') {
            this.initCoordinatorCharts();
        }
    }

    initCoordinatorCharts() {
        this.loadChartData();
    }

    async loadChartData() {
        try {
            // Load real data for charts
            const eventsResponse = await this.apiClient.getEvents({ 
                coordinator_id: this.userData.id, 
                format: 'json' 
            });
            const events = eventsResponse.events || [];

            // Events by status chart
            const statusCounts = {
                'approved': 0,
                'pending': 0,
                'completed': 0,
                'cancelled': 0
            };

            events.forEach(event => {
                if (statusCounts.hasOwnProperty(event.status)) {
                    statusCounts[event.status]++;
                }
            });

            const eventsByStatusCtx = document.getElementById('eventsByStatusChart');
            if (eventsByStatusCtx) {
                new Chart(eventsByStatusCtx.getContext('2d'), {
                    type: 'pie',
                    data: {
                        labels: ['Approved', 'Pending', 'Completed', 'Cancelled'],
                        datasets: [{
                            data: [
                                statusCounts.approved,
                                statusCounts.pending,
                                statusCounts.completed,
                                statusCounts.cancelled
                            ],
                            backgroundColor: ['#1cc88a', '#f6c23e', '#4e73df', '#e74a3b']
                        }]
                    },
                    options: {
                        plugins: {
                            legend: {
                                position: 'bottom'
                            }
                        }
                    }
                });
            }

            // Participants by event chart
            const participantsByEventCtx = document.getElementById('participantsByEventChart');
            if (participantsByEventCtx && events.length > 0) {
                const eventLabels = events.slice(0, 6).map(event => event.title.length > 15 ? event.title.substring(0, 15) + '...' : event.title);
                const participantCounts = events.slice(0, 6).map(event => event.participants_count || 0);

                new Chart(participantsByEventCtx.getContext('2d'), {
                    type: 'bar',
                    data: {
                        labels: eventLabels,
                        datasets: [{
                            label: 'Participants',
                            data: participantCounts,
                            backgroundColor: '#4e73df'
                        }]
                    },
                    options: {
                        scales: {
                            y: {
                                beginAtZero: true
                            }
                        },
                        plugins: {
                            legend: {
                                display: false
                            }
                        }
                    }
                });
            }
        } catch (error) {
            console.error('Error loading chart data:', error);
            // Fallback to empty charts
            this.initEmptyCharts();
        }
    }

    async loadRecentAnnouncements() {
        try {
            const response = await this.apiClient.getAnnouncements({ 
                per_page: 5,
                format: 'json' 
            });
            const announcements = response.announcements || [];

            const tbody = document.querySelector('#announcementsTable tbody');
            if (tbody) {
                if (announcements.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="5" class="text-center text-muted">
                                <i class="fas fa-bullhorn fa-2x mb-2"></i>
                                <p>No announcements found.</p>
                            </td>
                        </tr>
                    `;
                } else {
                    tbody.innerHTML = announcements.map(announcement => `
                        <tr>
                            <td>${this.escapeHtml(announcement.title)}</td>
                            <td>General</td>
                            <td>${this.formatDate(announcement.created_at)}</td>
                            <td><span class="badge ${announcement.is_active ? 'bg-success' : 'bg-secondary'}">${announcement.is_active ? 'published' : 'draft'}</span></td>
                            <td>
                                <button class="btn btn-sm btn-primary me-1" onclick="dashboardManager.viewAnnouncement(${announcement.id})">
                                    <i class="fas fa-eye me-1"></i>View
                                </button>
                                <button class="btn btn-sm btn-secondary" onclick="dashboardManager.editAnnouncement(${announcement.id})">
                                    <i class="fas fa-edit me-1"></i>Edit
                                </button>
                            </td>
                        </tr>
                    `).join('');
                }
            }
        } catch (error) {
            console.error('Error loading announcements:', error);
            const tbody = document.querySelector('#announcementsTable tbody');
            if (tbody) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="5" class="text-center text-danger">
                            <i class="fas fa-exclamation-triangle fa-2x mb-2"></i>
                            <p>Failed to load announcements.</p>
                        </td>
                    </tr>
                `;
            }
        }
    }

    viewAnnouncement(announcementId) {
        window.location.href = `announcement-detail.html?announcement_id=${announcementId}`;
    }

    editAnnouncement(announcementId) {
        window.location.href = `coordinator-announcements.html?edit=${announcementId}`;
    }
        const eventsByStatusCtx = document.getElementById('eventsByStatusChart');
        if (eventsByStatusCtx) {
            new Chart(eventsByStatusCtx.getContext('2d'), {
                type: 'pie',
                data: {
                    labels: ['No Data'],
                    datasets: [{
                        data: [1],
                        backgroundColor: ['#e3e6f0']
                    }]
                },
                options: {
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        }

        const participantsByEventCtx = document.getElementById('participantsByEventChart');
        if (participantsByEventCtx) {
            new Chart(participantsByEventCtx.getContext('2d'), {
                type: 'bar',
                data: {
                    labels: ['No Events'],
                    datasets: [{
                        label: 'Participants',
                        data: [0],
                        backgroundColor: '#e3e6f0'
                    }]
                },
                options: {
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    },
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        }
    }

    // Volunteer Dashboard Functions
    async loadVolunteerDashboard() {
        await Promise.all([
            this.loadVolunteerStats(),
            this.loadRecentAssignments(),
            this.loadUpcomingEvents()
        ]);
    }

    async loadVolunteerStats() {
        try {
            // Load real stats from API
            const stats = await this.apiClient.getVolunteerStats(this.userData.id);
            
            this.updateStat('currentAssignments', stats.total_assignments);
            this.updateStat('hoursVolunteered', stats.hours_volunteered);
            this.updateStat('certificatesEarned', stats.certificates_earned);
        } catch (error) {
            console.error('Error loading volunteer stats:', error);
            // Fallback to default values
            this.updateStat('currentAssignments', 0);
            this.updateStat('hoursVolunteered', 0);
            this.updateStat('certificatesEarned', 0);
        }
    }

    async loadRecentAssignments() {
        try {
            const response = await this.apiClient.getVolunteerAssignments({ 
                volunteer_id: this.userData.id, 
                per_page: 5 
            });
            const assignments = response.assignments || [];

            const tbody = document.querySelector('#assignmentsTable tbody');
            if (tbody) {
                if (assignments.length === 0) {
                    tbody.innerHTML = `
                        <tr>
                            <td colspan="5" class="text-center text-muted">
                                <i class="fas fa-tasks fa-2x mb-2"></i>
                                <p>No assignments found. Check back later for new volunteer opportunities!</p>
                            </td>
                        </tr>
                    `;
                } else {
                    tbody.innerHTML = assignments.map(assignment => `
                        <tr>
                            <td>${this.escapeHtml(assignment.event_title)}</td>
                            <td>${this.escapeHtml(assignment.tasks || 'General volunteer')}</td>
                            <td>${this.formatDate(assignment.event_start_date)}</td>
                            <td><span class="badge ${this.getStatusBadgeClass(assignment.event_status)}">${this.capitalizeFirst(assignment.event_status)}</span></td>
                            <td>
                                <button class="btn btn-sm btn-primary" onclick="dashboardManager.viewAssignment(${assignment.id})">
                                    <i class="fas fa-eye me-1"></i>View Details
                                </button>
                            </td>
                        </tr>
                    `).join('');
                }
            }
        } catch (error) {
            console.error('Error loading assignments:', error);
            const tbody = document.querySelector('#assignmentsTable tbody');
            if (tbody) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="5" class="text-center text-danger">
                            <i class="fas fa-exclamation-triangle fa-2x mb-2"></i>
                            <p>Failed to load assignments. Please try again.</p>
                        </td>
                    </tr>
                `;
            }
        }
    }

    async loadUpcomingEvents() {
        try {
            const response = await this.apiClient.getVolunteerSchedule(this.userData.id);
            const schedule = response.schedule || [];

            const container = document.querySelector('#upcomingEventsContainer');
            if (container) {
                if (schedule.length === 0) {
                    container.innerHTML = `
                        <div class="text-center text-muted py-4">
                            <i class="fas fa-calendar-times fa-3x mb-3"></i>
                            <h5>No Upcoming Events</h5>
                            <p>You don't have any scheduled volunteer assignments.</p>
                        </div>
                    `;
                } else {
                    container.innerHTML = schedule.slice(0, 3).map(event => `
                        <div class="card mb-3">
                            <div class="card-body">
                                <h6 class="card-title">${this.escapeHtml(event.event_title)}</h6>
                                <p class="card-text mb-1">
                                    <strong>Date:</strong> ${this.formatDate(event.start_date)}<br>
                                    <strong>Venue:</strong> ${this.escapeHtml(event.venue)}
                                </p>
                                ${event.tasks ? `<p class="card-text"><strong>Tasks:</strong> ${this.escapeHtml(event.tasks)}</p>` : ''}
                                <button class="btn btn-sm btn-outline-primary" onclick="dashboardManager.viewEvent(${event.event_id})">
                                    View Event
                                </button>
                            </div>
                        </div>
                    `).join('');
                }
            }
        } catch (error) {
            console.error('Error loading upcoming events:', error);
            const container = document.querySelector('#upcomingEventsContainer');
            if (container) {
                container.innerHTML = `
                    <div class="alert alert-danger">
                        <i class="fas fa-exclamation-triangle me-2"></i>
                        Failed to load upcoming events.
                    </div>
                `;
            }
        }
    }

    // Participant Dashboard Functions
    async loadParticipantDashboard() {
        await Promise.all([
            this.loadParticipantStats(),
            this.loadRegisteredEvents(),
            this.loadCertificates()
        ]);
    }

    async loadParticipantStats() {
        this.updateStat('registeredEvents', 5);
        this.updateStat('certificatesEarned', 3);
        this.updateStat('attendanceRate', '85%');
    }

    async loadRegisteredEvents() {
        const events = [
            {
                id: 1,
                title: 'Cultural Fest',
                category: 'Cultural',
                date: '2023-12-15',
                venue: 'Main Hall'
            },
            {
                id: 2,
                title: 'Tech Symposium',
                category: 'Technical',
                date: '2023-11-20',
                venue: 'Auditorium'
            }
        ];

        const tbody = document.querySelector('#upcomingEventsTable tbody');
        if (tbody) {
            tbody.innerHTML = events.map(event => `
                <tr>
                    <td>${event.title}</td>
                    <td><span class="badge bg-info">${event.category}</span></td>
                    <td>${event.date}</td>
                    <td>${event.venue}</td>
                    <td>
                        <a href="../event_detail.html?id=${event.id}" class="btn btn-sm btn-primary">
                            <i class="fas fa-eye me-1"></i>View
                        </a>
                    </td>
                </tr>
            `).join('');
        }
    }

    async loadCertificates() {
        // Certificates table is already populated in HTML
    }

    // Utility Functions
    updateStat(elementId, value) {
        const element = document.getElementById(elementId);
        if (element) {
            element.textContent = value;
        }
    }

    viewEvent(eventId) {
        window.location.href = `event-detail.html?event_id=${eventId}`;
    }

    editEvent(eventId) {
        window.location.href = `coordinator-create-event.html?edit=${eventId}`;
    }

    viewAssignment(assignmentId) {
        window.location.href = `volunteer-assignments.html?assignment_id=${assignmentId}`;
    }

    showSuccess(message) {
        alert(message);
        // In production, use a proper notification library
    }

    showError(message) {
        alert('Error: ' + message);
        // In production, use a proper notification library
    }

    logout() {
        console.log('Dashboard logout called');
        
        // Clear all authentication data
        this.apiClient.removeToken();
        localStorage.removeItem('auth_token');
        sessionStorage.removeItem('nav_user_data');
        sessionStorage.removeItem('nav_from_dashboard');
        sessionStorage.removeItem('nav_return_role');
        
        // Redirect to login
        window.location.href = '../login.html';
    }

    // Helper methods for data formatting
    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    formatDate(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleDateString();
    }

    capitalizeFirst(str) {
        if (!str) return '';
        return str.charAt(0).toUpperCase() + str.slice(1);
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
}

// Initialize dashboard when DOM is loaded
let dashboardManager;

document.addEventListener('DOMContentLoaded', function() {
    console.log('=== DASHBOARD INITIALIZATION ===');
    console.log('Dashboard page loaded');
    console.log('Current URL:', window.location.href);
    console.log('localStorage.auth_token exists:', !!localStorage.getItem('auth_token'));
    console.log('localStorage.auth_token value:', localStorage.getItem('auth_token') ? localStorage.getItem('auth_token').substring(0, 30) + '...' : 'NONE');
    
    // Wait a moment for api.js to fully initialize
    setTimeout(() => {
        // Make sure apiClient is available
        if (typeof apiClient === 'undefined') {
            console.error('ApiClient not found! Make sure api.js is loaded first.');
            alert('Error: API client not loaded. Please refresh the page.');
            return;
        }
        
        console.log('apiClient.token exists:', !!apiClient.token);
        console.log('apiClient.token value:', apiClient.token ? apiClient.token.substring(0, 30) + '...' : 'NONE');
        
        // Reload token from localStorage in case it wasn't loaded yet
        const token = localStorage.getItem('auth_token');
        if (token && !apiClient.token) {
            console.log('Reloading token from localStorage into apiClient');
            apiClient.token = token;
        }
        
        // Determine role from page
        const path = window.location.pathname;
        let role = 'participant'; // default
        
        if (path.includes('admin')) role = 'admin';
        else if (path.includes('coordinator')) role = 'coordinator';
        else if (path.includes('volunteer')) role = 'volunteer';
        else if (path.includes('participant')) role = 'participant';
        
        console.log('Detected role:', role);
        console.log('Has token:', !!apiClient.token);
        console.log('=== STARTING DASHBOARD MANAGER ===');
        
        // Initialize dashboard
        dashboardManager = new DashboardManager(role);
        dashboardManager.init();
        
        // Setup logout button
        const logoutBtn = document.getElementById('logoutBtn');
        if (logoutBtn) {
            logoutBtn.addEventListener('click', function(e) {
                e.preventDefault();
                console.log('Logout button clicked in dashboard');
                
                try {
                    dashboardManager.logout();
                } catch (error) {
                    console.error('Logout error:', error);
                    // Emergency logout
                    localStorage.clear();
                    sessionStorage.clear();
                    window.location.href = '../login.html';
                }
            });
        } else {
            console.warn('Logout button not found');
        }
    }, 100); // Small delay to ensure api.js is fully loaded
});
