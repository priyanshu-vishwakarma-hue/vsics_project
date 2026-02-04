# Full Dashboard Functionality - Design Document

## Architecture Overview

### System Architecture
```
Frontend (HTML/JS) <-> API Layer (Flask) <-> Database (SQLite)
```

### Technology Stack
- **Backend**: Flask, SQLAlchemy, Flask-JWT-Extended
- **Database**: SQLite (development), PostgreSQL (production ready)
- **Frontend**: Vanilla JavaScript, Bootstrap 5, Chart.js
- **Authentication**: JWT tokens with role-based access control

## Database Design

### 1. Events Table (Already exists, needs enhancement)
```python
class Event(db.Model):
    id = Integer (PK)
    name = String(200)
    description = Text
    category = String(50)  # Cultural, Technical, Sports, Academic
    start_date = DateTime
    end_date = DateTime
    venue = String(200)
    coordinator_id = Integer (FK -> users.id)
    status = String(20)  # pending, approved, rejected, completed, cancelled
    max_participants = Integer
    registration_deadline = DateTime
    created_at = DateTime
    updated_at = DateTime
```

### 2. Participation Table (New)
```python
class Participation(db.Model):
    id = Integer (PK)
    event_id = Integer (FK -> events.id)
    user_id = Integer (FK -> users.id)
    registration_date = DateTime
    status = String(20)  # registered, attended, absent, cancelled
    created_at = DateTime
```

### 3. Attendance Table (New)
```python
class Attendance(db.Model):
    id = Integer (PK)
    event_id = Integer (FK -> events.id)
    user_id = Integer (FK -> users.id)
    status = String(20)  # present, absent, late
    check_in_time = DateTime
    check_out_time = DateTime
    notes = Text
    created_at = DateTime
```

### 4. Finance Table (New)
```python
class Finance(db.Model):
    id = Integer (PK)
    event_id = Integer (FK -> events.id)
    type = String(20)  # income, expense
    category = String(100)  # registration_fees, sponsorship, venue, equipment, etc.
    amount = Decimal(10, 2)
    description = Text
    status = String(20)  # pending, completed, cancelled
    transaction_date = Date
    created_by = Integer (FK -> users.id)
    created_at = DateTime
```

### 5. Certificate Table (New)
```python
class Certificate(db.Model):
    id = Integer (PK)
    user_id = Integer (FK -> users.id)
    event_id = Integer (FK -> events.id)
    certificate_number = String(50) (Unique)
    issue_date = Date
    status = String(20)  # pending, issued, revoked
    file_path = String(500)
    issued_by = Integer (FK -> users.id)
    created_at = DateTime
```

### 6. Announcement Table (New)
```python
class Announcement(db.Model):
    id = Integer (PK)
    title = String(200)
    content = Text
    priority = String(20)  # low, medium, high, urgent
    author_id = Integer (FK -> users.id)
    target_audience = String(50)  # all, coordinators, volunteers, participants
    is_active = Boolean
    created_at = DateTime
    updated_at = DateTime
```

### 7. VolunteerAssignment Table (Already exists, needs enhancement)
```python
class VolunteerAssignment(db.Model):
    id = Integer (PK)
    event_id = Integer (FK -> events.id)
    volunteer_id = Integer (FK -> users.id)
    role = String(100)
    shift_start = DateTime
    shift_end = DateTime
    status = String(20)  # assigned, confirmed, completed, cancelled
    created_at = DateTime
```

## API Design

### Base URL: `/api`

### 1. Events API

#### GET /api/events
- **Description**: List all events with filtering
- **Query Params**: 
  - `category` (optional)
  - `status` (optional)
  - `search` (optional)
  - `page` (optional, default: 1)
  - `per_page` (optional, default: 10)
- **Response**: 
```json
{
  "events": [...],
  "total": 42,
  "page": 1,
  "per_page": 10
}
```

#### POST /api/events
- **Description**: Create new event
- **Auth**: Coordinator, Admin
- **Body**:
```json
{
  "name": "string",
  "description": "string",
  "category": "string",
  "start_date": "ISO datetime",
  "end_date": "ISO datetime",
  "venue": "string",
  "max_participants": "integer"
}
```

#### GET /api/events/:id
- **Description**: Get event details
- **Response**: Event object with participants count

#### PUT /api/events/:id
- **Description**: Update event
- **Auth**: Coordinator (own events), Admin (all events)
- **Body**: Same as POST

#### DELETE /api/events/:id
- **Description**: Delete event (soft delete)
- **Auth**: Admin only

#### PUT /api/events/:id/approve
- **Description**: Approve pending event
- **Auth**: Admin only
- **Body**: `{ "approved": true, "notes": "string" }`

