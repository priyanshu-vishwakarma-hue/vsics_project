// Navigation handler for authenticated users
class NavigationManager {
    constructor() {
        this.token = localStorage.getItem('auth_token');
        this.init();
    }

    init() {
        // Handle navigation links that should maintain authentication
        this.setupNavigationHandlers();
        this.updateNavigationForAuthenticatedUser();
    }

    setupNavigationHandlers() {
        // Handle clicks on navigation links - use event delegation for better coverage
        document.addEventListener('click', (e) => {
            // Check if clicked element or its parent is a navigation link
            const link = e.target.closest('a[href]');
            if (!link) return;

            const href = link.getAttribute('href');
            console.log('Navigation click detected:', href);
            
            // Handle navigation to main pages from dashboard
            if (this.token && this.shouldMaintainAuth(href)) {
                console.log('Intercepting navigation to maintain auth:', href);
                e.preventDefault();
                e.stopPropagation();
                this.navigateWithAuth(href, link);
                return false;
            }
        }, true); // Use capture phase to catch events early
    }

    shouldMaintainAuth(href) {
        // Pages that should show authenticated content
        const authPages = [
            '../index.html',
            '../events.html', 
            '../announcements.html',
            '../media.html',
            'media.html',
            'index.html',
            'events.html',
            'announcements.html'
        ];
        
        const shouldMaintain = authPages.includes(href);
        console.log('Should maintain auth for', href, ':', shouldMaintain);
        return shouldMaintain;
    }

    navigateWithAuth(href, linkElement) {
        console.log('Navigating with auth to:', href);
        
        // Store current authentication state and user data
        const currentUser = this.getCurrentUser();
        if (currentUser) {
            sessionStorage.setItem('nav_user_data', JSON.stringify(currentUser));
            console.log('Stored user data for navigation:', currentUser);
        }
        
        // Store the fact that we're navigating from an authenticated context
        sessionStorage.setItem('nav_from_dashboard', 'true');
        sessionStorage.setItem('nav_return_role', this.getUserRole());
        
        // Add visual feedback
        if (linkElement) {
            linkElement.style.opacity = '0.6';
            setTimeout(() => {
                if (linkElement) linkElement.style.opacity = '1';
            }, 200);
        }
        
        // Navigate to the page
        console.log('Redirecting to:', href);
        window.location.href = href;
    }

    getCurrentUser() {
        // Try to get user data from dashboard manager if available
        if (typeof dashboardManager !== 'undefined' && dashboardManager.userData) {
            return dashboardManager.userData;
        }
        
        // Try to get from session storage
        const storedData = sessionStorage.getItem('nav_user_data');
        if (storedData) {
            try {
                return JSON.parse(storedData);
            } catch (e) {
                console.error('Error parsing stored user data:', e);
            }
        }
        
        return null;
    }

    getUserRole() {
        const user = this.getCurrentUser();
        if (user && user.role) {
            return user.role;
        }
        
        // Try to determine from current page
        const path = window.location.pathname;
        if (path.includes('admin')) return 'admin';
        if (path.includes('coordinator')) return 'coordinator';
        if (path.includes('volunteer')) return 'volunteer';
        if (path.includes('participant')) return 'participant';
        
        return 'participant'; // default
    }

    updateNavigationForAuthenticatedUser() {
        if (!this.token) return;

        // Update navigation links to show user is logged in
        const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
        navLinks.forEach(link => {
            const href = link.getAttribute('href');
            if (this.shouldMaintainAuth(href)) {
                // Add a visual indicator that user is authenticated
                link.classList.add('authenticated-nav');
                link.title = 'Navigate while staying logged in';
            }
        });

        // Add user info to navbar if not already present
        this.addUserInfoToNavbar();
        
        // Add return to dashboard link if we're on a main page
        this.addReturnToDashboard();
    }

    addReturnToDashboard() {
        // Check if we're on a main page and came from dashboard
        const fromDashboard = sessionStorage.getItem('nav_from_dashboard');
        const returnRole = sessionStorage.getItem('nav_return_role');
        
        if (fromDashboard && returnRole && !window.location.pathname.includes('/dashboards/')) {
            const navbar = document.querySelector('.navbar-nav');
            if (navbar && !navbar.querySelector('.return-dashboard')) {
                const returnLink = document.createElement('li');
                returnLink.className = 'nav-item return-dashboard';
                returnLink.innerHTML = `
                    <a class="nav-link btn btn-outline-light btn-sm ms-2" href="dashboards/${returnRole}.html">
                        <i class="fas fa-tachometer-alt me-1"></i>Back to Dashboard
                    </a>
                `;
                navbar.appendChild(returnLink);
            }
        }
    }

    addUserInfoToNavbar() {
        const navbar = document.querySelector('.navbar-nav');
        if (!navbar || navbar.querySelector('.user-info')) return;

        // Get user data from session storage if available
        const userData = sessionStorage.getItem('nav_user_data');
        if (userData) {
            try {
                const user = JSON.parse(userData);
                const userInfo = document.createElement('li');
                userInfo.className = 'nav-item dropdown user-info';
                userInfo.innerHTML = `
                    <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown">
                        <i class="fas fa-user me-1"></i>${user.first_name || 'User'}
                    </a>
                    <ul class="dropdown-menu">
                        <li><a class="dropdown-item" href="dashboards/${user.role}.html">
                            <i class="fas fa-tachometer-alt me-2"></i>Dashboard
                        </a></li>
                        <li><hr class="dropdown-divider"></li>
                        <li><a class="dropdown-item" href="#" onclick="navigationManager.logout()">
                            <i class="fas fa-sign-out-alt me-2"></i>Logout
                        </a></li>
                    </ul>
                `;
                navbar.appendChild(userInfo);
            } catch (e) {
                console.error('Error parsing user data for navbar:', e);
            }
        }
    }

    logout() {
        // Clear all authentication data
        localStorage.removeItem('auth_token');
        sessionStorage.removeItem('nav_user_data');
        sessionStorage.removeItem('nav_from_dashboard');
        sessionStorage.removeItem('nav_return_role');
        
        // Redirect to login
        const loginPath = window.location.pathname.includes('/dashboards/') ? '../login.html' : 'login.html';
        window.location.href = loginPath;
    }
}

// Initialize navigation manager
let navigationManager;
document.addEventListener('DOMContentLoaded', function() {
    console.log('Navigation manager initializing...');
    navigationManager = new NavigationManager();
    console.log('Navigation manager initialized');
});

// Add CSS for authenticated navigation
const style = document.createElement('style');
style.textContent = `
    .authenticated-nav {
        position: relative;
    }
    
    .authenticated-nav::after {
        content: '';
        position: absolute;
        bottom: -2px;
        left: 50%;
        transform: translateX(-50%);
        width: 4px;
        height: 4px;
        background-color: #28a745;
        border-radius: 50%;
    }
    
    .user-info .dropdown-menu {
        min-width: 180px;
    }
    
    .return-dashboard .nav-link {
        border-radius: 4px;
        font-size: 0.9rem;
    }
`;
document.head.appendChild(style);