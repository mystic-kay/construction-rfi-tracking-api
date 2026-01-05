# Construction RFI Tracking API

A production-ready FastAPI application for managing construction Requests for Information (RFIs) with comprehensive features including authentication, file attachments, email notifications, and real-time metrics.

## Features

### Core Functionality
- ✅ **RFI Management**: Create, read, update, and delete RFIs
- ✅ **Project Management**: Organize RFIs by construction projects
- ✅ **User Management**: Role-based access control (Admin, Project Manager, Contractor, Engineer)
- ✅ **Response Threading**: Multiple responses and discussions on each RFI
- ✅ **File Attachments**: Upload and download documents, drawings, and images
- ✅ **Status Tracking**: Open → Pending → Closed workflow
- ✅ **Priority Management**: Low, Normal, High, Urgent priorities
- ✅ **Search & Filtering**: Advanced filtering by project, status, assignee, date range
- ✅ **Metrics Dashboard**: Real-time statistics and response time analytics

### Security Features
- 🔐 JWT-based authentication
- 🔐 Password hashing with bcrypt
- 🔐 Role-based authorization
- 🔐 File type validation and size limits
- 🔐 CORS configuration

### Notifications
- 📧 Email notifications for RFI creation
- 📧 Email notifications for responses
- 📧 Email notifications for status changes

### Technical Features
- 📚 Auto-generated OpenAPI documentation
- 🐳 Docker and Docker Compose support
- 🔄 Database migrations with Alembic
- ✅ Input validation with Pydantic
- 🎯 RESTful API design
- 📊 PostgreSQL database with proper indexing

## Tech Stack

- **Framework**: FastAPI 0.109.0
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT tokens with python-jose
- **Password Hashing**: bcrypt
- **Email**: aiosmtplib with Jinja2 templates
- **Migrations**: Alembic
- **Testing**: pytest
- **Documentation**: OpenAPI/Swagger

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- pip or poetry

### Option 1: Docker (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd rfi-tracking-api
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Update `.env` with your configuration (especially SECRET_KEY and email settings)

4. Start with Docker Compose:
```bash
docker-compose up -d
```

5. Run migrations:
```bash
docker-compose exec api alembic upgrade head
```

The API will be available at `http://localhost:8000`

### Option 2: Local Development

1. Clone the repository:
```bash
git clone <repository-url>
cd rfi-tracking-api
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up PostgreSQL database:
```bash
createdb rfi_tracking_db
```

5. Copy and configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
```

6. Run migrations:
```bash
alembic upgrade head
```

7. Start the server:
```bash
uvicorn app.main:app --reload
```

## Configuration

### Environment Variables

Edit `.env` file with your settings:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/rfi_tracking_db

# Security - CHANGE THIS IN PRODUCTION
SECRET_KEY=your-super-secret-key-min-32-chars

# Email (for notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=your-email@gmail.com
```

### Generate Secret Key

```python
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token
- `GET /api/v1/auth/me` - Get current user info

### Users
- `GET /api/v1/users/` - List all users
- `GET /api/v1/users/minimal` - Get minimal user list (for dropdowns)
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user (admin only)
- `DELETE /api/v1/users/{user_id}` - Delete user (admin only)

### Projects
- `POST /api/v1/projects/` - Create project
- `GET /api/v1/projects/` - List projects
- `GET /api/v1/projects/minimal` - Get minimal project list
- `GET /api/v1/projects/{project_id}` - Get project by ID
- `PUT /api/v1/projects/{project_id}` - Update project
- `DELETE /api/v1/projects/{project_id}` - Delete project

### RFIs
- `POST /api/v1/rfis/` - Create RFI
- `GET /api/v1/rfis/` - List RFIs (with filters)
- `GET /api/v1/rfis/my-rfis` - Get RFIs assigned to current user
- `GET /api/v1/rfis/metrics` - Get RFI metrics and statistics
- `GET /api/v1/rfis/{rfi_id}` - Get RFI by ID
- `PUT /api/v1/rfis/{rfi_id}` - Update RFI
- `DELETE /api/v1/rfis/{rfi_id}` - Delete RFI

### RFI Responses
- `POST /api/v1/rfis/{rfi_id}/responses` - Add response to RFI
- `GET /api/v1/rfis/{rfi_id}/responses` - Get all responses for RFI

