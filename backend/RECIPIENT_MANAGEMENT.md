# Email Recipient Management System

## Overview

The Email Recipient Management System provides a centralized way to manage email recipients and organize them into groups for the ARDS (Automated Report Distribution System). This system allows administrators to maintain a directory of email recipients and create reusable groups that can be referenced in task email configurations.

## Features

### 1. Recipient Management
- Create, read, update, and delete individual email recipients
- Store recipient information: name, department, email address
- Activate/deactivate recipients without deletion
- Email address uniqueness validation
- Multi-dimensional search and filtering

### 2. Recipient Group Management
- Organize recipients into logical groups
- Create reusable groups for different distribution lists
- Add/remove members in batch operations
- Group activation/deactivation
- Automatic duplicate handling

### 3. Task Integration
- Reference recipient groups in task email configurations
- Separate groups for primary recipients and CC recipients
- Backward compatible with comma-separated email strings
- Mix and match groups with individual emails

## Database Schema

### EmailRecipient Table

```sql
CREATE TABLE email_recipients (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    department VARCHAR(100),
    email VARCHAR(255) UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    created_by INTEGER,
    updated_by INTEGER,
    created_at TIMESTAMP DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP DEFAULT NOW() NOT NULL
);

CREATE INDEX idx_email_recipients_email ON email_recipients(email);
CREATE INDEX idx_email_recipients_name ON email_recipients(name);
```

### EmailRecipientGroup Table

```sql
CREATE TABLE email_recipient_groups (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE NOT NULL,
    created_by INTEGER,
    updated_by INTEGER,
    created_at TIMESTAMP DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMP DEFAULT NOW() NOT NULL
);

CREATE INDEX idx_email_recipient_groups_name ON email_recipient_groups(name);
```

### Recipient Group Members Association Table

```sql
CREATE TABLE recipient_group_members (
    recipient_id INTEGER REFERENCES email_recipients(id) ON DELETE CASCADE,
    group_id INTEGER REFERENCES email_recipient_groups(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (recipient_id, group_id)
);
```

### TaskEmailConfig Integration

```sql
ALTER TABLE task_email_configs
ADD COLUMN recipient_group_id INTEGER REFERENCES email_recipient_groups(id),
ADD COLUMN cc_group_id INTEGER REFERENCES email_recipient_groups(id);
```

## API Endpoints

### Recipients API

#### List Recipients
```http
GET /api/v1/recipients?skip=0&limit=20&status=active&department=IT&search=john
```

**Query Parameters:**
- `skip` (int): Number of records to skip (default: 0)
- `limit` (int): Maximum records to return (default: 20, max: 100)
- `status` (string): Filter by status ("active" or "inactive")
- `department` (string): Filter by department name
- `search` (string): Search by name or email

**Response:**
```json
{
  "items": [
    {
      "id": 1,
      "name": "John Doe",
      "department": "IT",
      "email": "john.doe@example.com",
      "is_active": true,
      "created_at": "2025-01-01T00:00:00",
      "updated_at": "2025-01-01T00:00:00",
      "created_by": 1,
      "updated_by": 1
    }
  ],
  "total": 100,
  "skip": 0,
  "limit": 20
}
```

#### Get Recipient
```http
GET /api/v1/recipients/{id}
```

#### Create Recipient
```http
POST /api/v1/recipients
Content-Type: application/json

{
  "name": "John Doe",
  "department": "IT",
  "email": "john.doe@example.com",
  "is_active": true
}
```

**Validation:**
- Name: Required, 1-100 characters
- Email: Required, valid email format, unique
- Department: Optional, max 100 characters
- Is Active: Boolean, default true

#### Update Recipient
```http
PUT /api/v1/recipients/{id}
Content-Type: application/json

{
  "name": "John Smith",
  "department": "Engineering"
}
```

#### Delete Recipient
```http
DELETE /api/v1/recipients/{id}
```

**Note:** This will remove the recipient from all groups (cascade delete).

#### List Departments
```http
GET /api/v1/recipients/departments/list
```

**Response:**
```json
{
  "departments": ["IT", "Engineering", "HR", "Finance"]
}
```