#### PUT /api/events/:id/reject
- **Description**: Reject pending event
- **Auth**: Admin only
- **Body**: `{ "reason": "string" }`

#### POST /api/events/:id/register
- **Description**: Register for event
- **Auth**: Any authenticated user
- **Response**: Registration confirmation

### 2. Users API

#### GET /api/users
- **Description**: List all users
- **Auth**: Admin only
- **Query Params**: `role`, `status`, `search`, `page`, `per_page`

#### POST /api/users
- **Description**: Create new user
- **Auth**: Admin only
- **Body**: User registration data

#### GET /api/users/:id
- **Description**: Get user details
- **Auth**: Admin, or own profile

#### PUT /api/users/:id
- **Description**: Update user
- **Auth**: Admin, or own profile (limited fields)

#### DELETE /api/users/:id
- **Description**: Deactivate user
- **Auth**: Admin only

### 3. Attendance API

#### GET /api/attendance
- **Description**: List attendance records
- **Auth**: Admin, Coordinator
- **Query Params**: `event_id`, `user_id`, `status`

#### POST /api/attendance
- **Description**: Mark attendance
- **Auth**: Admin, Coordinator
- **Body**:
```json
{
  "event_id": "integer",
  "user_id": "integer",
  "status": "present|absent|late",
  "check_in_time": "ISO datetime"
}
```

#### GET /api/attendance/event/:event_id
- **Description**: Get attendance for specific event
- **Auth**: Admin, Coordinator

#### GET /api/attendance/export
- **Description**: Export attendance to CSV
- **Auth**: Admin, Coordinator
- **Query Params**: `event_id`, `format` (csv, excel)

### 4. Finance API

#### GET /api/finance
- **Description**: List all transactions
- **Auth**: Admin only
- **Query Params**: `type`, `event_id`, `status`, `date_from`, `date_to`

#### POST /api/finance
- **Description**: Add transaction
- **Auth**: Admin only
- **Body**:
```json
{
  "event_id": "integer",
  "type": "income|expense",
  "category": "string",
  "amount": "decimal",
  "description": "string",
  "transaction_date": "date"
}
```

#### PUT /api/finance/:id
- **Description**: Update transaction
- **Auth**: Admin only

#### DELETE /api/finance/:id
- **Description**: Delete transaction
- **Auth**: Admin only

#### GET /api/finance/stats
- **Description**: Get financial statistics
- **Auth**: Admin only
- **Response**:
```json
{
  "total_revenue": "decimal",
  "total_expenses": "decimal",
  "net_profit": "decimal",
  "monthly_trends": [...]
}
```

### 5. Certificates API

#### GET /api/certificates
- **Description**: List all certificates
- **Auth**: Admin, or own certificates
- **Query Params**: `event_id`, `user_id`, `status`

#### POST /api/certificates/generate
- **Description**: Generate certificates for event
- **Auth**: Admin only
- **Body**:
```json
{
  "event_id": "integer",
  "user_ids": ["array of integers"]
}
```

#### GET /api/certificates/:id/download
- **Description**: Download certificate PDF
- **Auth**: Admin, or own certificate

#### POST /api/certificates/:id/email
- **Description**: Email certificate to user
- **Auth**: Admin only

#### PUT /api/certificates/:id/approve
- **Description**: Approve certificate
- **Auth**: Admin only

### 6. Announcements API

#### GET /api/announcements
- **Description**: List all announcements
- **Auth**: Any authenticated user
- **Query Params**: `priority`, `target_audience`

#### POST /api/announcements
- **Description**: Create announcement
- **Auth**: Admin only
- **Body**:
```json
{
  "title": "string",
  "content": "string",
  "priority": "low|medium|high|urgent",
  "target_audience": "all|coordinators|volunteers|participants"
}
```

#### PUT /api/announcements/:id
- **Description**: Update announcement
- **Auth**: Admin only

#### DELETE /api/announcements/:id
- **Description**: Delete announcement
- **Auth**: Admin only

### 7. Analytics API

#### GET /api/analytics/events
- **Description**: Event analytics data
- **Auth**: Admin only
- **Response**:
```json
{
  "by_category": {...},
  "monthly_trends": [...],
  "participation_rates": [...]
}
```

#### GET /api/analytics/users
- **Description**: User analytics data
- **Auth**: Admin only

#### GET /api/analytics/attendance
- **Description**: Attendance analytics data
- **Auth**: Admin only

#### GET /api/analytics/finance
- **Description**: Financial analytics data
- **Auth**: Admin only

## Frontend Design

### Component Structure

#### 1. Event Management Page
- **Search Bar**: Real-time search
- **Filter Dropdowns**: Category, Status
- **Create Button**: Opens modal form
- **Events Table**: 
  - Columns: Name, Category, Date, Coordinator, Status, Actions
  - Actions: View (eye icon), Edit (pencil icon), Approve (check icon), Reject (X icon)
