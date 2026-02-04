class CoordinatorCreateEvent {
    constructor() {
        this.init();
    }

    init() {
        this.bindEvents();
        this.setMinDateTime();
    }

    bindEvents() {
        // Form submission
        document.getElementById('createEventForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleCreateEvent();
        });

        // Logout functionality
        document.getElementById('logoutBtn').addEventListener('click', (e) => {
            e.preventDefault();
            this.logout();
        });

        // Date validation
        document.getElementById('startDate').addEventListener('change', () => {
            this.validateDates();
        });

        document.getElementById('endDate').addEventListener('change', () => {
            this.validateDates();
        });
    }

    setMinDateTime() {
        // Set minimum date to current date and time
        const now = new Date();
        const minDateTime = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
        
        document.getElementById('startDate').min = minDateTime;
        document.getElementById('endDate').min = minDateTime;
    }

    validateDates() {
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;

        if (startDate && endDate) {
            const start = new Date(startDate);
            const end = new Date(endDate);

            if (end <= start) {
                document.getElementById('endDate').setCustomValidity('End date must be after start date');
            } else {
                document.getElementById('endDate').setCustomValidity('');
            }
        }
    }

    async handleCreateEvent() {
        try {
            // Validate form
            const form = document.getElementById('createEventForm');
            if (!form.checkValidity()) {
                form.reportValidity();
                return;
            }

            // Get form data
            const formData = new FormData(form);
            const eventData = {
                title: formData.get('title'),
                description: formData.get('description'),
                category: formData.get('category'),
                start_date: formData.get('start_date'),
                end_date: formData.get('end_date'),
                venue: formData.get('venue'),
                max_participants: parseInt(formData.get('max_participants'))
            };

            // Validate dates
            const startDate = new Date(eventData.start_date);
            const endDate = new Date(eventData.end_date);
            const now = new Date();

            if (startDate <= now) {
                this.showError('Start date must be in the future');
                return;
            }

            if (endDate <= startDate) {
                this.showError('End date must be after start date');
                return;
            }

            // Show loading state
            const createBtn = document.getElementById('createEventBtn');
            const originalText = createBtn.innerHTML;
            createBtn.disabled = true;
            createBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Creating Event...';

            console.log('Creating event with data:', eventData);

            // Create event
            const response = await apiClient.createEvent(eventData);
            console.log('Event created:', response);

            this.showSuccess('Event created successfully! Redirecting to My Events...');
            
            // Redirect to My Events page after a short delay
            setTimeout(() => {
                window.location.href = 'coordinator-my-events.html';
            }, 2000);

        } catch (error) {
            console.error('Error creating event:', error);
            this.showError(error.message || 'Failed to create event. Please try again.');
            
            // Reset button
            const createBtn = document.getElementById('createEventBtn');
            createBtn.disabled = false;
            createBtn.innerHTML = '<i class="fas fa-plus me-1"></i>Create Event';
        }
    }

    logout() {
        apiClient.removeToken();
        window.location.href = '../login.html';
    }

    showError(message) {
        alert('Error: ' + message);
    }

    showSuccess(message) {
        alert('Success: ' + message);
    }
}

// Initialize the coordinator create event manager
const coordinatorCreateEvent = new CoordinatorCreateEvent();