### Recipient Groups API

#### List Groups
```http
GET /api/v1/recipient-groups?skip=0&limit=20&status=active&search=team
```

**Response includes full member details:**
```json
{
  "items": [
    {
      "id": 1,
      "name": "IT Team",
      "description": "All IT department staff",
      "is_active": true,
      "created_at": "2025-01-01T00:00:00",
      "updated_at": "2025-01-01T00:00:00",
      "created_by": 1,
      "updated_by": 1,
      "recipients": [
        {
          "id": 1,
          "name": "John Doe",
          "department": "IT",
          "email": "john.doe@example.com",
          "is_active": true,
          "created_at": "2025-01-01T00:00:00",
          "updated_at": "2025-01-01T00:00:00"
        }
      ]
    }
  ],
  "total": 10,
  "skip": 0,
  "limit": 20
}
```

#### Get Group
```http
GET /api/v1/recipient-groups/{id}
```

#### Create Group
```http
POST /api/v1/recipient-groups
Content-Type: application/json

{
  "name": "IT Team",
  "description": "All IT department staff",
  "is_active": true,
  "recipient_ids": [1, 2, 3]
}
```

**Validation:**
- Name: Required, 1-100 characters, unique
- Description: Optional
- Is Active: Boolean, default true
- Recipient IDs: Optional, array of valid recipient IDs

#### Update Group
```http
PUT /api/v1/recipient-groups/{id}
Content-Type: application/json

{
  "name": "Engineering Team",
  "description": "Updated description"
}
```

#### Delete Group
```http
DELETE /api/v1/recipient-groups/{id}
```

**Note:** This will not delete the recipients, only the group and memberships.

#### Add Members to Group
```http
POST /api/v1/recipient-groups/{id}/members
Content-Type: application/json

{
  "recipient_ids": [4, 5, 6]
}
```

**Response:**
```json
{
  "group_id": 1,
  "added_count": 3,
  "current_member_count": 6,
  "message": "Successfully added 3 member(s) to the group"
}
```

**Features:**
- Automatically skips duplicates
- Returns actual number of members added
- Validates all recipient IDs exist

#### Remove Members from Group
```http
DELETE /api/v1/recipient-groups/{id}/members
Content-Type: application/json

{
  "recipient_ids": [4, 5]
}
```

**Response:**
```json
{
  "group_id": 1,
  "removed_count": 2,
  "current_member_count": 4,
  "message": "Successfully removed 2 member(s) from the group"
}
```

## Usage in Task Email Configuration

### Option 1: Use Groups
```json
{
  "task_id": 1,
  "subject_template": "Daily Report - {date}",
  "body_template": "Please find attached the daily report.",
  "recipient_group_id": 1,
  "cc_group_id": 2,
  "recipients": "",
  "cc_recipients": "",
  "send_on_success": true,
  "send_on_failure": true,
  "is_enabled": true
}
```

### Option 2: Mix Groups and Individual Emails
```json
{
  "task_id": 1,
  "subject_template": "Daily Report - {date}",
  "recipient_group_id": 1,
  "recipients": "additional@example.com,another@example.com",
  "cc_group_id": null,
  "cc_recipients": "manager@example.com",
  "send_on_success": true,
  "send_on_failure": true,
  "is_enabled": true
}
```

### Email Resolution Logic (Implementation Required)

When sending emails, the system should combine:
1. Recipients from `recipient_group_id` (if set)
2. Recipients from `recipients` field (comma-separated)
3. CC recipients from `cc_group_id` (if set)
4. CC recipients from `cc_recipients` field (comma-separated)

All email addresses should be deduplicated before sending.

## Security Features

### 1. Input Validation
- **Email Validation**: Uses Pydantic `EmailStr` type for automatic email format validation
- **Length Limits**: All string fields have maximum length constraints
- **Required Fields**: Name and email are required for recipients; name is required for groups
- **Unique Constraints**: Email addresses and group names must be unique
- **ID Validation**: Member IDs are validated and deduplicated

