# Frontend Integration Guide

## ✅ What Was Fixed

The frontend has been updated to properly integrate with the backend API instead of using simulated/fake data.

### Changes Made

1. **Login Page (`login.html`)**
   - ✅ Now makes actual API calls to `/api/auth/login`
   - ✅ Stores JWT token in localStorage
   - ✅ Redirects to appropriate dashboard based on user role
   - ✅ Shows proper error messages from API

2. **Register Page (`register.html`)**
   - ✅ Now makes actual API calls to `/api/auth/register`
   - ✅ Validates input on both frontend and backend
   - ✅ Shows password strength indicator
   - ✅ Redirects to login page after successful registration
   - ✅ Note: Role is automatically set to 'participant' by backend

3. **API Client (`assests/js/api.js`)**
   - ✅ Centralized API communication
   - ✅ Automatic JWT token management
   - ✅ Handles authentication errors (401)
   - ✅ Supports all major endpoints (auth, events, media, attendance)

4. **Backend Validation**
   - ✅ Fixed validation decorator to handle GET requests
   - ✅ Updated register route to properly validate input
   - ✅ Added proper error handling and responses

## 🚀 How to Test

### 1. Start the Backend Server

```bash
cd backend
python run.py
```

You should see:
```
✅ Database connected successfully
✅ Database tables created successfully
 * Running on http://127.0.0.1:5000
```

### 2. Open Frontend Pages

Open these pages in your browser:

- **Home**: `frontend/index.html`
- **Login**: `frontend/login.html`
- **Register**: `frontend/register.html`
- **API Test**: `frontend/test-api.html` (for testing API integration)

### 3. Test Login

1. Go to `frontend/login.html`
2. Use test credentials:
   - Username: `admin`
   - Password: `Admin123!`
3. Click "Login"
4. You should be redirected to the admin dashboard

### 4. Test Registration

1. Go to `frontend/register.html`
2. Fill in the form with:
   - First Name: Your name
   - Last Name: Your last name
   - Username: Choose a unique username
   - Email: Your email
   - Password: At least 8 characters with uppercase, lowercase, and digit
   - Role: Select any role (will be set to 'participant' by backend)
3. Check "I agree to terms"
4. Click "Create Account"
5. You should be redirected to login page

### 5. Test API Integration

1. Go to `frontend/test-api.html`
2. Click each test button to verify:
   - ✅ Login works
   - ✅ Registration works
   - ✅ Get Events works
   - ✅ Get Profile works (after login)

## 📋 Available Test Accounts

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `Admin123!` |
| Coordinator | `coordinator` | `Coord123!` |
| Volunteer | `volunteer` | `Volun123!` |
| Participant | `participant` | `Parti123!` |

## 🔧 API Endpoints Used

### Authentication
- `POST /api/auth/login` - Login with username/password
- `POST /api/auth/register` - Register new user
- `GET /api/auth/profile` - Get current user profile (requires auth)

### Events
- `GET /api/events/` - List all events
- `GET /api/events/<id>` - Get event details
- `POST /api/events/` - Create event (requires auth)
- `POST /api/events/<id>/register` - Register for event (requires auth)

### Media
- `GET /api/media/event/<event_id>` - Get event media
- `POST /api/media/upload` - Upload media (requires auth)

### Attendance
- `POST /api/attendance/` - Mark attendance (requires auth)
- `GET /api/attendance/event/<event_id>` - Get event attendance (requires auth)

## 🔐 Authentication Flow

1. **User logs in** → Frontend sends credentials to `/api/auth/login`
2. **Backend validates** → Returns JWT token and user info
3. **Frontend stores token** → Saves in localStorage
4. **Subsequent requests** → Include token in Authorization header
5. **Token expires** → User redirected to login page

## 📝 Code Examples

### Login Example

```javascript
// Login user
const response = await apiClient.login('admin', 'Admin123!');
console.log(response.user); // User object
console.log(response.token); // JWT token

// Token is automatically stored and used for future requests
```

### Register Example

```javascript
// Register new user
const userData = {
    username: 'newuser',
    email: 'newuser@example.com',
    password: 'Password123!',
    first_name: 'New',
    last_name: 'User'
};

const response = await apiClient.register(userData);
console.log(response.user); // Created user object
```

### Get Events Example

```javascript
// Get all events
const response = await apiClient.getEvents();
console.log(response.events); // Array of events

// Get events with filters
const filtered = await apiClient.getEvents({
    category: 'Cultural',
    status: 'approved'
});
```

### Protected Request Example

```javascript
// Get user profile (requires authentication)
const response = await apiClient.getProfile();
console.log(response.user); // Current user object

// If not authenticated, automatically redirects to login
```

## 🐛 Troubleshooting

### Issue: "Failed to fetch" error

**Solution**: Make sure the backend server is running on http://localhost:5000

### Issue: CORS errors

**Solution**: The backend is configured to allow requests from localhost. Check that CORS_ORIGINS in `.env` includes your frontend URL.

### Issue: "Invalid credentials" on login

**Solution**: Make sure you're using the correct test account credentials. Check `backend/scripts/check_status.py` to see available users.

### Issue: Registration fails with validation error

**Solution**: Ensure password meets requirements:
- At least 8 characters
- Contains uppercase letter
- Contains lowercase letter
- Contains digit

### Issue: Token expired

**Solution**: JWT tokens expire after 15 minutes. Login again to get a new token.

## 🎯 Next Steps

### Recommended Improvements

1. **Add Loading States**: Show spinners during API calls
2. **Better Error Handling**: Display user-friendly error messages
3. **Form Validation**: Add client-side validation before API calls
4. **Dashboard Pages**: Complete the dashboard pages for each role
5. **Event Management**: Add event creation and management UI
6. **Media Gallery**: Add media upload and gallery UI
7. **Notifications**: Add toast notifications for success/error messages

### Additional Features to Implement

- Password reset functionality
- Profile editing
- Event search and filtering
- Real-time updates (WebSockets)
- File upload with progress bar
- Responsive design improvements

## 📚 Resources

- **Backend API**: http://localhost:5000/api
- **API Documentation**: See `backend/SECURITY_IMPROVEMENTS.md`
- **Test Page**: `frontend/test-api.html`
- **Quick Start**: `backend/QUICK_START.md`

## ✅ Verification Checklist

- [x] Backend server running
- [x] Frontend can login with test accounts
- [x] Frontend can register new users
- [x] JWT tokens are stored and used correctly
- [x] Protected routes redirect to login when not authenticated
- [x] API errors are handled gracefully
- [x] User is redirected to appropriate dashboard after login

---

**Status**: ✅ Frontend Integration Complete
**Last Updated**: January 2025
