const API_BASE_URL = 'http://127.0.0.1:5000/api';

class ApiClient {
    constructor() {
        this.token = localStorage.getItem('auth_token') || '';
        this.initTokenRefresh();
    }

    initTokenRefresh() {
        // Ensure token is always loaded from localStorage
        if (!this.token) {
            const storedToken = localStorage.getItem('auth_token');
            if (storedToken) {
                this.token = storedToken;
                console.log('ApiClient: Token loaded from localStorage');
            }
        }
    }

    setToken(token) {
        this.token = token;
        localStorage.setItem('auth_token', token);
        console.log('ApiClient: Token set and stored');
    }

    removeToken() {
        this.token = '';
        localStorage.removeItem('auth_token');
        sessionStorage.removeItem('nav_user_data');
        sessionStorage.removeItem('nav_from_dashboard');
        sessionStorage.removeItem('nav_return_role');
        console.log('ApiClient: Token and session data cleared');
    }

    // Universal logout function
    logout() {
        console.log('ApiClient: Performing logout');
        this.removeToken();
        
        // Determine correct login path
        const loginPath = window.location.pathname.includes('/dashboards/') ? '../login.html' : 'login.html';
        window.location.href = loginPath;
    }

    async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        // Don't set Content-Type for FormData, let the browser set it
        if (options.body instanceof FormData) {
            delete headers['Content-Type'];
        }

        console.log('API Request:', {
            url,
            method: options.method || 'GET',
            hasToken: !!this.token,
            headers: {...headers, Authorization: this.token ? 'Bearer ***' : 'none'}
        });

