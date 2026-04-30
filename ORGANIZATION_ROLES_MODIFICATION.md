# Organization-Specific Roles Modification Guide

## Overview
Your role system has been updated to support **organization-specific roles**. Each organization can now have its own set of roles, and the same role name can exist in multiple organizations with different configurations.

---

## What Changed?

### 1. **Role Model** (`models/roles.py`)
**Before:**
```python
class Role(Base, BaseMixin):
    name = Column(String(50), unique=True, nullable=False)
```

**After:**
```python
class Role(Base, BaseMixin):
    name = Column(String(50), nullable=False)
    organization_id = Column(String(36), ForeignKey("assetm.organizations.id"), nullable=True)
    organization = relationship("Organization", backref="roles")
    
    # Unique constraint: same role name per organization
    __table_args__ = (
        UniqueConstraint('name', 'organization_id', name='uq_role_name_org'),
        {"schema": "assetm"}
    )
```

**Key Changes:**
- `organization_id` is now a foreign key to the Organization table
- `organization_id=None` allows **global roles** (for SuperAdmin use)
- Unique constraint changed from `name` alone to `(name, organization_id)` pair
- Different organizations can have a "manager" role with different permissions

---

### 2. **Role Schemas** (`apps/users/schemas.py`)
```python
class RoleCreate(RoleBase):
    organization_id: Optional[str] = None  # NEW

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    organization_id: Optional[str] = None  # NEW

class RoleRead(RoleBase):
    id: str
    organization_id: Optional[str] = None  # NEW
```

---

### 3. **Role Services** (`apps/users/services.py`)

#### `create_role(db, role_data, current_user)`
**Authorization Logic:**
- **SuperAdmin**: Can create global roles (`organization_id=None`) or org-specific roles
- **Organization Admin**: Can ONLY create roles for their own organization

**Example - SuperAdmin creating a global role:**
```json
POST /api/users/roles
{
    "name": "viewer",
    "organization_id": null  // Global role
}
```

**Example - Organization Admin creating a role for their org:**
```json
POST /api/users/roles
{
    "name": "manager",
    "organization_id": "org-123"  // Their organization
}
```

#### `get_roles(db, current_user)`
**Filtering:**
- **SuperAdmin**: Returns ALL roles (global + all organizations)
- **Organization User**: Returns ONLY roles for their organization

```python
# SuperAdmin sees:
# - Global roles (org_id=NULL)
# - Org A roles
# - Org B roles
# - Org C roles

# Org A User sees:
# - Global roles
# - Org A roles only
```

---

### 4. **User Creation Service** (`create_user`)
When creating a user, the role query now filters by organization:

```python
# Old: role = db.query(Role).filter(Role.name == "admin")
# New: role = db.query(Role).filter(
#     Role.name == "admin",
#     (Role.organization_id == target_org_id) | (Role.organization_id == None)
# )
```

Users can be assigned:
- Organization-specific roles
- Global roles (if available)

---

### 5. **Routes** (`apps/users/routes.py`)

#### Create Role
```bash
POST /api/users/roles
Content-Type: application/json
Authorization: Bearer <token>

{
    "name": "project_manager",
    "organization_id": "org-123"  # Optional
}
```

**Responses:**
- `200 OK` - Role created successfully
- `401 Unauthorized` - Not admin
- `400 Bad Request` - Organization not found (if specified)
- `409 Conflict` - Role name already exists for this organization

#### List Roles
```bash
GET /api/users/roles
Authorization: Bearer <token>
```

**Response - SuperAdmin:**
```json
{
    "status": "success",
    "message": "Roles have been successfully retrieved",
    "data": [
        {"id": "role-1", "name": "superadmin", "organization_id": null},
        {"id": "role-2", "name": "admin", "organization_id": "org-123"},
        {"id": "role-3", "name": "admin", "organization_id": "org-456"},
        {"id": "role-4", "name": "employee", "organization_id": "org-123"}
    ]
}
```

**Response - Organization User:**
```json
{
    "status": "success",
    "message": "Roles have been successfully retrieved",
    "data": [
        {"id": "role-1", "name": "superadmin", "organization_id": null},
        {"id": "role-4", "name": "employee", "organization_id": "org-123"}
    ]
}
```

---

## Database Migration

A new migration has been created: `migrations/versions/add_organization_id_to_roles.py`