### 2. Data Integrity
- **Foreign Key Constraints**: Ensures referential integrity
- **Cascade Deletes**: Automatically cleans up memberships when recipients or groups are deleted
- **Transaction Consistency**: All operations are wrapped in database transactions
- **Unique Indexes**: Enforced at database level for email and group name

### 3. Access Control
- **Authentication Required**: All endpoints require valid JWT token
- **User Tracking**: Records which user created/updated each record
- **Future-Ready**: Structure supports adding role-based permissions

### 4. Data Protection
- **No Sensitive Data Exposure**: Email addresses are validated and stored securely
- **Backend Validation**: All validation happens server-side
- **SQL Injection Prevention**: SQLAlchemy ORM prevents SQL injection
- **XSS Protection**: No user input is rendered as HTML without sanitization

## Performance Optimizations

### 1. Database Queries
- **Eager Loading**: Uses `selectinload()` to prevent N+1 queries when fetching groups with members
- **Indexes**: Email and name fields are indexed for fast searches
- **Pagination**: All list endpoints support pagination to limit result sets
- **Count Optimization**: Uses subqueries for efficient total counting

### 2. Query Patterns
```python
# Good: Eager load relationships
query = select(EmailRecipientGroup).options(
    selectinload(EmailRecipientGroup.recipients)
)

# Bad: Would cause N+1 queries
groups = await db.execute(select(EmailRecipientGroup))
for group in groups:
    recipients = group.recipients  # Separate query per group
```

### 3. Bulk Operations
- Member additions and removals support batch processing
- Single database transaction for multiple members
- Efficient duplicate checking

## Error Handling

### Common Errors

#### 400 Bad Request
- Email already exists
- Group name already exists
- Invalid recipient IDs
- Email format validation failed

```json
{
  "detail": "Email address already exists"
}
```

#### 404 Not Found
- Recipient not found
- Group not found

```json
{
  "detail": "Email recipient not found"
}
```

#### 422 Validation Error
- Invalid input format
- Missing required fields
- Type mismatch

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    }
  ]
}
```

## Code Examples

### Python Client Example

```python
import httpx

async def create_recipient(api_url: str, token: str):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{api_url}/api/v1/recipients",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": "Jane Smith",
                "department": "Engineering",
                "email": "jane.smith@example.com",
                "is_active": true
            }
        )
        return response.json()

async def create_group_with_members(api_url: str, token: str):
    async with httpx.AsyncClient() as client:
        # Create group
        group_response = await client.post(
            f"{api_url}/api/v1/recipient-groups",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "name": "Engineering Team",
                "description": "All engineers",
                "is_active": true,
                "recipient_ids": [1, 2, 3]
            }
        )
        group = group_response.json()

        # Add more members
        add_response = await client.post(
            f"{api_url}/api/v1/recipient-groups/{group['id']}/members",
            headers={"Authorization": f"Bearer {token}"},
            json={"recipient_ids": [4, 5]}
        )
        return add_response.json()
```

### JavaScript Client Example

```javascript
async function createRecipient(apiUrl, token) {
  const response = await fetch(`${apiUrl}/api/v1/recipients`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      name: 'Jane Smith',
      department: 'Engineering',
      email: 'jane.smith@example.com',
      is_active: true
    })
  });
  return response.json();
}

async function listRecipients(apiUrl, token, filters = {}) {
  const params = new URLSearchParams(filters);
  const response = await fetch(
    `${apiUrl}/api/v1/recipients?${params}`,
    {
      headers: { 'Authorization': `Bearer ${token}` }
    }
  );
  return response.json();
}
```

## Testing

### Unit Tests (To Be Implemented)

```python
import pytest
from app.models.recipient import EmailRecipient, EmailRecipientGroup

@pytest.mark.asyncio
async def test_create_recipient(db_session):
    recipient = EmailRecipient(
        name="Test User",
        email="test@example.com",
        department="IT"
    )
    db_session.add(recipient)
    await db_session.commit()

    assert recipient.id is not None
    assert recipient.email == "test@example.com"

