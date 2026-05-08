# Asset Management Backend

A production-ready backend API for managing organizations, users, assets, and inventory — built with **FastAPI**, **MySQL**, and **SQLAlchemy 2.0** using a modular and scalable architecture.

---

## Overview

The **Asset Management Backend** is a structured FastAPI application designed with separation of concerns and maintainability in mind.

It includes:

- Modular app-based structure (`apps/`)
- JWT authentication system
- Role-based access control (SuperAdmin, Admin, Employee)
- Multi-tenant organization support
- MySQL integration with SQLAlchemy 2.0
- Alembic migrations
- Environment-based configuration
- Centralized exception handling
- 15+ asset type management
- Bulk CSV asset import
- Full audit logging per asset
- Email login notifications via SMTP

---

## Technology Stack

| Technology | Purpose |
|---|---|
| FastAPI 0.120.4 | High-performance API framework |
| Uvicorn 0.23.2 | ASGI server |
| MySQL 8.0+ | Relational database |
| SQLAlchemy 2.0.22 | ORM |
| Alembic | Database migrations |
| Pydantic v2 | Data validation |
| python-jose | JWT authentication |
| passlib + bcrypt | Password hashing |
| Pandas + OpenPyXL | Bulk CSV processing |
| FastAPI-Mail + Jinja2 | Email notifications |
| python-dotenv / pydantic-settings | Environment management |

---

## Project Architecture

```
assets_management_backend/
├── main.py                      # Application entry point
├── alembic.ini                  # Alembic configuration
├── requirements.txt
├── .env
├── .env.example                 # Environment variable template
├── sample_assets_upload.csv     # Sample CSV for bulk import
│
├── apps/
│   ├── users/                   # Auth, user CRUD, role management
│   ├── organizations/           # Organization management
│   └── inventory/               # Asset lifecycle management
│
├── models/                      # SQLAlchemy ORM models
├── migrations/                  # Alembic migration versions
├── settings/                    # App & DB configuration
├── services/                    # Email service
├── constants/                   # Enums & constants
├── exceptions/                  # Custom exception handling
└── utils/                       # Shared utilities & response schemas
```

### Architecture Pattern

- **Routes Layer** → Handles HTTP requests
- **Services Layer** → Business logic
- **Schemas Layer** → Pydantic validation
- **Models Layer** → Database models
- **Settings Layer** → Config & DB setup

---

## Getting Started

### Clone Repository

```bash
git clone <repository-url>
cd assets_management_backend
```

---

## Installation

### macOS / Linux

**Create virtual environment**

```bash
python3 -m venv venv
```

**Activate**

```bash
source venv/bin/activate
```

**Install dependencies**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

### Windows

**Create virtual environment**

```bash
python -m venv venv
```

**Activate**

```bash
venv\Scripts\activate
```

**Install dependencies**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Environment Configuration

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

All available variables and their descriptions are documented inside `.env.example`.

---

## Database Setup (MySQL)

Make sure MySQL 8.0+ is installed on your system.

Download: https://dev.mysql.com/downloads/

### Create Database Schema

**Via terminal:**

```bash
mysql -u root -p -e "CREATE SCHEMA assetm CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

**Or via MySQL prompt:**

```sql
mysql -u root -p
CREATE SCHEMA assetm;
```

---

## Database Migrations (Alembic)

### Apply Existing Migrations

```bash
alembic upgrade head
```

### Create a New Migration

```bash
alembic revision --autogenerate -m "describe_your_change"
```

### Roll Back One Migration

```bash
alembic downgrade -1
```

### Check Current State

```bash
alembic current
```

---

## Running the Application

Make sure the virtual environment is activated and `.env` is configured.

**Development**

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Production**

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## API Documentation

After running the server:

| Service | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

---

## Authentication System

The application uses:

- JWT-based authentication
- OAuth2 password flow
- Password hashing with bcrypt
- Secure token expiration control
- Dependency-based route protection

Authentication files located at:

```
apps/users/auth.py
apps/users/security.py
apps/users/dependencies.py
```

---

## Role-Based Access Control

Three roles are supported:

- **SuperAdmin** — full access across all organizations and tenants
- **Admin** — manages users, assets, and assignments within their own organization
- **Employee** — views their own assigned assets only

Roles are organization-scoped. The same role name can exist independently across different organizations. SuperAdmin access is also granted via the `is_super_user` flag on the user record.

---

## Bulk Asset Upload

Assets can be imported in bulk using a CSV file. A ready-to-use sample is included in the project root: `sample_assets_upload.csv`

Download a pre-formatted template for any asset type:

```
GET /api/assets/sample/{asset_type}
```

Required CSV columns:

```
model_id, serial_number, purchase_date, warranty_expiry, current_status
```

Optional column:

```
org_name   (assigns the asset to the named organization on import)
```

---

## Error Handling

Centralized exception handling is in:

```
exceptions/custom_exceptions.py
```

All endpoints return a consistent JSON response:

```json
{
  "status": "success",
  "message": "Human-readable message",
  "data": {}
}
```

---

## Known Issues

- `DATABASE_URL` is currently hardcoded in `settings/db.py` — update it to read from the environment variable before deploying to production
- `alembic.ini` also contains a hardcoded database URL — update it for CI/CD pipelines
- `psycopg2-binary` is listed in `requirements.txt` but the project uses MySQL — it can be safely removed
- Email variables are commented out in `settings/config.py` — uncomment them when enabling email features
- No automated test suite is currently included