### To Apply Changes:
```bash
# Run the migration
alembic upgrade head

# Or to see what will be applied:
alembic upgrade --sql head
```

### What the Migration Does:
1. ✅ Adds `organization_id` column to `roles` table
2. ✅ Creates foreign key constraint to `organizations` table
3. ✅ Creates unique constraint on `(name, organization_id)` pair
4. ✅ Removes old unique constraint on `name` alone

---

## Usage Examples

### Scenario 1: Creating Organization-Specific Roles

**Step 1 - SuperAdmin creates roles for Org A:**
```bash
POST /api/users/roles
{
    "name": "finance_manager",
    "organization_id": "org-a-id"
}

POST /api/users/roles
{
    "name": "finance_viewer",
    "organization_id": "org-a-id"
}
```

**Step 2 - SuperAdmin creates roles for Org B:**
```bash
POST /api/users/roles
{
    "name": "finance_manager",     # Same name!
    "organization_id": "org-b-id"
}

POST /api/users/roles
{
    "name": "sales_rep",
    "organization_id": "org-b-id"
}
```

**Result:** Same role name can exist in different organizations with different IDs.

### Scenario 2: Creating Global Roles

**SuperAdmin creates a global role:**
```bash
POST /api/users/roles
{
    "name": "compliance_viewer",
    "organization_id": null  # Available to all organizations
}
```

**Result:** All users (from all orgs) can be assigned this role.

### Scenario 3: Assigning Roles to Users

When creating a user, they're automatically assigned their organization's roles:

```bash
POST /api/users
{
    "email": "john@org-a.com",
    "role_name": "finance_manager",  # Gets Org A's finance_manager role
    "organization_name": "org-a"
}
```

---

## Permission Matrix

| Action | SuperAdmin | Org Admin | Employee |
|--------|-----------|----------|----------|
| Create global roles | ✅ | ❌ | ❌ |
| Create org-specific roles | ✅ (any org) | ✅ (own org only) | ❌ |
| View all roles | ✅ | ❌ | ❌ |
| View org roles | ✅ | ✅ | ✅ |
| Create users | ✅ (any org) | ✅ (own org only) | ❌ |
| Create users with org roles | ✅ | ✅ | ❌ |

---

## Backward Compatibility

**Old data migration:**
- Existing roles will have `organization_id = NULL` (global roles)
- Existing users keep their roles
- No data loss during migration

**To make existing roles organization-specific:**
```sql
-- Option 1: Update roles to an organization
UPDATE assetm.roles SET organization_id = 'org-123-id' 
WHERE name IN ('admin', 'employee');

-- Option 2: Create org-specific versions
INSERT INTO assetm.roles (name, organization_id, created_at, updated_at, is_removed)
SELECT name, 'org-456-id', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, 0
FROM assetm.roles WHERE organization_id IS NULL;
```

---

## Testing Checklist

After deployment:

- [ ] Run migration: `alembic upgrade head`
- [ ] Verify role table has `organization_id` column
- [ ] Create global role (SuperAdmin)
- [ ] Create org-specific role (Org Admin)
- [ ] List roles as SuperAdmin (should see all)
- [ ] List roles as Org Admin (should see org + global only)
- [ ] Create user with org-specific role
- [ ] Verify user has correct role
- [ ] Attempt unauthorized role creation (should fail)

---

## API Changes Summary

| Endpoint | Change |
|----------|--------|
| `POST /api/users/roles` | Now requires `current_user` context for authorization |
| `GET /api/users/roles` | Now filters by organization automatically |
| Role schema | Added `organization_id` field |
| Database | New `organization_id` column + unique constraint |

---

## Rollback Plan

If you need to revert:
```bash
alembic downgrade -1
```

This will:
- Remove `organization_id` column
- Restore unique constraint on `name` only
- Drop foreign key to organizations

---

## Questions & Support

For issues or questions about the organization-specific roles implementation, refer to:
- Role Model: [`models/roles.py`](models/roles.py)
- Services: [`apps/users/services.py`](apps/users/services.py) (lines ~390-470)
- Routes: [`apps/users/routes.py`](apps/users/routes.py) (lines ~67-140)
- Migration: [`migrations/versions/add_organization_id_to_roles.py`](migrations/versions/add_organization_id_to_roles.py)