@pytest.mark.asyncio
async def test_email_uniqueness(db_session):
    # First recipient
    recipient1 = EmailRecipient(
        name="User 1",
        email="duplicate@example.com"
    )
    db_session.add(recipient1)
    await db_session.commit()

    # Second recipient with same email should fail
    recipient2 = EmailRecipient(
        name="User 2",
        email="duplicate@example.com"
    )
    db_session.add(recipient2)

    with pytest.raises(IntegrityError):
        await db_session.commit()
```

### Integration Tests

```python
@pytest.mark.asyncio
async def test_recipient_api_flow(client, auth_token):
    # Create recipient
    response = await client.post(
        "/api/v1/recipients",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={
            "name": "Test User",
            "email": "test@example.com",
            "department": "IT"
        }
    )
    assert response.status_code == 201
    recipient = response.json()

    # Update recipient
    response = await client.put(
        f"/api/v1/recipients/{recipient['id']}",
        headers={"Authorization": f"Bearer {auth_token}"},
        json={"department": "Engineering"}
    )
    assert response.status_code == 200

    # Delete recipient
    response = await client.delete(
        f"/api/v1/recipients/{recipient['id']}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 204
```

## Migration Guide

### Adding to Existing System

1. **Run Database Migration**
```bash
cd backend
alembic revision --autogenerate -m "Add recipient management tables"
alembic upgrade head
```

2. **Verify Tables Created**
```sql
\dt email_recipients
\dt email_recipient_groups
\dt recipient_group_members
\d task_email_configs  -- Check for new foreign keys
```

3. **Test API Endpoints**
```bash
# Check API documentation
curl http://localhost:8001/docs

# Test recipient creation (with auth token)
curl -X POST http://localhost:8001/api/v1/recipients \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "department": "IT"
  }'
```

## Future Enhancements

### Planned Features
1. **Import/Export**: Bulk import recipients from CSV/Excel files
2. **Templates**: Predefined recipient group templates
3. **Nested Groups**: Support for group hierarchies
4. **Email Verification**: Send verification emails to new recipients
5. **Activity History**: Track changes to recipients and groups
6. **Advanced Search**: Full-text search across all fields
7. **Duplicate Detection**: Fuzzy matching for similar names/emails
8. **Group Statistics**: Usage analytics for groups

### API Extensions
1. **Batch Operations**: Create/update multiple recipients in one request
2. **Group Sync**: Sync with external directory services (LDAP/AD)
3. **Webhooks**: Notify external systems of recipient changes
4. **Rate Limiting**: Prevent abuse of API endpoints

## Troubleshooting

### Common Issues

#### Issue: "Email address already exists"
**Cause**: Attempting to create/update a recipient with a duplicate email
**Solution**: Search for existing recipient and update instead

#### Issue: "One or more recipient IDs are invalid"
**Cause**: Trying to add non-existent recipients to a group
**Solution**: Verify recipient IDs exist before adding to group

#### Issue: Slow group listing
**Cause**: Large number of recipients per group
**Solution**: Pagination is automatic; increase `limit` if needed, or consider caching

#### Issue: Foreign key constraint violation
**Cause**: Referencing deleted recipient/group
**Solution**: Check cascade delete is properly configured

## Best Practices

### 1. Group Organization
- Create groups by department, project, or function
- Use descriptive names (e.g., "Finance Team - Monthly Reports")
- Keep groups focused and specific
- Regularly audit and clean up inactive groups

### 2. Recipient Management
- Deactivate instead of deleting when possible
- Keep department information up to date
- Use consistent email format (e.g., firstname.lastname@domain.com)
- Regular cleanup of inactive recipients

### 3. API Usage
- Use pagination for large result sets
- Implement proper error handling
- Cache frequently accessed data
- Use bulk operations when available

### 4. Security
- Always validate user permissions before operations
- Log all create/update/delete operations
- Regularly audit recipient access
- Implement rate limiting for public APIs

## Support

For issues or questions:
- Check API documentation at `/docs`
- Review error messages in application logs
- Consult the main ARDS documentation
- Contact system administrator

## Version History

- **v1.0** (2025-12-07): Initial implementation
  - Basic CRUD for recipients and groups
  - Member management
  - Task integration
  - Email validation
  - Department filtering