### Attachments
- `POST /api/v1/rfis/{rfi_id}/attachments` - Upload attachment
- `GET /api/v1/rfis/{rfi_id}/attachments` - List attachments
- `GET /api/v1/rfis/attachments/{attachment_id}/download` - Download attachment
- `DELETE /api/v1/rfis/attachments/{attachment_id}` - Delete attachment

## Usage Examples

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123",
    "full_name": "John Doe",
    "role": "contractor"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Create a Project

```bash
curl -X POST "http://localhost:8000/api/v1/projects/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Downtown Office Building",
    "project_number": "PRJ-2024-001",
    "description": "New 10-story office building",
    "location": "123 Main St, City, State",
    "start_date": "2024-01-01",
    "end_date": "2024-12-31"
  }'
```

### 4. Create an RFI

```bash
curl -X POST "http://localhost:8000/api/v1/rfis/" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "subject": "Clarification on structural beam size",
    "question": "Drawing S-101 shows W12x26 beam, but schedule indicates W14x30. Which is correct?",
    "specification_section": "05-12-00",
    "drawing_reference": "S-101",
    "assigned_to": 2,
    "priority": "high",
    "due_date": "2024-02-15",
    "cost_impact": false,
    "schedule_impact": true
  }'
```

### 5. Get RFI Metrics

```bash
curl -X GET "http://localhost:8000/api/v1/rfis/metrics?project_id=1" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

Response:
```json
{
  "total_rfis": 25,
  "open_rfis": 8,
  "pending_rfis": 12,
  "closed_rfis": 5,
  "overdue_rfis": 3,
  "avg_response_time_days": 4.5
}
```

## Database Schema

### Users Table
- id, email, hashed_password, full_name, role, is_active, created_at, updated_at

### Projects Table
- id, name, project_number, description, location, start_date, end_date, created_by, is_active, created_at, updated_at

### RFIs Table
- id, rfi_number, project_id, subject, question, specification_section, drawing_reference
- created_by, assigned_to, status, priority, due_date
- response, responded_by, responded_at
- cost_impact, schedule_impact, created_at, updated_at

### RFI Responses Table
- id, rfi_id, user_id, response_text, is_official_response, created_at

### Attachments Table
- id, rfi_id, filename, original_filename, file_path, file_size, mime_type, uploaded_by, created_at

## Testing

Run tests with pytest:

```bash
pytest tests/ -v
```

Run with coverage:

```bash
pytest tests/ --cov=app --cov-report=html
```

## Database Migrations

### Create a new migration:

```bash
alembic revision --autogenerate -m "description of changes"
```

### Apply migrations:

```bash
alembic upgrade head
```

### Rollback migration:

```bash
alembic downgrade -1
```

## Production Deployment

### Security Checklist

- [ ] Change SECRET_KEY to a strong random value
- [ ] Set DEBUG=False
- [ ] Configure proper CORS origins
- [ ] Use environment variables for sensitive data
- [ ] Enable HTTPS/SSL
- [ ] Configure firewall rules
- [ ] Set up database backups
- [ ] Use strong PostgreSQL passwords
- [ ] Implement rate limiting (consider using nginx)
- [ ] Set up monitoring and logging

### Deployment Options

1. **Docker with Nginx reverse proxy**
2. **Kubernetes**
3. **AWS ECS/Fargate**
4. **Google Cloud Run**
5. **Azure Container Instances**
6. **Traditional VPS with systemd**

### Example systemd Service (VPS)

```ini
[Unit]
Description=RFI Tracking API
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/rfi-tracking-api
Environment="PATH=/var/www/rfi-tracking-api/venv/bin"
ExecStart=/var/www/rfi-tracking-api/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- Create an issue on GitHub
- Email: kennethkimken@gmail.com

## Roadmap

- [ ] WebSocket support for real-time updates
- [ ] PDF export of RFIs
- [ ] Bulk RFI operations
- [ ] Advanced reporting and analytics
- [ ] Mobile app integration
- [ ] Integration with Procore/Autodesk Construction Cloud
- [ ] Gantt chart view of RFIs
- [ ] Custom fields and workflows
- [ ] Multi-language support

## Changelog

### v1.0.0 (2024-01-04)
- Initial release
- Core RFI management features
- User authentication and authorization
- File attachment support
- Email notifications
- Metrics and reporting
