# API Usage Guide

Complete guide for using the RFI Tracking API.

## Quick Start

1. **Register a user**
2. **Login to get token**
3. **Create a project**
4. **Create RFIs**
5. **Manage responses and attachments**

## Authentication

All endpoints except `/auth/register` and `/auth/login` require authentication using JWT Bearer tokens.

### Include token in requests:
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Complete Workflow Example

### 1. Register Users

#### Register Admin User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@company.com",
    "password": "Admin123!@#",
    "full_name": "Project Admin",
    "role": "admin"
  }'
```

#### Register Contractor
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "contractor@company.com",
    "password": "Contractor123!",
    "full_name": "John Smith",
    "role": "contractor"
  }'
```

#### Register Engineer
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "engineer@company.com",
    "password": "Engineer123!",
    "full_name": "Jane Doe",
    "role": "engineer"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "contractor@company.com",
    "password": "Contractor123!"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Save this token for subsequent requests!**

### 3. Create a Project

```bash
curl -X POST http://localhost:8000/api/v1/projects/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Downtown Office Tower",
    "project_number": "DOT-2024-001",
    "description": "New 15-story office building with retail ground floor",
    "location": "456 Business Ave, Metro City, ST 12345",
    "start_date": "2024-01-15",
    "end_date": "2025-06-30"
  }'
```

### 4. Get List of Users (for assigning RFIs)

```bash
curl -X GET http://localhost:8000/api/v1/users/minimal \
  -H "Authorization: Bearer YOUR_TOKEN"
```

This returns minimal user info for dropdowns.

### 5. Create an RFI

```bash
curl -X POST http://localhost:8000/api/v1/rfis/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "project_id": 1,
    "subject": "Structural beam size clarification",
    "question": "Drawing S-101 sheet 3 indicates W12x26 beam for grid line A between columns 3-4, but structural schedule on sheet S-001 specifies W14x30. Please clarify which beam size is correct for construction.",
    "specification_section": "05-12-00 Structural Steel Framing",
    "drawing_reference": "S-101 Sheet 3, S-001",
    "assigned_to": 3,
    "priority": "high",
    "due_date": "2024-02-15",
    "cost_impact": true,
    "schedule_impact": false
  }'
```

**Response includes auto-generated RFI number:**
```json
{
  "id": 1,
  "rfi_number": "DOT-2024-001-RFI-001",
  "subject": "Structural beam size clarification",
  "status": "open",
  ...
}
```

### 6. List All RFIs

```bash
# Get all RFIs
curl -X GET http://localhost:8000/api/v1/rfis/ \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filter by project
curl -X GET "http://localhost:8000/api/v1/rfis/?project_id=1" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Filter by status
curl -X GET "http://localhost:8000/api/v1/rfis/?status=open" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Search
curl -X GET "http://localhost:8000/api/v1/rfis/?search=beam" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Multiple filters
curl -X GET "http://localhost:8000/api/v1/rfis/?project_id=1&status=open&priority=high" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 7. Get My Assigned RFIs

```bash
curl -X GET http://localhost:8000/api/v1/rfis/my-rfis \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 8. Get RFI Details

```bash
curl -X GET http://localhost:8000/api/v1/rfis/1 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 9. Add Response to RFI

```bash
curl -X POST http://localhost:8000/api/v1/rfis/1/responses \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "response_text": "Per structural calculations and latest revisions, use W14x30 beam as specified in schedule. Drawing S-101 will be revised in next submittal.",
    "is_official_response": true
  }'
```

### 10. Update RFI Status

```bash
curl -X PUT http://localhost:8000/api/v1/rfis/1 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "closed"
  }'
```

### 11. Upload Attachment

```bash
curl -X POST http://localhost:8000/api/v1/rfis/1/attachments \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@/path/to/document.pdf"
```

### 12. List Attachments

```bash
curl -X GET http://localhost:8000/api/v1/rfis/1/attachments \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 13. Download Attachment

```bash
curl -X GET http://localhost:8000/api/v1/rfis/attachments/1/download \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -o downloaded_file.pdf
```

### 14. Get RFI Metrics

```bash
# All projects
curl -X GET http://localhost:8000/api/v1/rfis/metrics \
  -H "Authorization: Bearer YOUR_TOKEN"

# Specific project
curl -X GET "http://localhost:8000/api/v1/rfis/metrics?project_id=1" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Response:**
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

## Advanced Filtering Examples

### Filter RFIs by Multiple Criteria

```bash
curl -X GET "http://localhost:8000/api/v1/rfis/?project_id=1&status=open&priority=high&assigned_to=3" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Search RFIs

```bash
curl -X GET "http://localhost:8000/api/v1/rfis/?search=structural" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Pagination

```bash
# Get first 20 RFIs
curl -X GET "http://localhost:8000/api/v1/rfis/?limit=20&skip=0" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get next 20 RFIs
curl -X GET "http://localhost:8000/api/v1/rfis/?limit=20&skip=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## User Management (Admin Only)

### List All Users

```bash
curl -X GET http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

### Update User

```bash
curl -X PUT http://localhost:8000/api/v1/users/2 \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "role": "project_manager",
    "is_active": true
  }'
```

### Delete User

```bash
curl -X DELETE http://localhost:8000/api/v1/users/2 \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