- **Pagination**: Bottom of table

#### 2. User Management Page
- **Search Bar**: Search by name/email
- **Filter Dropdowns**: Role, Status
- **Add User Button**: Opens modal form
- **Users Table**:
  - Columns: Name, Email, Role, Status, Joined, Actions
  - Actions: View, Edit, Deactivate
- **Pagination**: Bottom of table

#### 3. Attendance Management Page
- **Event Selector**: Dropdown to select event
- **Export Button**: Export to CSV/Excel
- **Attendance Table**:
  - Columns: Participant, Event, Date, Status, Check-in Time, Actions
  - Actions: View details
- **Mark Attendance**: Quick action buttons

#### 4. Finance Management Page
- **Stats Cards**: Revenue, Expenses, Profit (with trends)
- **Add Transaction Button**: Opens modal form
- **Transactions Table**:
  - Columns: Date, Event, Type, Category, Amount, Status, Actions
  - Actions: View, Edit, Delete
- **Filters**: Type, Date range, Event

#### 5. Certificate Management Page
- **Search Bar**: Search certificates
- **Generate Button**: Bulk generate for event
- **Certificates Table**:
  - Columns: ID, Participant, Event, Issue Date, Status, Actions
  - Actions: Download, View, Email, Approve
- **Filters**: Event, Status

#### 6. Announcements Page
- **Create Button**: Opens form
- **Announcements List**: Card-based layout
  - Each card: Title, Content, Date, Author, Priority icon
  - Actions: Edit, Delete
- **Filters**: Priority, Target audience

#### 7. Analytics Page
- **Charts Section**:
  - Events by Category (Doughnut)
  - Monthly Trends (Line)
  - User Growth (Bar)
  - Attendance Rate (Pie)
  - Financial Overview (Mixed)
- **Date Range Selector**: Filter analytics by date

### Modal Forms

#### Event Form
- Fields: Name, Description, Category, Start Date, End Date, Venue, Max Participants
- Validation: Required fields, date validation, number validation

#### User Form
- Fields: Username, Email, First Name, Last Name, Password, Role
- Validation: Email format, password strength, unique username/email

#### Transaction Form
- Fields: Event, Type, Category, Amount, Description, Date
- Validation: Required fields, amount > 0

#### Announcement Form
- Fields: Title, Content, Priority, Target Audience
- Validation: Required fields, content length

## Security Implementation

### Authentication Flow
1. User logs in -> JWT token generated
2. Token stored in localStorage
3. All API requests include token in Authorization header
4. Backend validates token and checks permissions

### Role-Based Access Control
```python
def require_role(*roles):
    def decorator(f):
        @wraps(f)
        @jwt_required()
        def decorated_function(*args, **kwargs):
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            if user.role not in roles:
                return jsonify({'error': 'Insufficient permissions'}), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator
```

### Input Validation
- Use marshmallow schemas for all API inputs
- Sanitize HTML content
- Validate file uploads (type, size)
- Prevent SQL injection with SQLAlchemy ORM

## Error Handling

### API Error Responses
```json
{
  "error": "Error message",
  "details": "Detailed error information",
  "code": "ERROR_CODE"
}
```

### Frontend Error Handling
- Display user-friendly error messages
- Log errors to console for debugging
- Retry failed requests (with exponential backoff)
- Show loading states during API calls

## Performance Optimization

### Backend
- Database indexing on frequently queried fields
- Pagination for large datasets
- Caching for analytics data
- Query optimization with SQLAlchemy

### Frontend
- Lazy loading for tables
- Debounce search inputs
- Cache API responses
- Minimize DOM manipulations

## Testing Strategy

### Backend Tests
- Unit tests for each API endpoint
- Integration tests for database operations
- Authentication/authorization tests
- Input validation tests

### Frontend Tests
- Form validation tests
- API integration tests
- User interaction tests
- Error handling tests

## Deployment Considerations

### Environment Variables
- SECRET_KEY
- JWT_SECRET_KEY
- DATABASE_URL
- MAIL_SERVER, MAIL_PORT, MAIL_USERNAME, MAIL_PASSWORD
- UPLOAD_FOLDER
- MAX_CONTENT_LENGTH

### Database Migrations
- Use Alembic for schema migrations
- Version control for database changes
- Rollback strategy

### File Storage
- Local storage for development
- Cloud storage (S3, Azure Blob) for production
- CDN for static assets

## Future Enhancements

1. Real-time notifications (WebSockets)
2. Email notifications for events
3. SMS notifications
4. Mobile app
5. Advanced analytics with ML
6. Integration with calendar apps
7. QR code for attendance
8. Payment gateway integration
9. Social media integration
10. Multi-language support
