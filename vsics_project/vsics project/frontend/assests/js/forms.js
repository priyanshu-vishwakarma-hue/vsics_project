// Handle login form submission
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            
            try {
                const result = await apiClient.login(username, password);
                
                // Redirect based on user role
                switch (result.user.role) {
                    case 'admin':
                        window.location.href = 'dashboards/admin.html';
                        break;
                    case 'coordinator':
                        window.location.href = 'dashboards/coordinator.html';
                        break;
                    case 'volunteer':
                        window.location.href = 'dashboards/volunteer.html';
                        break;
                    case 'participant':
                        window.location.href = 'dashboards/participant.html';
                        break;
                    default:
                        alert('Unknown user role');
                }
            } catch (error) {
                alert('Login failed: ' + error.message);
            }
        });
    }

    // Handle registration form submission
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                username: document.getElementById('username').value,
                email: document.getElementById('email').value,
                password: document.getElementById('password').value,
                first_name: document.getElementById('first_name').value,
                last_name: document.getElementById('last_name').value,
                role: document.getElementById('role').value
            };
            
            try {
                const result = await apiClient.register(formData);
                alert('Registration successful! Please login.');
                window.location.href = 'login.html';
            } catch (error) {
                alert('Registration failed: ' + error.message);
            }
        });
    }

    // Handle event creation form
    const createEventForm = document.getElementById('createEventForm');
    if (createEventForm) {
        createEventForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                title: document.getElementById('title').value,
                description: document.getElementById('description').value,
                category: document.getElementById('category').value,
                start_date: document.getElementById('start_date').value,
                end_date: document.getElementById('end_date').value,
                venue: document.getElementById('venue').value,
                max_participants: document.getElementById('max_participants').value
            };
            
            try {
                const result = await apiClient.createEvent(formData);
                alert('Event created successfully!');
                window.location.reload();
            } catch (error) {
                alert('Event creation failed: ' + error.message);
            }
        });
    }
});