## Project Management

### List Projects

```bash
# All projects
curl -X GET http://localhost:8000/api/v1/projects/ \
  -H "Authorization: Bearer YOUR_TOKEN"

# Active projects only
curl -X GET "http://localhost:8000/api/v1/projects/?is_active=true" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Update Project

```bash
curl -X PUT http://localhost:8000/api/v1/projects/1 \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Updated Project Name",
    "end_date": "2025-12-31"
  }'
```

### Delete Project

```bash
curl -X DELETE http://localhost:8000/api/v1/projects/1 \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**⚠️ Warning: This will cascade delete all RFIs in the project!**

## Error Handling

All errors return JSON with a `detail` field:

```json
{
  "detail": "Error message here"
}
```

### Common HTTP Status Codes

- `200 OK` - Success
- `201 Created` - Resource created
- `204 No Content` - Success with no response body
- `400 Bad Request` - Invalid input
- `401 Unauthorized` - Invalid or missing token
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `500 Internal Server Error` - Server error

## Rate Limits

Consider implementing rate limiting in production. Current implementation has no rate limits.

## Best Practices

1. **Always use HTTPS in production**
2. **Store tokens securely** - never commit to version control
3. **Refresh tokens** - tokens expire after 30 minutes (configurable)
4. **Handle errors gracefully** - always check status codes
5. **Use appropriate HTTP methods**:
   - GET for reading
   - POST for creating
   - PUT for updating
   - DELETE for deleting
6. **Validate inputs** - API validates but client-side validation improves UX
7. **Use pagination** for large datasets
8. **Filter on server** - don't fetch all data and filter client-side

## Postman Collection

Import this into Postman for easy testing:

### Environment Variables
```json
{
  "base_url": "http://localhost:8000",
  "token": "",
  "project_id": "",
  "rfi_id": ""
}
```

### Collection Structure
- **Authentication**
  - Register
  - Login
  - Get Current User
- **Projects**
  - Create Project
  - List Projects
  - Get Project
  - Update Project
  - Delete Project
- **RFIs**
  - Create RFI
  - List RFIs
  - Get RFI
  - Update RFI
  - Delete RFI
  - Add Response
  - Get Metrics
  - Get My RFIs
- **Attachments**
  - Upload Attachment
  - List Attachments
  - Download Attachment
  - Delete Attachment
- **Users**
  - List Users
  - Get User
  - Update User
  - Delete User

## Python Client Example

```python
import requests

class RFIClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None
    
    def login(self, email, password):
        response = requests.post(
            f"{self.base_url}/api/v1/auth/login",
            json={"email": email, "password": password}
        )
        response.raise_for_status()
        self.token = response.json()["access_token"]
        return self.token
    
    def _headers(self):
        return {"Authorization": f"Bearer {self.token}"}
    
    def create_project(self, name, project_number, **kwargs):
        response = requests.post(
            f"{self.base_url}/api/v1/projects/",
            headers=self._headers(),
            json={"name": name, "project_number": project_number, **kwargs}
        )
        response.raise_for_status()
        return response.json()
    
    def create_rfi(self, project_id, subject, question, **kwargs):
        response = requests.post(
            f"{self.base_url}/api/v1/rfis/",
            headers=self._headers(),
            json={
                "project_id": project_id,
                "subject": subject,
                "question": question,
                **kwargs
            }
        )
        response.raise_for_status()
        return response.json()
    
    def list_rfis(self, **filters):
        response = requests.get(
            f"{self.base_url}/api/v1/rfis/",
            headers=self._headers(),
            params=filters
        )
        response.raise_for_status()
        return response.json()

# Usage
client = RFIClient()
client.login("user@example.com", "password123")
project = client.create_project("My Project", "PRJ-001")
rfi = client.create_rfi(
    project["id"],
    "Test RFI",
    "This is a test question"
)
rfis = client.list_rfis(project_id=project["id"])
```

## JavaScript/TypeScript Client Example

```typescript
class RFIClient {
  private baseUrl: string;
  private token: string | null = null;

  constructor(baseUrl: string = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }

  async login(email: string, password: string): Promise<string> {
    const response = await fetch(`${this.baseUrl}/api/v1/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    const data = await response.json();
    this.token = data.access_token;
    return this.token;
  }

  private headers(): HeadersInit {
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${this.token}`
    };
  }

  async createRFI(projectId: number, subject: string, question: string) {
    const response = await fetch(`${this.baseUrl}/api/v1/rfis/`, {
      method: 'POST',
      headers: this.headers(),
      body: JSON.stringify({ project_id: projectId, subject, question })
    });
    return response.json();
  }

  async listRFIs(filters?: Record<string, any>) {
    const params = new URLSearchParams(filters);
    const response = await fetch(
      `${this.baseUrl}/api/v1/rfis/?${params}`,
      { headers: this.headers() }
    );
    return response.json();
  }
}

// Usage
const client = new RFIClient();
await client.login('user@example.com', 'password123');
const rfi = await client.createRFI(1, 'Test', 'Question');
```

## WebSocket Support (Future)

Currently not implemented, but roadmap includes real-time updates via WebSockets.

## Support

For issues or questions:
- GitHub Issues: [repository-url]/issues
- Email: support@example.com
- Documentation: http://localhost:8000/api/v1/docs