        try {
            const response = await fetch(url, {
                ...options,
                headers,
                credentials: 'include', // Include credentials for CORS
            });

            console.log('API Response:', {
                url,
                status: response.status,
                statusText: response.statusText
            });

            if (response.status === 401) {
                console.log('Authentication error (401) - removing token and redirecting');
                this.removeToken();
                // Use relative path for login redirect
                const loginPath = window.location.pathname.includes('/dashboards/') ? '../login.html' : 'login.html';
                window.location.href = loginPath;
                return;
            }
            
            if (response.status === 422) {
                console.error('Token validation error (422) - token format may be invalid');
                // Don't auto-redirect on 422, let the calling code handle it
            }

            // Handle empty responses
            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                const data = await response.json();
                
                if (!response.ok) {
                    console.error('API Error:', data);
                    throw new Error(data.error || `Request failed with status ${response.status}`);
                }

                return data;
            } else {
                // For non-JSON responses (like file downloads)
                if (!response.ok) {
                    throw new Error(`Request failed with status ${response.status}`);
                }
                return response;
            }
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    // Auth endpoints
    async login(username, password) {
        const data = await this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ username, password }),
        });
        
        if (data.token) {
            this.setToken(data.token);
        }
        
        return data;
    }

    async register(userData) {
        return await this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify(userData),
        });
    }

    async getProfile() {
        return await this.request('/auth/profile');
    }

    // Event endpoints
    async getEvents(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/events/?${queryParams}`);
    }

    async getEvent(id) {
        return await this.request(`/events/${id}`);
    }

    async createEvent(eventData) {
        return await this.request('/events/', {
            method: 'POST',
            body: JSON.stringify(eventData),
        });
    }

    async updateEvent(id, eventData) {
        return await this.request(`/events/${id}`, {
            method: 'PUT',
            body: JSON.stringify(eventData),
        });
    }

    async deleteEvent(id) {
        return await this.request(`/events/${id}`, {
            method: 'DELETE',
        });
    }

    async approveEvent(eventId) {
        return await this.request(`/events/${eventId}/approve`, {
            method: 'PUT',
        });
    }

    async rejectEvent(eventId, reason = '') {
        return await this.request(`/events/${eventId}/reject`, {
            method: 'PUT',
            body: JSON.stringify({ reason }),
        });
    }

    // User endpoints
    async getUsers(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/users?${queryParams}`);
    }

    async getUser(id) {
        return await this.request(`/users/${id}`);
    }

    async createUser(userData) {
        return await this.request('/users', {
            method: 'POST',
            body: JSON.stringify(userData),
        });
    }

    async updateUser(id, userData) {
        return await this.request(`/users/${id}`, {
            method: 'PUT',
            body: JSON.stringify(userData),
        });
    }

    async deleteUser(id) {
        return await this.request(`/users/${id}`, {
            method: 'DELETE',
        });
    }

    async registerForEvent(eventId) {
        return await this.request(`/events/${eventId}/register`, {
            method: 'POST',
        });
    }

    // Media endpoints
    async getEventMedia(eventId) {
        return await this.request(`/media/event/${eventId}`);
    }

    async getAllMedia() {
        return await this.request('/media/event');
    }

    async uploadMedia(formData) {
        return await this.request('/media/upload', {
            method: 'POST',
            body: formData,
        });
    }

    async deleteMedia(mediaId) {
        return await this.request(`/media/${mediaId}`, {
            method: 'DELETE',
        });
    }

    async approveMedia(mediaId) {
        return await this.request(`/media/${mediaId}/approve`, {
            method: 'POST',
        });
    }

    // Attendance endpoints
    async markAttendance(eventId, userId, status) {
        return await this.request('/attendance', {
            method: 'POST',
            body: JSON.stringify({ event_id: eventId, user_id: userId, status }),
        });
    }

    async getEventAttendance(eventId) {
        return await this.request(`/attendance/event/${eventId}`);
    }

    async getUserAttendance(userId) {
        return await this.request(`/attendance/user/${userId}`);
    }

    async getAllAttendance(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/attendance?${queryParams}`);
    }

    async exportAttendance(eventId = null, format = 'csv') {
        const params = new URLSearchParams({ format });
        if (eventId) params.append('event_id', eventId);
        return await this.request(`/attendance/export?${params.toString()}`);
    }

    async getAttendanceStats(eventId = null) {
        const params = eventId ? `?event_id=${eventId}` : '';
        return await this.request(`/attendance/stats${params}`);
    }

    // Finance endpoints
    async getFinances(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/finance?${queryParams}`);
    }

    async getFinance(id) {
        return await this.request(`/finance/${id}`);
    }

    async createFinance(financeData) {
        return await this.request('/finance', {
            method: 'POST',
            body: JSON.stringify(financeData),
        });
    }

    async updateFinance(id, financeData) {
        return await this.request(`/finance/${id}`, {
            method: 'PUT',
            body: JSON.stringify(financeData),
        });
    }

    async deleteFinance(id) {
        return await this.request(`/finance/${id}`, {
            method: 'DELETE',
        });
    }

    async getFinanceStats() {
        return await this.request('/finance/stats');
    }

    async getEventFinances(eventId) {
        return await this.request(`/finance/event/${eventId}`);
    }

    async approveFinance(financeId) {
        return await this.request(`/finance/approve/${financeId}`, {
            method: 'POST',
        });
    }

    async rejectFinance(financeId) {
        return await this.request(`/finance/reject/${financeId}`, {
            method: 'POST',
        });
    }

    // Certificate endpoints
    async getCertificates(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/certificates?${queryParams}`);
    }

    async generateCertificates(eventId, userIds) {
        return await this.request('/certificates/generate', {
            method: 'POST',
            body: JSON.stringify({ event_id: eventId, user_ids: userIds }),
        });
    }

    async downloadCertificate(certificateId) {
        return await this.request(`/certificates/${certificateId}/download`);
    }

    async emailCertificate(certificateId) {
        return await this.request(`/certificates/${certificateId}/email`, {
            method: 'POST',
        });
    }

    async approveCertificate(certificateId) {
        return await this.request(`/certificates/${certificateId}/approve`, {
            method: 'PUT',
        });
    }

    async verifyCertificate(certificateNumber) {
        return await this.request(`/certificates/verify/${certificateNumber}`);
    }

    // Announcement endpoints
    async getAnnouncement(id) {
        return await this.request(`/announcements/${id}`);
    }

    async getAnnouncements(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/announcements?${queryParams}`);
    }

    async createAnnouncement(announcementData) {
        return await this.request('/announcements', {
            method: 'POST',
            body: JSON.stringify(announcementData),
        });
    }

    async updateAnnouncement(id, announcementData) {
        return await this.request(`/announcements/${id}`, {
            method: 'PUT',
            body: JSON.stringify(announcementData),
        });
    }

    async deleteAnnouncement(id) {
        return await this.request(`/announcements/${id}`, {
            method: 'DELETE',
        });
    }

    async getAnnouncementStats() {
        return await this.request('/announcements/stats');
    }

    // Analytics endpoints
    async getEventsAnalytics(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/analytics/events?${queryParams}`);
    }

    async getUsersAnalytics() {
        return await this.request('/analytics/users');
    }

    async getAttendanceAnalytics() {
        return await this.request('/analytics/attendance');
    }

    async getFinanceAnalytics() {
        return await this.request('/analytics/finance');
    }

    async getDashboardAnalytics() {
        return await this.request('/analytics/dashboard');
    }

    // Volunteer endpoints
    async getVolunteerAssignments(filters = {}) {
        const queryParams = new URLSearchParams(filters).toString();
        return await this.request(`/volunteer-assignments?${queryParams}`);
    }

    async getVolunteerAssignment(id) {
        return await this.request(`/volunteer-assignments/${id}`);
    }

    async createVolunteerAssignment(assignmentData) {
        return await this.request('/volunteer-assignments', {
            method: 'POST',
            body: JSON.stringify(assignmentData),
        });
    }

    async updateVolunteerAssignment(id, assignmentData) {
        return await this.request(`/volunteer-assignments/${id}`, {
            method: 'PUT',
            body: JSON.stringify(assignmentData),
        });
    }

    async deleteVolunteerAssignment(id) {
        return await this.request(`/volunteer-assignments/${id}`, {
            method: 'DELETE',
        });
    }

    async getVolunteerStats(volunteerId) {
        return await this.request(`/volunteer-stats/${volunteerId}`);
    }

    async getVolunteerSchedule(volunteerId) {
        return await this.request(`/volunteer-schedule/${volunteerId}`);
    }

    // Additional API methods would be added here for other endpoints
}

const apiClient = new ApiClient();

// Check authentication status on page load
document.addEventListener('DOMContentLoaded', function() {
    const protectedPages = ['admin.html', 'coordinator.html', 'volunteer.html', 'participant.html'];
    const currentPage = window.location.pathname.split('/').pop();
    
    console.log('API.js DOMContentLoaded - Current page:', currentPage);
    console.log('API.js DOMContentLoaded - Has token:', !!apiClient.token);
    console.log('API.js DOMContentLoaded - Token value:', apiClient.token ? apiClient.token.substring(0, 20) + '...' : 'none');
    
    // Check if user came from dashboard (authenticated navigation)
    const fromDashboard = sessionStorage.getItem('nav_from_dashboard');
    console.log('API.js DOMContentLoaded - From dashboard:', fromDashboard);
    
    // Only redirect to login for dashboard pages that require authentication
    // Don't redirect main pages even if no token, unless they're trying to access protected features
    if (protectedPages.includes(currentPage) && !apiClient.token) {
        console.log('API.js: No token found for protected page, redirecting to login');
        window.location.href = '../login.html';
    } else {
        console.log('API.js: Authentication check passed or page is public');
        
        // If user came from dashboard, they should stay authenticated
        if (fromDashboard && !apiClient.token) {
            console.log('API.js: User came from dashboard but lost token, attempting to restore session');
            // Don't redirect immediately, let navigation manager handle it
        }
    }
});