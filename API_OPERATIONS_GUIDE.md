# API Operations Guide - Data Flow & Results

**Backend**: FastAPI  
**Database**: SQLAlchemy ORM  
**Authentication**: JWT Token  
**Base URL**: `http://localhost:8000/api`

---

## Table of Contents

1. [User Login Operation](#user-login-operation)
2. [User Registration Operation](#user-registration-operation)
3. [User Management Operations](#user-management-operations)
4. [Role Management Operations](#role-management-operations)
5. [Organization Management Operations](#organization-management-operations)
6. [Asset Management Operations](#asset-management-operations)
7. [Asset Assignment Operation](#asset-assignment-operation)
8. [Data Flow Diagrams](#data-flow-diagrams)

---

## User Login Operation

### Overview
Authenticates user credentials and returns JWT access token for API requests.

### Operation Flow

```
User Input (Email/Password)
         ↓
Validate Input Format
         ↓
Query Database for User
         ↓
Verify Password Hash
         ↓
Generate JWT Token
         ↓
Return Response with Token
```

### Database Operations

**Step 1**: Query users table
```sql
SELECT * FROM users 
WHERE email = 'john.doe@example.com' 
AND is_removed = FALSE;
```

**Step 2**: Verify password against stored hash
```python
# In memory operation
user.password_hash = "$2b$12$..."  # Bcrypt hash
provided_password = "SecurePassword123!"
# Bcrypt comparison returns True/False
```

**Step 3**: Create JWT token
```python
Token Payload: {
  "sub": "john.doe@example.com",
  "role": "admin",
  "exp": 1710167400  # Expiration timestamp
}
Encoded: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### API Request

**Endpoint**: `POST /users/login`

```bash
curl -X POST "http://localhost:8000/api/users/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john.doe@example.com&password=SecurePassword123!"
```

### Request Data Structure
```
Form Data:
├── username: "john.doe@example.com"
└── password: "SecurePassword123!"
```

### Database State Before
```
users table:
| id   | email                  | password_hash            | is_removed |
|------|------------------------|--------------------------|------------|
| u1   | john.doe@example.com   | $2b$12$... (hashed)      | false      |
| u2   | jane.smith@example.com | $2b$12$... (hashed)      | false      |
```

### Processing Steps

**Step 1 - Validation** ✓
- Email exists in database
- Password hash matches

**Step 2 - Token Generation** ✓
- Algorithm: HS256 (HMAC SHA256)
- Secret key: Application config
- Expiration: 24 hours

**Step 3 - Response Construction** ✓
- Include token with "bearer" type
- Add status and message
- Include user email in data

### Response Data Structure

**Success (200 OK)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJqb2huLmRvZUBleGFtcGxlLmNvbSIsInJvbGUiOiJhZG1pbiIsImV4cCI6MTcxMDE2NzQwMH0.abc123XYZ...",
  "token_type": "bearer",
  "status": "success",
  "message": "Login successful",
  "data": {
    "user": {
      "email": "john.doe@example.com"
    }
  }
}
```

**Failure - Invalid Credentials (401)**:
```json
{
  "status": "error",
  "message": "Invalid credentials",
  "data": null
}
```

### Database State After
```
No changes - read-only operation
```

### Token Structure (Decoded)

**Header**:
```json
{
  "alg": "HS256",
  "typ": "JWT"
}
```

**Payload**:
```json
{
  "sub": "john.doe@example.com",
  "role": "admin",
  "exp": 1710167400,
  "iat": 1710080400
}
```

### Result Analysis

| Aspect | Details |
|--------|---------|
| **Database Queries** | 1 SELECT query |
| **Database Updates** | None |
| **Time Complexity** | O(1) - Direct email lookup with index |
| **Response Time** | 50-200ms |
| **Token Validity** | 24 hours from creation |
| **Security** | Password never stored as plain text |

---

## User Registration Operation

### Overview
Creates a new user in the system with validation and role assignment.

### Operation Flow

```
User Registration Request
         ↓
Validate Input (Email, Phone, Format)
         ↓
Check Email Uniqueness (DB Query)
         ↓
Check Phone Uniqueness (DB Query)
         ↓
Fetch Role by Name (DB Query)
         ↓
Validate Role Permissions (Role-based logic)
         ↓
Fetch Organization (Optional, DB Query)
         ↓
Hash Password
         ↓
Create User Record (INSERT)
         ↓
Return Created User Data
```

### Database Operations

**Query 1 - Check Email Exists**:
```sql
SELECT * FROM users 
WHERE email = 'jane.smith@example.com' 
AND is_removed = FALSE;
```
Result: Empty (New email allowed)

**Query 2 - Check Phone Exists**:
```sql
SELECT * FROM users 
WHERE number = '+1987654321' 
AND is_removed = FALSE;
```
Result: Empty (New phone allowed)

**Query 3 - Fetch Role**:
```sql
SELECT * FROM roles 
WHERE name ILIKE 'employee' 
AND is_removed = FALSE;
```
Result:
```
| id      | name       | is_removed |
|---------|------------|------------|
| role-2  | employee   | false      |
```

**Query 4 - Fetch Organization**:
```sql
SELECT * FROM organizations 
WHERE name ILIKE 'Acme Corporation' 
AND is_removed = FALSE;
```
Result:
```
| id      | name               | is_removed |
|---------|-------------------|------------|
| org-1   | Acme Corporation   | false      |
```

**Query 5 - Insert User** (INSERT):
```sql
INSERT INTO users (
  id, first_name, last_name, email, number, 
  password_hash, role_id, organization_id, 
  is_super_user, is_active, is_removed, created_at
) VALUES (
  'user-uuid-123', 'Jane', 'Smith', 
  'jane.smith@example.com', '+1987654321',
  '$2b$12$...', 'role-2', 'org-1',
  false, true, false, NOW()
);
```

### API Request

**Endpoint**: `POST /users`

```bash
curl -X POST "http://localhost:8000/api/users" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane.smith@example.com",
    "number": "+1987654321",
    "password": "SecurePassword456!",
    "role_name": "employee",
    "organization_name": "Acme Corporation",
    "is_super_user": false,
    "is_active": true
  }'
```

### Request Data Structure
```json
{
  "first_name": "Jane",
  "last_name": "Smith",
  "email": "jane.smith@example.com",
  "number": "+1987654321",
  "password": "SecurePassword456!",
  "role_name": "employee",
  "organization_name": "Acme Corporation",
  "is_super_user": false,
  "is_active": true
}
```

### Validation Checks

| Check | Input | Validation | Result |
|-------|-------|-----------|--------|
| Email Format | jane.smith@example.com | RFC 5322 | ✓ Valid |
| Email Unique | jane.smith@example.com | Not in DB | ✓ Unique |
| Phone Unique | +1987654321 | Not in DB | ✓ Unique |
| Role Exists | employee | Found in DB | ✓ Exists |
| Org Exists | Acme Corporation | Found in DB | ✓ Exists |
| Role Permission | employee in admin org | Allowed | ✓ Valid |

### Database State Before

**users table**:
```
| id      | first_name | email                  | is_removed |
|---------|------------|------------------------|------------|
| user-1  | John       | john.doe@example.com   | false      |
```

**roles table**:
```
| id     | name       | is_removed |
|--------|------------|------------|
| role-1 | admin      | false      |
| role-2 | employee   | false      |
```

### Processing Steps

**Step 1 - Input Validation** ✓
- Email format correct (Pydantic EmailStr)
- Phone format valid
- Password strength: 8+ characters

**Step 2 - Uniqueness Checks** ✓
- Email "jane.smith@example.com" not in database
- Phone "+1987654321" not in database

**Step 3 - Business Logic Validation** ✓
- Current user is Admin
- Admin can create Employees only
- Target role is Employee ✓

**Step 4 - Data Preparation** ✓
- Password hashed with Bcrypt (12 rounds)
- UUID generated for new user ID
- Timestamps set to current time

**Step 5 - Database Insert** ✓
- New record inserted into users table
- Role relationship established
- Organization relationship established

### Response Data Structure

**Success (200 OK)**:
```json
{
  "status": "success",
  "message": "User created successfully",
  "data": {
    "id": "user-uuid-123",
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane.smith@example.com",
    "number": "+1987654321",
    "is_super_user": false,
    "is_active": true,
    "role_id": "role-2",
    "organization_id": "org-1"
  }
}
```

**Failure - Email Already Exists (400)**:
```json
{
  "status": "error",
  "message": "A user with this email already exists",
  "data": null
}
```

**Failure - Unauthorized (403)**:
```json
{
  "status": "error",
  "message": "Admin can only create employees within their organization",
  "data": null
}
```

### Database State After

**users table**:
```
| id              | first_name | email                      | role_id | is_removed |
|-----------------|------------|----------------------------|---------|------------|
| user-1          | John       | john.doe@example.com       | role-1  | false      |
| user-uuid-123   | Jane       | jane.smith@example.com     | role-2  | false      |
```

**user_roles table** (if junction table):
```
| user_id         | role_id |
|-----------------|---------|
| user-1          | role-1  |
| user-uuid-123   | role-2  |
```

### Result Analysis

| Aspect | Details |
|--------|---------|
| **Database Queries** | 5 SELECT + 1 INSERT |
| **Database Inserts** | 1 user record |
| **Indices Used** | email (UNIQUE), phone (UNIQUE), role_name |
| **Transaction** | Single transaction (atomic) |
| **Response Time** | 150-300ms |
| **Password Hashing** | Bcrypt, 12 rounds |
| **Audit** | created_at timestamp logged |

---

## User Management Operations

### Get All Users

#### Operation Flow
```
Request with Auth Token
         ↓
Verify Token & Extract User ID
         ↓
Check User Role Permissions
         ↓
Query All Active Users (SELECT)
         ↓
Filter by Organization (if applicable)
         ↓
Return Paginated Results
```

#### SQL Query
```sql
SELECT u.id, u.first_name, u.last_name, u.email, 
       u.number, u.is_super_user, u.is_active, 
       u.role_id, u.organization_id
FROM users u
WHERE u.is_removed = FALSE
ORDER BY u.created_at DESC
LIMIT 50 OFFSET 0;
```

#### API Request
```bash
curl -X GET "http://localhost:8000/api/users" \
  -H "Authorization: Bearer <token>"
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "Users retrieved successfully",
  "data": [
    {
      "id": "user-1",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@example.com",
      "number": "+1234567890",
      "is_super_user": true,
      "is_active": true,
      "role_id": "role-superadmin",
      "organization_id": null
    },
    {
      "id": "user-uuid-123",
      "first_name": "Jane",
      "last_name": "Smith",
      "email": "jane.smith@example.com",
      "number": "+1987654321",
      "is_super_user": false,
      "is_active": true,
      "role_id": "role-2",
      "organization_id": "org-1"
    }
  ]
}
```

#### Result Metrics
| Metric | Value |
|--------|-------|
| Query Type | SELECT ALL |
| Records Returned | 2 |
| Database Hits | 1 |
| Response Time | 50-100ms |
| Cache Eligible | Yes |

---

### Get User by ID

#### Operation Flow
```
Request with User ID
         ↓
Verify Token
         ↓
Query Specific User (SELECT WHERE id)
         ↓
Check Authorization
         ↓
Return User Data
```

#### SQL Query
```sql
SELECT * FROM users 
WHERE id = 'user-uuid-123' 
AND is_removed = FALSE;
```

#### API Request
```bash
curl -X GET "http://localhost:8000/api/users/user-uuid-123" \
  -H "Authorization: Bearer <token>"
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "User retrieved successfully",
  "data": {
    "id": "user-uuid-123",
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane.smith@example.com",
    "number": "+1987654321",
    "is_super_user": false,
    "is_active": true,
    "role_id": "role-2",
    "organization_id": "org-1"
  }
}
```

#### Error Response (404 Not Found)
```json
{
  "status": "error",
  "message": "User not found",
  "data": null
}
```

---

### Update User

#### Operation Flow
```
Update Request with User ID
         ↓
Validate Changes
         ↓
Check Email/Phone Uniqueness (if changed)
         ↓
Build Update Query
         ↓
Execute UPDATE
         ↓
Return Updated User Data
```

#### SQL Query
```sql
UPDATE users SET
  first_name = 'Jane',
  last_name = 'Doe',
  email = 'jane.doe@example.com',
  number = '+1111111111',
  is_active = true,
  updated_at = NOW()
WHERE id = 'user-uuid-123'
AND is_removed = FALSE;

SELECT * FROM users WHERE id = 'user-uuid-123';
```

#### API Request
```bash
curl -X PATCH "http://localhost:8000/api/users/user-uuid-123" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane.doe@example.com",
    "number": "+1111111111"
  }'
```

#### Database State Before
```
| id              | email                      | number       | updated_at |
|-----------------|----------------------------|--------------|------------|
| user-uuid-123   | jane.smith@example.com     | +1987654321  | 2024-03-01 |
```

#### Database State After
```
| id              | email                    | number       | updated_at |
|-----------------|--------------------------|--------------|------------|
| user-uuid-123   | jane.doe@example.com     | +1111111111  | 2024-03-10 |
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "User updated successfully",
  "data": {
    "id": "user-uuid-123",
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane.doe@example.com",
    "number": "+1111111111",
    "is_super_user": false,
    "is_active": true,
    "role_id": "role-2",
    "organization_id": "org-1"
  }
}
```

#### Result Metrics
| Metric | Value |
|--------|-------|
| Queries | 1 SELECT (duplicate check) + 1 UPDATE |
| Rows Modified | 1 |
| Response Time | 100-150ms |
| Audit Trail | updated_at timestamp recorded |

---

### Delete User (Soft Delete)

#### Operation Flow
```
Delete Request with User ID
         ↓
Verify Authorization
         ↓
Mark User as Deleted (is_removed = true)
         ↓
Cascade Delete (assets, assignments)
         ↓
Return Success
```

#### SQL Query
```sql
UPDATE users SET
  is_removed = TRUE,
  updated_at = NOW()
WHERE id = 'user-uuid-123';
```

#### API Request
```bash
curl -X DELETE "http://localhost:8000/api/users/user-uuid-123" \
  -H "Authorization: Bearer <token>"
```

#### Database State Before
```
| id              | is_removed |
|-----------------|------------|
| user-uuid-123   | false      |
```

#### Database State After
```
| id              | is_removed |
|-----------------|------------|
| user-uuid-123   | true       |
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "User deleted successfully",
  "data": null
}
```

#### Important Notes
- **Soft Delete**: User record remains in database (for audit trail)
- **Cascading**: Any assets assigned to user are also marked deleted
- **Recovery**: User can be restored by setting is_removed = false
- **Data Integrity**: All relationships maintained

---

## Role Management Operations

### Create Role (SuperAdmin Only)

#### Operation Flow
```
Role Creation Request
         ↓
Verify SuperAdmin Status
         ↓
Check Role Name Uniqueness
         ↓
Insert Role Record
         ↓
Return Created Role
```

#### SQL Query
```sql
SELECT * FROM roles 
WHERE name ILIKE 'Manager' 
AND is_removed = FALSE;

-- If not found:
INSERT INTO roles (id, name, is_removed, created_at)
VALUES ('role-uuid-456', 'Manager', false, NOW());
```

#### API Request
```bash
curl -X POST "http://localhost:8000/api/roles" \
  -H "Authorization: Bearer <superadmin_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Manager"}'
```

#### Request Body
```json
{
  "name": "Manager"
}
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "Role created successfully",
  "data": {
    "id": "role-uuid-456",
    "name": "Manager"
  }
}
```

#### Error - Not SuperAdmin (403)
```json
{
  "status": "error",
  "message": "Only superadmin users can perform this action",
  "data": null
}
```

#### Database State After
```
roles table:
| id              | name       | is_removed |
|-----------------|------------|------------|
| role-1          | admin      | false      |
| role-2          | employee   | false      |
| role-uuid-456   | Manager    | false      |
```

---

## Organization Management Operations

### Create Organization (SuperAdmin Only)

#### Operation Flow
```
Organization Creation Request
         ↓
Verify SuperAdmin Status
         ↓
Validate Organization Name
         ↓
Check Name Uniqueness
         ↓
Insert Organization Record
         ↓
Return Created Organization
```

#### SQL Queries
```sql
-- Check uniqueness
SELECT * FROM organizations 
WHERE name ILIKE 'Tech Innovations Inc' 
AND is_removed = FALSE;

-- Insert if not found
INSERT INTO organizations (id, name, is_active, is_removed, created_at, updated_at)
VALUES ('org-uuid-new', 'Tech Innovations Inc', true, false, NOW(), NOW());

-- Retrieve created record
SELECT * FROM organizations WHERE id = 'org-uuid-new';
```

#### API Request
```bash
curl -X POST "http://localhost:8000/api/organizations" \
  -H "Authorization: Bearer <superadmin_token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Tech Innovations Inc"}'
```

#### Database State Before
```
| id        | name               | is_active | is_removed |
|-----------|-------------------|-----------|------------|
| org-1     | Acme Corporation   | true      | false      |
```

#### Database State After
```
| id          | name                       | is_active | is_removed |
|-------------|---------------------------|-----------|------------|
| org-1       | Acme Corporation           | true      | false      |
| org-uuid-new| Tech Innovations Inc       | true      | false      |
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "Organization created successfully",
  "data": {
    "id": "org-uuid-new",
    "name": "Tech Innovations Inc",
    "is_active": true,
    "created_at": "2024-03-10T11:45:00Z",
    "updated_at": "2024-03-10T11:45:00Z"
  }
}
```

---

### List Organizations (SuperAdmin Only)

#### SQL Query
```sql
SELECT id, name, is_active, created_at, updated_at
FROM organizations
WHERE is_removed = FALSE
ORDER BY created_at DESC;
```

#### API Request
```bash
curl -X GET "http://localhost:8000/api/organizations" \
  -H "Authorization: Bearer <superadmin_token>"
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "Retrieved organizations successfully",
  "data": [
    {
      "id": "org-1",
      "name": "Acme Corporation",
      "is_active": true,
      "created_at": "2024-03-01T08:00:00Z",
      "updated_at": "2024-03-01T08:00:00Z"
    },
    {
      "id": "org-uuid-new",
      "name": "Tech Innovations Inc",
      "is_active": true,
      "created_at": "2024-03-10T11:45:00Z",
      "updated_at": "2024-03-10T11:45:00Z"
    }
  ]
}
```

---

### Update Organization (SuperAdmin Only)

#### SQL Query
```sql
UPDATE organizations SET
  name = 'Acme Global Corp',
  is_active = true,
  updated_at = NOW()
WHERE id = 'org-1'
AND is_removed = FALSE;

SELECT * FROM organizations WHERE id = 'org-1';
```

#### API Request
```bash
curl -X PATCH "http://localhost:8000/api/organizations/org-1" \
  -H "Authorization: Bearer <superadmin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Acme Global Corp",
    "is_active": true
  }'
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "Organization updated successfully",
  "data": {
    "id": "org-1",
    "name": "Acme Global Corp",
    "is_active": true,
    "created_at": "2024-03-01T08:00:00Z",
    "updated_at": "2024-03-10T12:00:00Z"
  }
}
```

---

### Delete Organization (SuperAdmin Only - Soft Delete)

#### SQL Query
```sql
UPDATE organizations SET
  is_removed = TRUE,
  updated_at = NOW()
WHERE id = 'org-uuid-new';

-- Cascade: Delete all users in organization
UPDATE users SET
  is_removed = TRUE
WHERE organization_id = 'org-uuid-new';
```

#### API Request
```bash
curl -X DELETE "http://localhost:8000/api/organizations/org-uuid-new" \
  -H "Authorization: Bearer <superadmin_token>"
```

#### Cascade Effects

**Organizations table**:
```
Before: is_removed = false
After:  is_removed = true
```

**Users table** (related users):
```
Before: organization_id = 'org-uuid-new', is_removed = false
After:  is_removed = true
```

**Assets table** (via users):
```
Before: assigned_to_user (user with org-uuid-new), is_removed = false
After:  is_removed = true
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "Organization deleted successfully",
  "data": null
}
```

---

## Asset Management Operations

### Create Asset (Admin Only)

#### Operation Flow
```
Asset Creation Request with Specs
         ↓
Verify Admin Status
         ↓
Validate Asset Data
         ↓
Check Model/Serial Uniqueness
         ↓
Insert Asset Record
         ↓
Return Created Asset
```

#### SQL Query
```sql
INSERT INTO assets (
  id, model_id, serial_number, purchase_date,
  warranty_expiry, cost, location, condition,
  is_allocated, created_at, updated_at
) VALUES (
  'asset-uuid-1', 5, 'SN-LAP-2024-001', 
  '2024-01-15', '2025-01-15', 1200.50,
  'Office Building A - Floor 3', 'excellent',
  false, NOW(), NOW()
);
```

#### API Request
```bash
curl -X POST "http://localhost:8000/api/assets" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": 5,
    "serial_number": "SN-LAP-2024-001",
    "purchase_date": "2024-01-15",
    "warranty_expiry": "2025-01-15",
    "cost": 1200.50,
    "location": "Office Building A - Floor 3",
    "condition": "excellent"
  }'
```

#### Request Data Structure
```json
{
  "model_id": 5,
  "serial_number": "SN-LAP-2024-001",
  "purchase_date": "2024-01-15",
  "warranty_expiry": "2025-01-15",
  "cost": 1200.50,
  "location": "Office Building A - Floor 3",
  "condition": "excellent"
}
```

#### Database State Before
```
assets table:
| id            | serial_number      | model_id | is_allocated |
|---------------|--------------------|----------|--------------|
| asset-uuid-0  | SN-MOUSE-2024-001  | 1        | true         |
```

#### Database State After
```
| id            | serial_number      | model_id | is_allocated |
|---------------|--------------------|----------|--------------|
| asset-uuid-0  | SN-MOUSE-2024-001  | 1        | true         |
| asset-uuid-1  | SN-LAP-2024-001    | 5        | false        |
```

#### Response (200 OK)
```json
{
  "id": "asset-uuid-1",
  "model_id": 5,
  "serial_number": "SN-LAP-2024-001",
  "purchase_date": "2024-01-15",
  "warranty_expiry": "2025-01-15",
  "cost": 1200.50,
  "location": "Office Building A - Floor 3",
  "condition": "excellent",
  "is_allocated": false
}
```

#### Result Metrics
| Metric | Value |
|--------|-------|
| Database Operation | INSERT |
| Records Affected | 1 |
| Indices Updated | 5 (serial_number, model_id, location) |
| Response Time | 80-150ms |
| Initial State | is_allocated = false |

---

### List Assets (Admin Only)

#### SQL Query
```sql
SELECT * FROM assets
WHERE is_removed = FALSE
ORDER BY created_at DESC;
```

#### API Request
```bash
curl -X GET "http://localhost:8000/api/assets" \
  -H "Authorization: Bearer <admin_token>"
```

#### Response (200 OK)
```json
[
  {
    "id": "asset-uuid-0",
    "model_id": 1,
    "serial_number": "SN-MOUSE-2024-001",
    "purchase_date": "2024-02-01",
    "warranty_expiry": "2026-02-01",
    "cost": 35.99,
    "location": "Office Building A - Floor 2",
    "condition": "good",
    "is_allocated": true
  },
  {
    "id": "asset-uuid-1",
    "model_id": 5,
    "serial_number": "SN-LAP-2024-001",
    "purchase_date": "2024-01-15",
    "warranty_expiry": "2025-01-15",
    "cost": 1200.50,
    "location": "Office Building A - Floor 3",
    "condition": "excellent",
    "is_allocated": false
  }
]
```

#### Result Analysis
| Metric | Value |
|--------|-------|
| Records Returned | 2 |
| Database Queries | 1 SELECT |
| Response Time | 50-100ms |
| Data Size | ~1KB |

---

### Update Asset (Admin Only)

#### Operation Flow
```
Update Asset Request
         ↓
Verify Admin Status
         ↓
Fetch Asset by ID
         ↓
Validate Update Data
         ↓
Apply Updates (specifications)
         ↓
Execute UPDATE
         ↓
Return Updated Asset
```

#### SQL Query
```sql
UPDATE assets SET
  cost = 1250.00,
  condition = 'good',
  location = 'Office Building B - Floor 1',
  updated_at = NOW()
WHERE id = 'asset-uuid-1'
AND is_removed = FALSE;

-- For device specifications:
INSERT INTO laptop_specs (asset_id, cpu_processor, ram_gb, storage_size, gpu_model)
VALUES ('asset-uuid-1', 'Intel i7-14700K', '32', '1TB', 'NVIDIA RTX 4090');
```

#### API Request
```bash
curl -X PATCH "http://localhost:8000/api/assets/1" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "asset_id": 1,
    "type": "laptop",
    "cpu_processor": "Intel i7-14700K",
    "ram_gb": "32",
    "storage_size": "1TB",
    "gpu_model": "NVIDIA RTX 4090"
  }'
```

#### Database State Before
```
laptops table:
| asset_id | cpu        | ram  | storage |
|----------|-----------|------|---------|
| 1        | i7-13700K | 16GB | 512GB   |
```

#### Database State After
```
| asset_id | cpu        | ram  | storage |
|----------|-----------|------|---------|
| 1        | i7-14700K | 32GB | 1TB     |
```

#### Response (200 OK)
```json
{
  "id": "asset-uuid-1",
  "model_id": 5,
  "serial_number": "SN-LAP-2024-001",
  "purchase_date": "2024-01-15",
  "warranty_expiry": "2025-01-15",
  "cost": 1250.00,
  "location": "Office Building B - Floor 1",
  "condition": "good",
  "is_allocated": false,
  "specifications": {
    "cpu_processor": "Intel i7-14700K",
    "ram_gb": "32",
    "storage_size": "1TB",
    "gpu_model": "NVIDIA RTX 4090"
  }
}
```

#### Result Metrics
| Metric | Value |
|--------|-------|
| Queries | 1 SELECT + 1 UPDATE (+ 1 UPSERT for specs) |
| Rows Modified | 1 (+ 1 spec row) |
| Response Time | 100-200ms |
| Indexing | composite index on (asset_id, type) |

---

## Asset Assignment Operation

### Assign Asset to User

#### Operation Flow
```
Assignment Request (User ID + Asset ID)
         ↓
Verify Admin Status
         ↓
Fetch Asset by ID
         ↓
Check Asset Status (not allocated)
         ↓
Fetch User by ID
         ↓
Verify User Active & Organization Match
         ↓
Create Assignment Record
         ↓
Update Asset (is_allocated = true)
         ↓
Return Assignment Confirmation
```

#### SQL Queries

**Query 1 - Fetch Asset**:
```sql
SELECT * FROM assets 
WHERE id = 'asset-uuid-1' 
AND is_removed = FALSE;
```

**Query 2 - Check Allocation**:
```sql
SELECT * FROM asset_assignments
WHERE asset_id = 'asset-uuid-1'
AND return_date IS NULL;  -- Still assigned
```
Result: Empty (Not assigned)

**Query 3 - Fetch User**:
```sql
SELECT * FROM users 
WHERE id = 'user-uuid-2' 
AND is_removed = FALSE 
AND is_active = TRUE;
```

**Query 4 - Insert Assignment**:
```sql
INSERT INTO asset_assignments (
  id, asset_id, user_id, assignment_date,
  assignment_status, created_at
) VALUES (
  'assign-uuid-1', 'asset-uuid-1', 'user-uuid-2',
  '2024-03-10', 'active', NOW()
);
```

**Query 5 - Update Asset**:
```sql
UPDATE assets SET
  is_allocated = TRUE,
  allocated_to_user_id = 'user-uuid-2',
  allocation_date = NOW(),
  updated_at = NOW()
WHERE id = 'asset-uuid-1';
```

#### API Request
```bash
curl -X POST "http://localhost:8000/api/assets/assign" \
  -H "Authorization: Bearer <admin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user-uuid-2",
    "asset_id": "asset-uuid-1",
    "assignment_date": "2024-03-10"
  }'
```

#### Request Data
```json
{
  "user_id": "user-uuid-2",
  "asset_id": "asset-uuid-1",
  "assignment_date": "2024-03-10"
}
```

#### Database State Before

**assets table**:
```
| id             | serial_number      | is_allocated | allocated_to_user_id |
|----------------|--------------------|--------------|----------------------|
| asset-uuid-1   | SN-LAP-2024-001    | false        | NULL                 |
```

**asset_assignments table**:
```
(No records for this asset)
```

#### Database State After

**assets table**:
```
| id             | serial_number      | is_allocated | allocated_to_user_id |
|----------------|--------------------|--------------|----------------------|
| asset-uuid-1   | SN-LAP-2024-001    | true         | user-uuid-2          |
```

**asset_assignments table**:
```
| id           | asset_id       | user_id        | assignment_date | return_date |
|--------------|----------------|----------------|-----------------|------------|
| assign-uuid-1| asset-uuid-1   | user-uuid-2    | 2024-03-10      | NULL       |
```

**users table** (updated field):
```
| id           | assigned_assets_count |
|--------------|----------------------|
| user-uuid-2  | 1                    |
```

#### Response (200 OK)
```json
{
  "status": "success",
  "message": "Asset assigned to user successfully",
  "data": {
    "assignment_id": "assign-uuid-1",
    "user_id": "user-uuid-2",
    "asset_id": "asset-uuid-1",
    "assignment_date": "2024-03-10",
    "asset_details": {
      "id": "asset-uuid-1",
      "serial_number": "SN-LAP-2024-001",
      "type": "laptop",
      "cost": 1200.50
    },
    "user_details": {
      "id": "user-uuid-2",
      "first_name": "Jane",
      "last_name": "Smith",
      "email": "jane.smith@example.com",
      "organization_name": "Acme Corporation"
    }
  }
}
```

#### Error - Asset Already Assigned (400)
```json
{
  "status": "error",
  "message": "Asset is already assigned to another user",
  "data": null
}
```

#### Error - User Not Active (400)
```json
{
  "status": "error",
  "message": "Cannot assign asset to inactive user",
  "data": null
}
```

#### Result Metrics
| Metric | Value |
|--------|-------|
| Database Queries | 5 total (3 SELECT + 2 UPDATE/INSERT) |
| Transactions | Single atomic transaction |
| Indices Used | asset_id, user_id, allocation_date |
| Response Time | 150-250ms |
| Audit Trail | assignment_date, created_at logged |

---

## Data Flow Diagrams

### User Registration Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND - USER REGISTRATION                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                   Form Submission (JSON)
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    FASTAPI - ROUTE HANDLER                      │
│  POST /users - dependencies: [get_db, admin_or_higher]         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                  Pydantic Validation Layer
                  [UserCreate Schema]
                              ↓
                    ┌─────────┴─────────┐
                    │                   │
            ┌───────▼────────┐   ┌──────▼────────┐
            │ Email Format   │   │ Phone Format  │
            │ Validation     │   │ Validation    │
            └────────────────┘   └───────────────┘
                    │                   │
                    └────────┬──────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                 BUSINESS LOGIC - SERVICES LAYER                 │
└─────────────────────────────────────────────────────────────────┘
                             ↓
         ┌────────────────────┼────────────────────┐
         │                    │                    │
         ↓                    ↓                    ↓
    DB Query 1           DB Query 2           DB Query 3
    Check Email          Check Phone          Find Role
    Uniqueness           Uniqueness           by Name
         │                    │                    │
         └────────────────────┼────────────────────┘
                              ↓
                    Role Permission Check
                    (SuperAdmin/Admin/Employee)
                              ↓
         ┌────────────────────┼────────────────────┐
         │                    │                    │
         ↓                    ↓                    ↓
    DB Query 4           DB Query 5           Crypto Hash
    Find Org            Hash Password
         │                    │
         └────────────────────┼────────────────────┘
                              ↓
                    ┌─────────────────┐
                    │ BEGIN TRANSACTION
                    └─────────────────┘
                              ↓
                      DB Insert (users)
                              ↓
                    ┌─────────────────┐
                    │ COMMIT TRANSACTION
                    └─────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    RESPONSE CONSTRUCTION                        │
│  BaseResponseSchema[UserRead]                                   │
│  ├─ status: "success"                                           │
│  ├─ message: "User created successfully"                        │
│  └─ data: UserRead object                                       │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                     200 OK Response (JSON)
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      CLIENT - BROWSER                           │
│  Display Success Message + Redirect                             │
└─────────────────────────────────────────────────────────────────┘
```

### Asset Assignment Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│            FRONTEND - ASSET ASSIGNMENT FORM                     │
│  Input: User ID, Asset ID, Assignment Date                     │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                     POST /assets/assign
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                 FASTAPI - ROUTE HANDLER                         │
│  dependencies: [get_db, admin_only()]                           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                 Pydantic Validation Layer
              [AssignAssetToUserSchema]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│               BUSINESS LOGIC - VALIDATE                         │
└─────────────────────────────────────────────────────────────────┘
                              ↓
         ┌────────────────────┼────────────────────┐
         │                    │                    │
       Query 1              Query 2              Query 3
    Fetch Asset          Check Asset           Fetch User
    by ID                Allocation
         │                    │                    │
    ┌────▼────┐          ┌────▼────┐         ┌────▼────┐
    │ Found?   │          │ Free?    │         │ Found?   │
    └────┬─────┘          └────┬─────┘         └────┬─────┘
         │                     │                    │
    ✓ YES/× NO          ✓ YES/× NO              ✓ YES/× NO
         │                     │                    │
         └─────────────┬───────┴────────────────────┘
                       ↓
                    All Valid?
                    ┌────┬────┐
                    │    │    │
                  YES   NO   │
                    │    │   │
                    ↓    ↓   │
              Continue  Error Response
                    │
                    ↓
    ┌──────────────────────────────────┐
    │ BEGIN DATABASE TRANSACTION       │
    └──────────────────────────────────┘
                    │
                    ↓
         ┌─────────────────────────┐
         │ INSERT into assignments │
         │ (asset_id, user_id)     │
         └─────────────────────────┘
                    │
                    ↓
         ┌──────────────────────────────┐
         │ UPDATE assets SET            │
         │ is_allocated = true,         │
         │ allocated_to = user_id       │
         └──────────────────────────────┘
                    │
                    ↓
    ┌──────────────────────────────────┐
    │ COMMIT TRANSACTION               │
    └──────────────────────────────────┘
                    │
                    ↓
    ┌────────────────────────────────────────┐
    │ BUILD RESPONSE OBJECT                  │
    │ ├─ assignment_id                       │
    │ ├─ asset_details                       │
    │ ├─ user_details                        │
    │ └─ assignment_date                     │
    └────────────────────────────────────────┘
                    │
                    ↓
                200 OK Response
                    │
                    ↓
    ┌────────────────────────────────────────┐
    │ CLIENT - UPDATE UI                     │
    │ ├─ Asset marked as "Assigned"          │
    │ ├─ Show assignment confirmation        │
    │ └─ Update user's asset inventory       │
    └────────────────────────────────────────┘
```

---

## Performance Metrics Summary

| Operation | Queries | Insert/Update | Response Time | Indices |
|-----------|---------|--------------|---------------|---------|
| Login | 1 | 0 | 50-200ms | email |
| Register User | 5 | 1 | 150-300ms | email, phone |
| Get Users | 1 | 0 | 50-100ms | none |
| Get User by ID | 1 | 0 | 30-50ms | id (PK) |
| Update User | 2 | 1 | 100-150ms | id, email |
| Delete User | 1 | 1 | 80-120ms | id |
| Create Role | 1 | 1 | 80-100ms | name |
| Create Organization | 2 | 1 | 100-150ms | name |
| List Organizations | 1 | 0 | 50-80ms | is_removed |
| Get Organization | 1 | 0 | 30-50ms | id (PK) |
| Update Organization | 2 | 1 | 100-150ms | id |
| Delete Organization | 3 | 2 | 200-400ms | Cascade |
| Create Asset | 1 | 1 | 80-150ms | serial_number |
| List Assets | 1 | 0 | 50-100ms | is_removed |
| Get Asset | 1 | 0 | 30-50ms | id (PK) |
| Update Asset | 2 | 2 | 100-200ms | id |
| Assign Asset | 5 | 2 | 150-250ms | asset_id, user_id |

---

## Error Codes & HTTP Status Reference

| Status | Code | Scenario | Example |
|--------|------|----------|---------|
| 200 | OK | Successful operation | Create, Update, Delete, Retrieve |
| 400 | Bad Request | Validation error | Invalid email format, duplicate entry |
| 401 | Unauthorized | Missing/invalid token | No Authorization header |
| 403 | Forbidden | Insufficient permissions | Non-admin trying to create asset |
| 404 | Not Found | Resource doesn't exist | User ID not found |
| 409 | Conflict | State conflict | Assigning already-allocated asset |
| 500 | Server Error | Database/system error | Database connection lost |

---

## Database Transaction Examples

### User Registration Transaction
```sql
BEGIN TRANSACTION;

SELECT * FROM users WHERE email = 'new@example.com';      -- Check 1
SELECT * FROM roles WHERE name = 'employee';              -- Check 2
SELECT * FROM organizations WHERE name = 'Acme';          -- Check 3

INSERT INTO users (id, email, role_id, org_id, ...)
VALUES ('user-new', 'new@example.com', 'role-2', 'org-1');

COMMIT;
```

### Asset Assignment Transaction
```sql
BEGIN TRANSACTION;

SELECT * FROM assets WHERE id = 'asset-1' FOR UPDATE;  -- Lock for update
SELECT * FROM asset_assignments 
  WHERE asset_id = 'asset-1' AND return_date IS NULL;  -- Check allocation

INSERT INTO asset_assignments (asset_id, user_id, assignment_date)
VALUES ('asset-1', 'user-2', NOW());

UPDATE assets SET is_allocated = true, allocated_to = 'user-2'
WHERE id = 'asset-1';

COMMIT;
```

---

**Last Updated**: March 10, 2024  
**API Version**: 1.0.0  
**Format**: Markdown (Downloadable)
