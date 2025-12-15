# ARDS System Architecture Design

## 1. Document Information

| Item            | Content                                                      |
| --------------- | ------------------------------------------------------------ |
| Document Title  | ARDS (Automated Reporting & Distribution System) System Architecture Design |
| Version         | v1.0   |
| Target Audience | System Architects, Backend Developers, Frontend Developers, Operations Personnel |

## 2. System Overview

### 2.1 System Positioning

ARDS is an enterprise-level self-service reporting system designed for bank IT departments, aiming to automate report exporting and email distribution. Through features like workflow approval, parameterized SQL queries, scheduled tasks, and email notifications, the system helps improve report processing efficiency and reduce manual operational costs.

### 2.2 Core Features

- **Data Source Management**: Supports MySQL, PostgreSQL, Oracle databases; SQL Server support is pending implementation.
- **SQL Script Management**: Monaco Editor, version control, parameterized queries, report period/department categorization.
- **Report Task Management**: Cron scheduling, Excel/CSV output formats, workflow approval.
- **Email Distribution System**: Recipient group management, email templates, variable substitution, ZIP compression/password encryption.
- **Execution Monitoring**: Execution history tracking, file download, failure retry.
- **Permission Management**: Role-Based Access Control (RBAC), supporting four roles: Admin, Reviewer, Operator, Executor.
- **Internationalization**: Chinese and English bilingual support.

## 3. Technology Stack

### 3.1 Frontend Technology Stack

| Technology    | Version | Purpose              |
| ------------- | ------- | -------------------- |
| React         | 18.2.0  | UI Framework         |
| TypeScript    | 5.3.3   | Type System          |
| Vite          | 5.1.0   | Build Tool           |
| Ant Design    | 5.14.0  | UI Component Library |
| React Router  | 6.22.0  | Routing Management   |
| Zustand       | 4.5.0   | State Management     |
| i18next       | 25.7.1  | Internationalization |
| Monaco Editor | 4.6.0   | SQL Code Editor      |
| Axios         | 1.6.7   | HTTP Client          |

### 3.2 Backend Technology Stack

| Technology  | Version | Purpose                   |
| ----------- | ------- | ------------------------- |
| Python      | 3.9+    | Programming Language      |
| FastAPI     | 0.109.0 | Web Framework             |
| Uvicorn     | 0.27.0  | ASGI Server               |
| SQLAlchemy  | 2.0.25  | ORM Framework             |
| Alembic     | 1.13.1  | Database Migration Tool   |
| Pydantic    | 2.5.3   | Data Validation           |
| APScheduler | 3.10.4  | Scheduled Task Scheduling |

### 3.3 Databases & Middleware

| Technology | Version | Purpose                            |
| ---------- | ------- | ---------------------------------- |
| PostgreSQL | 15      | Primary Database                   |
| Redis      | 7       | Cache (Optional, currently unused) |
| asyncpg    | 0.29.0  | PostgreSQL Asynchronous Driver     |
| aiomysql   | 0.2.0   | MySQL Asynchronous Driver          |
| oracledb   | 2.0.1   | Oracle Driver (thin mode)          |

### 3.4 Security & Encryption

| Technology      | Purpose                                    |
| --------------- | ------------------------------------------ |
| python-jose     | JWT Token Generation & Verification        |
| passlib[bcrypt] | User Password Hashing                      |
| cryptography    | AES-256-GCM Database Credential Encryption |
| pyzipper        | ZIP Compression & Password Encryption      |

### 3.5 File Generation & Email

| Technology | Purpose                         |
| ---------- | ------------------------------- |
| xlsxwriter | Excel File Stream Generation    |
| aiosmtplib | Asynchronous SMTP Email Sending |
| Jinja2     | Email Template Rendering        |

## 4. System Architecture

### 4.1 Overall Architecture Diagram

```mermaid
flowchart TB
    subgraph Browser["🌐 Browser (User Interface)"]
        FE["React + TypeScript + Ant Design<br/>Monaco Editor + i18next"]
    end

    subgraph Backend["⚙️ FastAPI Backend (Python)"]
        subgraph API["API Layer (app/api/v1/)"]
            direction LR
            AUTH["auth.py<br/>Authentication"]
            DS["datasources.py<br/>Data Source CRUD"]
            SCR["scripts.py<br/>SQL Scripts+Versions"]
            TSK["tasks.py<br/>Tasks+Approval"]
            EXE["executions.py<br/>Execution History"]
            RCP["recipients.py<br/>Recipients"]
            MLT["mail_templates.py<br/>Mail Templates"]
            USR["users.py<br/>User Management"]
        end

        subgraph Core["Core Layer (app/core/)"]
            direction LR
            SEC["security.py<br/>JWT+Bcrypt+AES"]
            SQL["sql_validator.py<br/>SQL Validation"]
            PRM["parameter_resolver.py<br/>Parameter Resolution"]
            MID["middleware.py<br/>I18n Middleware"]
        end

        subgraph Executor["Executor Layer (app/executor/)"]
            direction LR
            DBE["database_executor.py<br/>Streaming Queries"]
            XLS["excel_generator.py<br/>Excel Generation"]
            CSV["csv_generator.py<br/>CSV Generation"]
            EML["email_sender.py<br/>Email Sending"]
        end

        subgraph Scheduler["Scheduler Layer"]
            JOB["job_manager.py<br/>APScheduler Scheduling"]
        end

        subgraph Data["Data Layer (app/models/)"]
            ORM["SQLAlchemy ORM<br/>AsyncSession"]
        end
    end

    subgraph Storage["💾 Data Storage"]
        PG[("PostgreSQL 15<br/>Primary Database")]
        RD[("Redis 7<br/>Cache (Optional)")]
    end

    subgraph External["🔌 External Data Sources"]
        MYSQL[(MySQL)]
        PGSQL[(PostgreSQL)]
        ORACLE[(Oracle)]
        MSSQL[(SQL Server)]
    end

    Browser -->|"HTTP/HTTPS<br/>JWT Auth"| API
    API --> Core
    Core --> Executor
    Core --> Scheduler
    Executor --> Data
    Scheduler --> Data
    Data --> PG
    Scheduler --> RD
    DBE --> External
```

### 4.2 Frontend-Backend Separation Architecture

ARDS adopts a classic frontend-backend separation architecture:

- **Frontend**: Pure static resources (React SPA), deployed via Nginx/CDN.
- **Backend**: RESTful API service, running via Uvicorn ASGI server.
- **Communication**: HTTP/HTTPS + JSON, using JWT Bearer Token authentication.
- **Cross-Origin**: Backend configured with CORS middleware to support cross-origin requests.

### 4.3 Deployment Architecture (Docker Compose)

```mermaid
flowchart LR
    subgraph Docker["🐳 Docker Compose"]
        subgraph FE["frontend :3008"]
            NGINX["Nginx<br/>React SPA"]
        end

        subgraph BE["backend :8001"]
            FASTAPI["FastAPI<br/>Uvicorn"]
        end

        subgraph CACHE["redis :7379"]
            REDIS[("Redis 7<br/>Cache (Optional)")]
        end

        subgraph DATABASE["db :5433"]
            PG[("PostgreSQL 15<br/>Primary Database")]
        end
    end

    subgraph Volumes["📁 Volumes"]
        V1[("postgres_data")]
        V2[("redis_data")]
        V3[("report_files")]
    end

    USER((👤 User)) --> NGINX
    NGINX -->|"API Requests"| FASTAPI
    FASTAPI --> REDIS
    FASTAPI --> PG

    PG -.-> V1
    REDIS -.-> V2
    FASTAPI -.-> V3

    style Docker fill:#e3f2fd
    style Volumes fill:#f5f5f5
```

**docker-compose.yml Configuration Overview:**

```yaml
services:
  db:         # PostgreSQL primary database (port 5433)
  redis:      # Redis cache (port 7379, optional, currently unused)
  backend:    # FastAPI backend service (port 8001)
  frontend:   # Nginx static frontend (port 3008)

volumes:
  postgres_data:  # Database persistence
  redis_data:     # Redis persistence
  report_files:   # Report file storage
```

## 5. Backend Architecture Design

### 5.1 Layered Architecture

ARDS backend adopts a classic layered architecture design:

```mermaid
flowchart TB
    subgraph API["🔷 API Layer (Routing + Request Handling)"]
        A1["Parameter Validation (Pydantic)"]
        A2["Authentication & Authorization (JWT + Role-based)"]
        A3["Exception Handling"]
    end

    subgraph BIZ["🔶 Business Logic Layer (Core Business Logic)"]
        B1["SQL Validation & Parameter Resolution"]
        B2["Workflow Approval Logic"]
        B3["Task Scheduling Management"]
        B4["Email Sending Logic"]
    end

    subgraph DAL["🔷 Data Access Layer (ORM + Database Operations)"]
        D1["SQLAlchemy AsyncSession"]
        D2["Transaction Management"]
        D3["Database Migration (Alembic)"]
    end

    subgraph DB["💾 Database"]
        PG[("PostgreSQL 15")]
    end

    API --> BIZ
    BIZ --> DAL
    DAL --> DB

    style API fill:#e3f2fd
    style BIZ fill:#fff3e0
    style DAL fill:#e3f2fd
    style DB fill:#e8f5e9
```

### 5.2 Directory Structure Explanation

```
backend/
├── alembic/                    # Database Migrations
│   ├── versions/              # Migration scripts (chronological)
│   └── env.py                 # Alembic Configuration
├── app/
│   ├── main.py                # FastAPI Application Entry Point
│   ├── config.py              # Configuration File (Environment Variables)
│   ├── database.py            # Database Connection Pool Configuration
│   ├── api/
│   │   ├── deps.py           # Dependency Injection (get_db, get_current_user)
│   │   └── v1/               # API v1 Version
│   │       ├── router.py     # Route Aggregation
│   │       ├── auth.py       # Authentication Interfaces
│   │       ├── datasources.py # Data Source CRUD
│   │       ├── scripts.py    # SQL Script Management
│   │       ├── tasks.py      # Report Task Management
│   │       ├── executions.py # Execution History
│   │       ├── recipients.py # Recipient Management
│   │       ├── recipient_groups.py # Recipient Groups
│   │       ├── mail_templates.py   # Mail Templates
│   │       ├── mail_senders.py     # Mail Senders
│   │       ├── review.py     # Approval Interfaces
│   │       ├── users.py      # User Management
│   │       ├── roles.py      # Role Management
│   │       ├── menus.py      # Menu Permissions
│   │       └── settings.py   # System Settings
│   ├── core/
│   │   ├── security.py       # Security Module (JWT + Bcrypt + AES)
│   │   ├── sql_validator.py  # SQL Validator
│   │   ├── parameter_resolver.py # Parameter Resolver
│   │   ├── cron_utils.py     # Cron Expression Utilities
│   │   ├── middleware.py     # I18n Middleware
│   │   └── exceptions.py     # Custom Exceptions
│   ├── executor/
│   │   ├── database_executor.py # Database Executor (Streaming Queries)
│   │   ├── excel_generator.py   # Excel Generator
│   │   ├── csv_generator.py     # CSV Generator
│   │   └── email_sender.py      # Email Sender
│   ├── scheduler/
│   │   └── job_manager.py    # APScheduler Task Manager
│   ├── models/               # SQLAlchemy ORM Models
│   │   ├── base.py          # Base Class + TimestampMixin
│   │   ├── user.py          # User, Role
│   │   ├── datasource.py    # Data Source
│   │   ├── script.py        # SQL Script + Version
│   │   ├── task.py          # Report Task
│   │   ├── schedule.py      # Task Schedule Configuration
│   │   ├── email_config.py  # Task Email Configuration
│   │   ├── execution.py     # Execution Log
│   │   ├── recipient.py     # Recipient + Recipient Group
│   │   ├── mail_template.py # Mail Template
│   │   ├── mail_sender.py   # Mail Sender
│   │   ├── review_log.py    # Review Log
│   │   ├── role_menu.py     # Role Menu Permissions
│   │   └── audit.py         # Audit Log
│   ├── schemas/              # Pydantic Data Models
│   │   ├── common.py        # Common Schemas
│   │   ├── datasource.py    # Data Source Schema
│   │   ├── script.py        # Script Schema
│   │   ├── task.py          # Task Schema
│   │   ├── recipient.py     # Recipient Schema
│   │   ├── mail_template.py # Mail Template Schema
│   │   ├── mail_sender.py   # Mail Sender Schema
│   │   ├── review_log.py    # Review Log Schema
│   │   └── user_management.py # User Management Schema
│   └── i18n/                # Internationalization
│       └── locales/
│           ├── en.json      # English
│           └── zh.json      # Chinese
└── requirements.txt         # Python Dependencies
```

### 5.3 Core Module Details

#### 5.3.1 API Layer (app/api/v1/)

**Main Responsibilities**:
- Receive HTTP requests, validate parameters (Pydantic Schema).
- Call business logic layer for processing.
- Return JSON responses.

**Key Design**:
```python
# Dependency Injection Pattern
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    # JWT parsing + database query
    ...

# Role Permission Check
def require_role(role: RoleType):
    def role_checker(user: User = Depends(get_current_user)):
        if not user.has_role(role):
            raise PermissionDenied()
        return user
    return role_checker

# Route Example
@router.post("/tasks", dependencies=[Depends(require_role(RoleType.OPERATOR))])
async def create_task(task: TaskCreate, db: AsyncSession = Depends(get_db)):
    ...
```

#### 5.3.2 Business Logic Layer (app/core/ + app/executor/ + app/scheduler/)

**Core Modules**:

1. **security.py - Security Module**
   - `hash_password()`: Bcrypt user password hashing.
   - `verify_password()`: Password verification.
   - `encrypt_password()`: AES-256-GCM encryption (database credentials).
   - `decrypt_password()`: AES-256-GCM decryption.
   - `create_access_token()`: JWT token generation (HS256, 60-minute expiration).
   - `verify_token()`: JWT token verification.

2. **sql_validator.py - SQL Validator**
   - `validate_sql()`: Blacklist keyword check (DROP/UPDATE/DELETE, etc.).
   - `inject_limit()`: Automatically inject LIMIT/TOP restrictions.
   - `remove_sql_comments()`: Remove SQL comments.
   - `_check_trailing_comma_before_keyword()`: Check trailing commas before SQL keywords.
   - `_check_unmatched_parentheses()`: Check for unmatched parentheses.
   - Allowlist rule: Must start with SELECT or WITH.

3. **parameter_resolver.py - Parameter Resolver**
   - Supported date variables:
     - `${today}`, `${yesterday}`
     - `${month_begin}`, `${month_end}`
     - `${last_month_begin}`, `${last_month_end}`
     - `${week_begin}`, `${quarter_begin}`, `${year_begin}`
   - `resolve_parameters()`: Dynamically replace parameters in SQL.

4. **database_executor.py - Database Executor**
   - Supports multiple databases: MySQL, PostgreSQL, Oracle (SQL Server pending).
   - Streaming queries (chunk_size=1000): Avoid memory overflow.
   - Asynchronous context manager pattern.
   - Connection testing functionality.

5. **excel_generator.py - Excel Generator**
   - Uses xlsxwriter's `constant_memory` mode.
   - Stream writes: Query and write simultaneously, without high memory usage.
   - Supports date formatting, numeric formatting.

6. **email_sender.py - Email Sender**
   - Asynchronous SMTP sending (aiosmtplib).
   - ZIP compression + password encryption (pyzipper).
   - Jinja2 template variable substitution.
   - Supports multiple recipient groups.

7. **job_manager.py - Task Scheduling Manager**
   - APScheduler + AsyncIOScheduler.
   - Cron expression parsing.
   - Task execution flow:
     1. Load task configuration.
     2. Parse SQL parameters.
     3. Validate SQL security.
     4. Execute database query (streaming).
     5. Generate Excel/CSV file.
     6. Send email notifications.
     7. Record execution logs.

#### 5.3.3 Data Access Layer (app/models/)

**ORM Design**:
- Based on SQLAlchemy 2.0 asynchronous mode (AsyncSession).
- All models inherit `Base` and `TimestampMixin`.
- Use Enum types to define status constants.
- Relationship mapping: `relationship()` + `back_populates`.

**Key Models**:
```python
# User Model
class User(Base, TimestampMixin):
    id, username, email, password_hash
    is_active, is_superuser
    roles = relationship("Role", secondary=user_roles)

# Data Source Model
class DataSource(Base, TimestampMixin):
    id, name, type, host, port, database
    username, password_encrypted  # AES-256-GCM Encrypted
    connection_status, last_tested_at

# Script Model
class Script(Base, TimestampMixin):
    id, name, datasource_id, current_version
    report_period, target_department
    versions = relationship("ScriptVersion")

# Task Model
class ReportTask(Base, TimestampMixin):
    id, name, script_id, output_format
    status (DRAFT/PENDING_APPROVAL/ACTIVE/REJECTED/INACTIVE)
    schedule, email_config, executions
```

## 6. Database Design

### 6.1 ER Relationship Diagram

```mermaid
erDiagram
    User ||--o{ Role : "has"
    User ||--o{ DataSource : "creates"
    User ||--o{ ReviewLog : "performs"

    DataSource ||--o{ Script : "contains"

    Script ||--o{ ScriptVersion : "has versions"
    Script ||--o{ ReportTask : "used by"

    ReportTask ||--|| TaskSchedule : "has"
    ReportTask ||--|| TaskEmailConfig : "has"
    ReportTask ||--o{ ExecutionLog : "generates"

    TaskEmailConfig ||--o| MailTemplate : "uses"
    TaskEmailConfig ||--o| MailSender : "uses"
    TaskEmailConfig ||--o{ TaskEmailGroupLink : "has"
    TaskEmailGroupLink }o--|| EmailRecipientGroup : "links to"

    EmailRecipientGroup }o--o{ EmailRecipient : "contains"

    User {
        int id PK
        string username UK
        string email UK
        string password_hash
        boolean is_active
    }

    Role {
        int id PK
        string name UK
        string description
    }

    DataSource {
        int id PK
        string name UK
        string type
        string host
        int port
        string password_encrypted
    }

    Script {
        int id PK
        string name UK
        int datasource_id FK
        string report_period
        string target_department
    }

    ScriptVersion {
        int id PK
        int script_id FK
        int version
        text sql_content
        string status
    }

    ReportTask {
        int id PK
        string name UK
        int script_id FK
        string status
        string output_format
    }

    TaskSchedule {
        int id PK
        int task_id FK
        string cron_expression
        string timezone
    }

    TaskEmailConfig {
        int id PK
        int task_id FK
        string recipients
        int mail_template_id FK
        int mail_sender_id FK
    }

    TaskEmailGroupLink {
        int id PK
        int email_config_id FK
        int group_id FK
        string usage
    }

    ExecutionLog {
        int id PK
        int task_id FK
        string status
        timestamp start_time
        string file_path
    }

    MailTemplate {
        int id PK
        string name UK
        string subject
        boolean compress_enabled
        boolean encrypt_enabled
    }

    MailSender {
        int id PK
        string name UK
        string email
        string smtp_host
        int smtp_port
    }

    EmailRecipientGroup {
        int id PK
        string name UK
        string description
    }

    EmailRecipient {
        int id PK
        string name
        string email UK
    }

    ReviewLog {
        int id PK
        string resource_type
        int resource_id
        string action
        int actor_id FK
    }
```

### 6.2 Core Data Tables

#### 6.2.1 Users & Permissions

**users** - User Table
```sql
id              SERIAL PRIMARY KEY
username        VARCHAR(50) UNIQUE NOT NULL
email           VARCHAR(100) UNIQUE NOT NULL
password_hash   VARCHAR(255) NOT NULL  -- Bcrypt Hash
full_name       VARCHAR(100)
is_active       BOOLEAN DEFAULT TRUE
is_superuser    BOOLEAN DEFAULT FALSE
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

**roles** - Role Table
```sql
id              SERIAL PRIMARY KEY
name            VARCHAR(20) UNIQUE NOT NULL  -- admin/reviewer/operator/executor
description     VARCHAR(255)
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

**user_roles** - User-Role Association Table (Many-to-Many)
```sql
user_id         INTEGER REFERENCES users(id)
role_id         INTEGER REFERENCES roles(id)
PRIMARY KEY (user_id, role_id)
```

**role_menus** - Role Menu Permissions Table
```sql
id              SERIAL PRIMARY KEY
role_id         INTEGER REFERENCES roles(id)
menu_key        VARCHAR(100) NOT NULL  -- Menu Identifier
permissions     TEXT[]                 -- ['read', 'write', 'delete']
created_at      TIMESTAMP
```

#### 6.2.2 Data Sources

**datasources** - Data Source Table
```sql
id                  SERIAL PRIMARY KEY
name                VARCHAR(100) UNIQUE NOT NULL
type                VARCHAR(20) NOT NULL  -- mysql/postgresql/oracle/sqlserver
host                VARCHAR(255) NOT NULL
port                INTEGER NOT NULL
database            VARCHAR(100) NOT NULL
username            VARCHAR(100) NOT NULL
password_encrypted  TEXT NOT NULL         -- AES-256-GCM Encrypted
description         TEXT
is_active           BOOLEAN DEFAULT TRUE
connection_status   VARCHAR(20)           -- available/unavailable
last_tested_at      TIMESTAMP
created_by          INTEGER
updated_by          INTEGER
created_at          TIMESTAMP
updated_at          TIMESTAMP
```

#### 6.2.3 SQL Scripts

**scripts** - SQL Script Table
```sql
id                  SERIAL PRIMARY KEY
name                VARCHAR(100) UNIQUE NOT NULL
description         TEXT
datasource_id       INTEGER REFERENCES datasources(id) NOT NULL
current_version     INTEGER DEFAULT 1
report_period       VARCHAR(20)  -- daily/weekly/monthly/quarterly/annual/other
target_department   VARCHAR(20)  -- business/finance/compliance/risk/internal_audit
is_active           BOOLEAN DEFAULT TRUE
created_by          INTEGER
updated_by          INTEGER
created_at          TIMESTAMP
updated_at          TIMESTAMP
```

**script_versions** - SQL Script Version Table
```sql
id                  SERIAL PRIMARY KEY
script_id           INTEGER REFERENCES scripts(id) NOT NULL
version             INTEGER NOT NULL
sql_content         TEXT NOT NULL
change_description  TEXT
status              VARCHAR(20) DEFAULT 'draft'  -- draft/pending_review/approved/rejected/disabled
reviewer_id         INTEGER REFERENCES users(id)
review_comment      TEXT
reviewed_at         TIMESTAMP
submitted_at        TIMESTAMP
submitted_by        INTEGER REFERENCES users(id)
created_by          INTEGER
created_at          TIMESTAMP
updated_at          TIMESTAMP
```

#### 6.2.4 Report Tasks

**Task Status Flow Diagram:**

```mermaid
stateDiagram-v2
    [*] --> DRAFT: create task

    DRAFT --> PENDING_APPROVAL: submit<br/>Submit for approval
    DRAFT --> DRAFT: edit<br/>Edit

    PENDING_APPROVAL --> ACTIVE: approve<br/>Approve
    PENDING_APPROVAL --> REJECTED: reject<br/>Reject

    REJECTED --> PENDING_APPROVAL: submit<br/>Resubmit after modification

    ACTIVE --> INACTIVE: deactivate<br/>Deactivate
    INACTIVE --> ACTIVE: activate<br/>Activate

    ACTIVE --> PENDING_DELETE: request_delete<br/>Request deletion
    INACTIVE --> PENDING_DELETE: request_delete<br/>Request deletion
    PENDING_DELETE --> ACTIVE: reject_delete<br/>Reject deletion
    PENDING_DELETE --> [*]: approve_delete<br/>Approve deletion

    note right of DRAFT: Draft status<br/>Editable
    note right of PENDING_APPROVAL: Pending approval<br/>Not editable
    note right of ACTIVE: Active<br/>Scheduling enabled
    note right of INACTIVE: Inactive<br/>Scheduling paused
    note right of PENDING_DELETE: Pending deletion approval<br/>Not editable
```

**report_tasks** - Report Task Table
```sql
id                      SERIAL PRIMARY KEY
name                    VARCHAR(100) UNIQUE NOT NULL
description             TEXT
script_id               INTEGER REFERENCES scripts(id) NOT NULL
script_version_id       INTEGER REFERENCES script_versions(id)
output_format           VARCHAR(10) DEFAULT 'excel'  -- excel/csv
max_rows                INTEGER DEFAULT 50000
query_timeout           INTEGER DEFAULT 300  -- seconds
status                  VARCHAR(20) DEFAULT 'draft'  -- DRAFT/PENDING_APPROVAL/ACTIVE/REJECTED/INACTIVE/PENDING_DELETE
is_active               BOOLEAN DEFAULT TRUE
last_execution_status   VARCHAR(20)
last_execution_time     TIMESTAMP
next_run_at             TIMESTAMP
schedule_type           VARCHAR(20)              -- manual/once/daily/weekly/monthly/cron
schedule_config         JSON                     -- Scheduling config JSON (times, day_of_week, cron_expression, timezone)
reviewer_id             INTEGER REFERENCES users(id)
review_comment          TEXT
reviewed_at             TIMESTAMP
submitted_at            TIMESTAMP
submitted_by            INTEGER REFERENCES users(id)
created_by              INTEGER
updated_by              INTEGER
created_at              TIMESTAMP
updated_at              TIMESTAMP
```

**task_schedules** - Task Schedule Table
```sql
id              SERIAL PRIMARY KEY
task_id         INTEGER REFERENCES report_tasks(id) UNIQUE NOT NULL
cron_expression VARCHAR(100) NOT NULL
timezone        VARCHAR(50) DEFAULT 'UTC'
is_enabled      BOOLEAN DEFAULT TRUE
created_by      INTEGER
updated_by      INTEGER
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

**task_email_configs** - Task Email Configuration Table
```sql
id                          SERIAL PRIMARY KEY
task_id                     INTEGER REFERENCES report_tasks(id) UNIQUE NOT NULL
recipients                  TEXT NOT NULL           -- Comma-separated emails
cc_recipients               TEXT
subject_template            VARCHAR(255) NOT NULL
body_template               TEXT
send_on_success             BOOLEAN DEFAULT TRUE
send_on_failure             BOOLEAN DEFAULT TRUE
is_enabled                  BOOLEAN DEFAULT TRUE
recipient_group_id          INTEGER REFERENCES email_recipient_groups(id)
cc_group_id                 INTEGER REFERENCES email_recipient_groups(id)
mail_template_id            INTEGER REFERENCES mail_templates(id)
mail_sender_id              INTEGER REFERENCES mail_senders(id)
compress_override           BOOLEAN                 -- NULL = inherit from template
encrypt_override            BOOLEAN                 -- NULL = inherit from template
encrypt_password_override   VARCHAR(255)
created_by                  INTEGER
updated_by                  INTEGER
created_at                  TIMESTAMP
updated_at                  TIMESTAMP
```

**task_email_config_groups** - Task Email Configuration Recipient Group Association Table
```sql
id                  SERIAL PRIMARY KEY
email_config_id     INTEGER REFERENCES task_email_configs(id) ON DELETE CASCADE
group_id            INTEGER REFERENCES email_recipient_groups(id) ON DELETE CASCADE
usage               VARCHAR(10) DEFAULT 'to'  -- to/cc
created_at          TIMESTAMP
```

#### 6.2.5 Execution Records

**execution_logs** - Execution Log Table
```sql
id                  SERIAL PRIMARY KEY
task_id             INTEGER REFERENCES report_tasks(id) NOT NULL
status              VARCHAR(20) DEFAULT 'pending'  -- pending/running/success/failed/cancelled
start_time          TIMESTAMP
end_time            TIMESTAMP
rows_processed      INTEGER DEFAULT 0
file_path           VARCHAR(500)
file_size           INTEGER  -- bytes
error_message       TEXT
triggered_by        VARCHAR(50)  -- schedule/manual/api
triggered_by_user   INTEGER
created_at          TIMESTAMP
updated_at          TIMESTAMP
```

#### 6.2.6 Email Configuration

**email_recipients** - Email Recipient Table
```sql
id              SERIAL PRIMARY KEY
name            VARCHAR(100) NOT NULL
email           VARCHAR(255) UNIQUE NOT NULL
department      VARCHAR(100)
is_active       BOOLEAN DEFAULT TRUE
created_by      INTEGER
updated_by      INTEGER
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

**email_recipient_groups** - Email Recipient Group Table
```sql
id              SERIAL PRIMARY KEY
name            VARCHAR(100) UNIQUE NOT NULL
description     TEXT
default_usage   VARCHAR(10) DEFAULT 'to'  -- to/cc/both, default usage
is_active       BOOLEAN DEFAULT TRUE
created_by      INTEGER
updated_by      INTEGER
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

**recipient_group_members** - Recipient Group Member Association Table (Many-to-Many)
```sql
group_id        INTEGER REFERENCES email_recipient_groups(id)
recipient_id    INTEGER REFERENCES email_recipients(id)
PRIMARY KEY (group_id, recipient_id)
```

**mail_templates** - Mail Template Table
```sql
id                  SERIAL PRIMARY KEY
name                VARCHAR(100) UNIQUE NOT NULL
description         TEXT
subject             VARCHAR(255) NOT NULL
body                TEXT NOT NULL
compress_enabled    BOOLEAN DEFAULT FALSE
compress_format     VARCHAR(10) DEFAULT 'zip'  -- zip compression format
encrypt_enabled     BOOLEAN DEFAULT FALSE
encrypt_password    VARCHAR(255)  -- Can be stored encrypted
encrypt_hint        TEXT
created_by          INTEGER
updated_by          INTEGER
created_at          TIMESTAMP
updated_at          TIMESTAMP
```

**mail_senders** - Mail Sender Table
```sql
id                          SERIAL PRIMARY KEY
name                        VARCHAR(100) UNIQUE NOT NULL
email                       VARCHAR(255) NOT NULL
display_name                VARCHAR(255)
reply_to                    VARCHAR(255)
smtp_host                   VARCHAR(255) NOT NULL
smtp_port                   INTEGER DEFAULT 587
smtp_username               VARCHAR(255)
smtp_password_encrypted     TEXT  -- AES-256-GCM Encrypted
use_tls                     BOOLEAN DEFAULT TRUE
is_default                  BOOLEAN DEFAULT FALSE
is_active                   BOOLEAN DEFAULT TRUE
remark                      TEXT  -- Remarks
created_by                  INTEGER
updated_by                  INTEGER
created_at                  TIMESTAMP
updated_at                  TIMESTAMP
```

#### 6.2.7 Review Logs

**review_logs** - Review Log Table
```sql
id              SERIAL PRIMARY KEY
resource_type   VARCHAR(20) NOT NULL  -- script_version/task
resource_id     INTEGER NOT NULL
action          VARCHAR(20) NOT NULL  -- submit/approve/reject
actor_id        INTEGER REFERENCES users(id) NOT NULL
comment         TEXT
old_status      VARCHAR(50)
new_status      VARCHAR(50)
created_at      TIMESTAMP
updated_at      TIMESTAMP
```

### 6.3 Index Design

```sql
-- User Table
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- Data Source Table
CREATE INDEX idx_datasources_name ON datasources(name);

-- Script Table
CREATE INDEX idx_scripts_name ON scripts(name);
CREATE INDEX idx_scripts_report_period ON scripts(report_period);
CREATE INDEX idx_scripts_target_department ON scripts(target_department);

-- Script Version Table
CREATE INDEX idx_script_versions_script_id ON script_versions(script_id);
CREATE INDEX idx_script_versions_status ON script_versions(status);

-- Task Table
CREATE INDEX idx_tasks_status ON report_tasks(status);
CREATE INDEX idx_tasks_script_id ON report_tasks(script_id);

-- Execution Log Table
CREATE INDEX idx_execution_logs_task_id ON execution_logs(task_id);
CREATE INDEX idx_execution_logs_status ON execution_logs(status);
CREATE INDEX idx_execution_logs_start_time ON execution_logs(start_time);

-- Review Log Table
CREATE INDEX idx_review_logs_resource ON review_logs(resource_type, resource_id);
CREATE INDEX idx_review_logs_action ON review_logs(action);
CREATE INDEX idx_review_logs_actor_id ON review_logs(actor_id);
```

## 7. API Design

### 7.1 RESTful Standards

ARDS follows RESTful API design standards:

**URL Design**:
- Base Path: `/api/v1`
- Resource Naming: Use plural nouns (`/datasources`, `/tasks`, `/executions`)
- Hierarchy Relationships: `/tasks/{id}/execute` (Execution operations under a task)

**HTTP Methods**:
- `GET`: Query resources (list, details)
- `POST`: Create resources, trigger operations
- `PUT`: Update resources (full update)
- `PATCH`: Partial update
- `DELETE`: Delete resources

**Response Format**:

**Note**: In the actual implementation, FastAPI directly returns data objects, without the `{success: true, data: ...}` wrapper.

```json
// Successful Response - Directly returns data object
{
  "id": 1,
  "name": "Sample Task",
  "status": "active"
}

// Successful Response - Paginated List
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 20
}

// Error Response - FastAPI Standard Format
{
  "detail": "Error description"
}

// Error Response - 422 Validation Error
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

**Status Codes**:
- `200 OK`: Success
- `201 Created`: Created successfully
- `400 Bad Request`: Parameter error
- `401 Unauthorized`: Unauthenticated
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Data validation failed
- `500 Internal Server Error`: Server error

### 7.2 Authentication Mechanism

**Authentication Flow Sequence Diagram:**

```mermaid
sequenceDiagram
    autonumber
    participant U as 👤 User
    participant F as 🌐 Frontend
    participant B as ⚙️ Backend
    participant D as 💾 Database

    Note over U,D: Login Process
    U->>F: Input username/password
    F->>B: POST /api/v1/auth/login
    B->>D: Query user information
    D-->>B: User record
    B->>B: Bcrypt password verification
    B->>B: Generate JWT Token
    B-->>F: {access_token, user}
    F->>F: Store Token (localStorage)
    F-->>U: Login successful, redirect to homepage

    Note over U,D: API Request Flow
    U->>F: Click function button
    F->>B: GET /api/v1/tasks<br/>Authorization: Bearer {token}
    B->>B: Verify JWT Token
    B->>B: Check role permissions
    B->>D: Query data
    D-->>B: Data result
    B-->>F: {items: [...], total: 100, page: 1, page_size: 20}
    F-->>U: Render page data
```

**JWT Bearer Token Authentication**:

1. **Login** (`POST /api/v1/auth/login`):
   ```json
   // Request
   {
     "username": "admin",
     "password": "password"
   }
   
   // Response
   {
     "success": true,
     "data": {
       "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
       "token_type": "bearer",
       "user": {
         "id": 1,
         "username": "admin",
         "email": "admin@bank.com",
         "roles": ["admin"]
       }
     }
   }
   ```

2. **Using Token**:
   ```http
   GET /api/v1/tasks
   Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   ```

3. **Token Expiration**: Automatically expires after 60 minutes, requires re-login.

### 7.3 Main API Endpoints

#### 7.3.1 Authentication Interfaces (`/api/v1/auth`)

| Method | Path      | Description                            | Permissions        |
| ------ | --------- | -------------------------------------- | ------------------ |
| POST   | `/login`  | User login, returns JWT Token          | Public             |
| POST   | `/logout` | User logout                            | Authenticated User |
| GET    | `/me`     | Get current logged-in user information | Authenticated User |

#### 7.3.2 Data Source Interfaces (`/api/v1/datasources`)

| Method | Path               | Description                                           | Permissions |
| ------ | ------------------ | ----------------------------------------------------- | ----------- |
| GET    | `/`                | Get data source list (supports pagination, filtering) | Operator+   |
| POST   | `/`                | Create data source                                    | Operator+   |
| GET    | `/{id}`            | Get data source details                               | Operator+   |
| PUT    | `/{id}`            | Update data source                                    | Operator+   |
| DELETE | `/{id}`            | Delete data source                                    | Operator+   |
| POST   | `/test-connection` | Test connection for unsaved data source               | Operator+   |
| POST   | `/{id}/test`       | Test connection for saved data source                 | Operator+   |

#### 7.3.3 SQL Script Interfaces (`/api/v1/scripts`)

| Method | Path             | Description                                                  | Permissions |
| ------ | ---------------- | ------------------------------------------------------------ | ----------- |
| GET    | `/`              | Get script list (supports filtering by report period, department) | Operator+   |
| POST   | `/`              | Create script                                                | Operator+   |
| GET    | `/{id}`          | Get script details                                           | Operator+   |
| PUT    | `/{id}`          | Update script                                                | Operator+   |
| DELETE | `/{id}`          | Delete script                                                | Operator+   |
| GET    | `/{id}/versions` | Get script version list                                      | Operator+   |
| POST   | `/{id}/versions` | Create new version                                           | Operator+   |
| POST   | `/{id}/validate` | Validate SQL syntax for specified script                     | Operator+   |

#### 7.3.4 Report Task Interfaces (`/api/v1/tasks`)

| Method | Path               | Description              | Permissions |
| ------ | ------------------ | ------------------------ | ----------- |
| GET    | `/stats`           | Get task statistics      | Executor+   |
| GET    | `/`                | Get task list            | Executor+   |
| POST   | `/`                | Create task              | Operator+   |
| GET    | `/{id}`            | Get task details         | Executor+   |
| PUT    | `/{id}`            | Update task              | Operator+   |
| DELETE | `/{id}`            | Delete task              | Operator+   |
| POST   | `/{id}/execute`    | Manually execute task    | Executor+   |
| POST   | `/{id}/submit`     | Submit task for approval | Operator+   |
| POST   | `/{id}/approve`    | Approve task             | Reviewer+   |
| POST   | `/{id}/reject`     | Reject task              | Reviewer+   |
| POST   | `/{id}/activate`   | Activate task            | Operator+   |
| POST   | `/{id}/deactivate` | Deactivate task          | Operator+   |

#### 7.3.5 Execution History Interfaces (`/api/v1/executions`)

| Method | Path             | Description                    | Permissions |
| ------ | ---------------- | ------------------------------ | ----------- |
| GET    | `/`              | Get execution history list     | All Users   |
| GET    | `/{id}`          | Get execution details          | All Users   |
| GET    | `/{id}/download` | Download execution result file | All Users   |
| POST   | `/{id}/retry`    | Retry failed task              | Operator+   |

#### 7.3.6 Recipient Interfaces (`/api/v1/recipients`)

| Method | Path    | Description           | Permissions |
| ------ | ------- | --------------------- | ----------- |
| GET    | `/`     | Get recipient list    | All Users   |
| POST   | `/`     | Create recipient      | Operator+   |
| GET    | `/{id}` | Get recipient details | All Users   |
| PUT    | `/{id}` | Update recipient      | Operator+   |
| DELETE | `/{id}` | Delete recipient      | Operator+   |

#### 7.3.7 Recipient Group Interfaces (`/api/v1/recipient-groups`)

| Method | Path    | Description                 | Permissions |
| ------ | ------- | --------------------------- | ----------- |
| GET    | `/`     | Get recipient group list    | All Users   |
| POST   | `/`     | Create recipient group      | Operator+   |
| GET    | `/{id}` | Get recipient group details | All Users   |
| PUT    | `/{id}` | Update recipient group      | Operator+   |
| DELETE | `/{id}` | Delete recipient group      | Operator+   |

#### 7.3.8 Mail Template Interfaces (`/api/v1/mail-templates`)

| Method | Path    | Description               | Permissions |
| ------ | ------- | ------------------------- | ----------- |
| GET    | `/`     | Get mail template list    | All Users   |
| POST   | `/`     | Create mail template      | Operator+   |
| GET    | `/{id}` | Get mail template details | All Users   |
| PUT    | `/{id}` | Update mail template      | Operator+   |
| DELETE | `/{id}` | Delete mail template      | Operator+   |

#### 7.3.9 Mail Sender Interfaces (`/api/v1/mail-senders`)

| Method | Path    | Description        | Permissions |
| ------ | ------- | ------------------ | ----------- |
| GET    | `/`     | Get sender list    | Operator+   |
| POST   | `/`     | Create sender      | Admin       |
| GET    | `/{id}` | Get sender details | Operator+   |
| PUT    | `/{id}` | Update sender      | Admin       |
| DELETE | `/{id}` | Delete sender      | Admin       |

#### 7.3.10 Review Interfaces

**Note**: In the actual implementation, review interfaces are distributed among resource routes, not in an independent `/api/v1/review` route.

**Script Version Review** (`/api/v1/scripts`):
| Method | Path                                         | Description            | Permissions |
| ------ | -------------------------------------------- | ---------------------- | ----------- |
| POST   | `/{script_id}/versions/{version_id}/approve` | Approve script version | Reviewer+   |
| POST   | `/{script_id}/versions/{version_id}/reject`  | Reject script version  | Reviewer+   |

**Task Review** (`/api/v1/tasks`):
| Method | Path                   | Description           | Permissions |
| ------ | ---------------------- | --------------------- | ----------- |
| POST   | `/{id}/approve`        | Approve task          | Reviewer+   |
| POST   | `/{id}/reject`         | Reject task           | Reviewer+   |
| POST   | `/{id}/approve-delete` | Approve task deletion | Reviewer+   |
| POST   | `/{id}/reject-delete`  | Reject task deletion  | Reviewer+   |

**Review Log Query** (`/api/v1/review`):
| Method | Path       | Description             | Permissions |
| ------ | ---------- | ----------------------- | ----------- |
| GET    | `/scripts` | Get pending script list | Reviewer+   |
| GET    | `/tasks`   | Get pending task list   | Reviewer+   |
| GET    | `/actors`  | Get reviewer list       | Reviewer+   |
| GET    | `/logs`    | Get review log list     | Reviewer+   |

#### 7.3.11 User Management Interfaces (`/api/v1/users`)

| Method | Path          | Description       | Permissions |
| ------ | ------------- | ----------------- | ----------- |
| GET    | `/`           | Get user list     | Admin       |
| POST   | `/`           | Create user       | Admin       |
| GET    | `/{id}`       | Get user details  | Admin       |
| PUT    | `/{id}`       | Update user       | Admin       |
| DELETE | `/{id}`       | Delete user       | Admin       |
| PUT    | `/{id}/roles` | Update user roles | Admin       |

#### 7.3.12 Role Management Interfaces (`/api/v1/roles`)

| Method | Path          | Description                  | Permissions |
| ------ | ------------- | ---------------------------- | ----------- |
| GET    | `/`           | Get role list                | Admin       |
| POST   | `/`           | Create role                  | Admin       |
| GET    | `/{id}/menus` | Get role menu permissions    | Admin       |
| PUT    | `/{id}/menus` | Update role menu permissions | Admin       |

## 8. Security Architecture

### 8.1 Authentication (JWT)

**JWT Token Structure**:
```json
{
  "header": {
    "alg": "HS256",
    "typ": "JWT"
  },
  "payload": {
    "sub": "1",           // User ID
    "username": "admin",
    "exp": 1702345678     // Expiration time (Unix timestamp)
  },
  "signature": "..."
}
```

**Configuration**:
- Signature Algorithm: HS256 (symmetric encryption)
- Secret Key: Read from environment variable `SECRET_KEY`
- Expiration Time: 60 minutes (configurable `ACCESS_TOKEN_EXPIRE_MINUTES`)

**Implementation**:
```python
from jose import jwt

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=60)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")

def verify_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except JWTError:
        raise AuthenticationError("Invalid token")
```

### 8.2 Password Encryption (Bcrypt)

**User Password Storage**:
- Uses Bcrypt one-way hashing algorithm
- Automatically generates salt
- Irreversible decryption, can only be verified via comparison

**Implementation**:
```python
import bcrypt

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )
```

### 8.3 Database Credential Encryption (AES-256-GCM)

**Data Source Password Encryption**:
- Algorithm: AES-256-GCM (Galois/Counter Mode)
- Key Length: 256 bits (32 bytes)
- Authenticated Encryption: Provides confidentiality and integrity guarantees
- Nonce: 96-bit random number (generated new each encryption)

**Storage Format**:
```
Base64( Nonce[12 bytes] + Ciphertext + AuthTag )
```

**Implementation**:
```python
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os, base64

def encrypt_password(password: str) -> str:
    key = get_encryption_key()  # Read 32-byte key from environment variable
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, password.encode('utf-8'), None)
    encrypted = nonce + ciphertext
    return base64.b64encode(encrypted).decode('utf-8')

def decrypt_password(encrypted_password: str) -> str:
    key = get_encryption_key()
    aesgcm = AESGCM(key)
    encrypted = base64.b64decode(encrypted_password)
    nonce = encrypted[:12]
    ciphertext = encrypted[12:]
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode('utf-8')
```

### 8.4 SQL Security Validation

**Blacklist Keywords** (Forbidden SQL operations):
```python
BLACKLIST_KEYWORDS = [
    'DROP', 'TRUNCATE', 'ALTER', 'GRANT', 'REVOKE',
    'UPDATE', 'DELETE', 'INSERT', 'CREATE', 'REPLACE',
    'MERGE', 'RENAME', 'COMMENT', 'EXEC', 'EXECUTE',
    'CALL', 'DO', 'HANDLER', 'LOAD', 'IMPORT'
]
```

**Allowlist Rules**:
- SQL must start with `SELECT` or `WITH` (CTE)
- Forbid multi-statement execution (semicolon-separated)
- Automatically remove SQL comments (`--` and `/* */`)
- Automatically inject LIMIT/TOP restrictions (prevent querying oversized result sets)

**Validation Process**:
```python
def validate_sql(sql: str) -> Tuple[bool, str]:
    # 1. Remove comments
    sql_clean = remove_sql_comments(sql)

    # 2. Check blacklist keywords
    for keyword in BLACKLIST_KEYWORDS:
        if re.search(r'\b' + keyword + r'\b', sql_clean, re.IGNORECASE):
            return False, f"Forbidden keyword: {keyword}"

    # 3. Check if starts with SELECT/WITH
    if not sql_clean.strip().upper().startswith(('SELECT', 'WITH')):
        return False, "Query must start with SELECT or WITH"

    # 4. Check multi-statements
    if len(sql_clean.strip().rstrip(';').split(';')) > 1:
        return False, "Multiple statements not allowed"

    return True, ""
```

**LIMIT Injection**:
```python
def inject_limit(sql: str, max_rows: int, db_type: str) -> str:
    if db_type in ['mysql', 'postgresql']:
        return f"{sql} LIMIT {max_rows}"
    elif db_type == 'sqlserver':
        return re.sub(r'(SELECT\s+)', f'\\1TOP {max_rows} ', sql, flags=re.IGNORECASE)
    elif db_type == 'oracle':
        return f"{sql} FETCH FIRST {max_rows} ROWS ONLY"
```

### 8.5 Role-Based Access Control (RBAC)

**Permission Model Explanation**:

ARDS adopts a **dual-track permission model**:

1. **Super Admin (is_superuser)**: Field in user table, has all permissions, bypasses role checks.
2. **RBAC Roles**: Granular permission control based on the role table.

```python
# Super Admin Check - Only checks is_superuser field
def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_superuser:
        raise HTTPException(status_code=403, detail="Permission denied")
    return current_user

# RBAC Role Check - Checks role table via User.has_role()
def require_reviewer(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_reviewer:
        raise HTTPException(status_code=403, detail="Permission denied")
    return current_user
```

**Role Definitions**:

| Role         | Permission Description                                       |
| ------------ | ------------------------------------------------------------ |
| **Admin**    | System Administrator, has all permissions (user management, role management, system settings) |
| **Reviewer** | Reviewer, can approve scripts and tasks, can execute tasks   |
| **Operator** | Operator, can create/edit data sources, scripts, tasks, can execute tasks |
| **Executor** | Executor, can only view and execute tasks, cannot create/edit |

**Permission Matrix**:

| Feature          | Admin | Reviewer | Operator | Executor |
| ---------------- | ----- | -------- | -------- | -------- |
| User Management  | ✅     | ❌        | ❌        | ❌        |
| Role Management  | ✅     | ❌        | ❌        | ❌        |
| System Settings  | ✅     | ❌        | ❌        | ❌        |
| Data Source CRUD | ✅     | ❌        | ✅        | ❌        |
| Script CRUD      | ✅     | ❌        | ✅        | ❌        |
| Task CRUD        | ✅     | ❌        | ✅        | ❌        |
| Script Approval  | ✅     | ✅        | ❌        | ❌        |
| Task Approval    | ✅     | ✅        | ❌        | ❌        |
| Task Execution   | ✅     | ✅        | ✅        | ✅        |
| Task View        | ✅     | ✅        | ✅        | ✅        |

**Implementation**:
```python
# Role Check Decorator
def require_role(required_role: RoleType):
    def checker(user: User = Depends(get_current_user)):
        if not user.has_role(required_role) and not user.is_admin:
            raise PermissionDenied()
        return user
    return checker

# Usage Example
@router.post("/datasources", dependencies=[Depends(require_role(RoleType.OPERATOR))])
async def create_datasource(...):
    ...
```

## 9. Scheduling System

### 9.1 APScheduler Integration

**Scheduler Configuration**:

**Note**: The current implementation uses `MemoryJobStore()`, storing job information in memory. Redis configuration exists but is not actually used.

```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.memory import MemoryJobStore

scheduler = AsyncIOScheduler(
    jobstores={"default": MemoryJobStore()},  # Uses memory storage, not Redis
    job_defaults={
        "coalesce": True,        # Coalesce missed executions
        "max_instances": 1,      # Maximum 1 instance per task
        "misfire_grace_time": 60 # Grace time for missed triggers
    }
)
```

**Future Optimization Direction**: Consider using Redis for job information persistence to support multi-instance deployment and scheduler recovery after service restart.

**Lifecycle Management**:
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # On startup
    await init_db()
    await job_manager.start()  # Load all enabled tasks

    yield

    # On shutdown
    await job_manager.shutdown()
    await close_db()
```

### 9.2 Cron Expression Support

**Standard Cron Format**:
```
* * * * *
│ │ │ │ │
│ │ │ │ └── Day of week (0-6, 0 = Sunday)
│ │ │ └──── Month (1-12)
│ │ └────── Day of month (1-31)
│ └──────── Hour (0-23)
└────────── Minute (0-59)
```

**Common Examples**:
| Expression    | Description                                  |
| ------------- | -------------------------------------------- |
| `0 9 * * *`   | Execute daily at 9:00 AM                     |
| `0 */2 * * *` | Execute every 2 hours                        |
| `0 9 * * 1`   | Execute every Monday at 9:00 AM              |
| `0 9 1 * *`   | Execute on the 1st of every month at 9:00 AM |
| `0 0 1 1,7 *` | Execute semi-annually (January 1, July 1)    |

**Parsing & Validation**:
```python
from apscheduler.triggers.cron import CronTrigger

def add_task_job(task_id: int, cron_expression: str):
    trigger = CronTrigger.from_crontab(cron_expression)
    scheduler.add_job(
        execute_task,
        trigger=trigger,
        id=f"task_{task_id}",
        args=[task_id]
    )
```

### 9.3 Task Execution Flow

```mermaid
flowchart TD
    START(["⏰ Trigger"])
    START --> |"Cron schedule / Manual trigger"| LOAD

    subgraph LOAD["1️⃣ Load Task Configuration"]
        L1["ReportTask + Script + DataSource"]
        L1B["Prioritizes bound approved version via script_version_id"]
        L2["EmailConfig + Recipients + MailTemplate"]
    end

    LOAD --> LOG

    subgraph LOG["2️⃣ Create Execution Log"]
        LOG1["status = RUNNING"]
        LOG2["start_time = now()"]
    end

    LOG --> PARAM

    subgraph PARAM["3️⃣ SQL Parameter Resolution"]
        P1["Replace ${today}, ${yesterday} etc. variables"]
    end

    PARAM --> VALIDATE

    subgraph VALIDATE["4️⃣ SQL Security Validation"]
        V1["Blacklist keyword check"]
        V2["Inject LIMIT restrictions"]
    end

    VALIDATE --> QUERY

    subgraph QUERY["5️⃣ Execute Database Query (Streaming)"]
        Q1["Batch read chunk_size=1000"]
        Q2["Real-time write to Excel/CSV"]
    end

    QUERY --> FILE

    subgraph FILE["6️⃣ Generate Report File"]
        F1["report_{task_id}_{timestamp}.xlsx"]
    end

    FILE --> UPDATE

    subgraph UPDATE["7️⃣ Update Execution Log"]
        U1["status = SUCCESS / FAILED"]
        U2["end_time = now()"]
        U3["rows_processed, file_path, file_size"]
    end

    UPDATE --> CHECK{{"Email Configuration?"}}

    CHECK -->|"Yes"| EMAIL
    CHECK -->|"No"| DONE

    subgraph EMAIL["8️⃣ Send Email Notification"]
        E1["Generate subject and body based on template"]
        E2["ZIP compression + password encryption"]
        E3["Send to recipient groups"]
    end

    EMAIL --> DONE(["✅ Complete"])

    style START fill:#e3f2fd
    style DONE fill:#e8f5e9
    style CHECK fill:#fff3e0
```

**Version Binding Mechanism**:

Task execution prioritizes the SQL version bound via `ReportTask.script_version_id`, ensuring the executed SQL is a reviewed and secure version. This is a crucial safeguard for bank compliance requirements.

- If `script_version_id` is set, use that version's SQL.
- If not set, use the script's current version (`Script.current_version`).
- Only versions with status `APPROVED` can be bound and executed.

**Core Code**:
```python
async def execute_task(task_id: int, trigger_type: str = "SCHEDULED"):
    async with AsyncSessionLocal() as db:
        # 1. Load task
        task = await db.get(ReportTask, task_id)

        # Get bound script version (prioritize script_version_id)
        if task.script_version_id:
            script_version = await db.get(ScriptVersion, task.script_version_id)
            sql_content = script_version.sql_content
        else:
            sql_content = task.script.current_version.sql_content

        # 2. Create execution log
        execution = ExecutionLog(
            task_id=task_id,
            status=ExecutionStatus.RUNNING,
            start_time=datetime.utcnow(),
            triggered_by=trigger_type
        )
        db.add(execution)
        await db.commit()

        try:
            # 3. Resolve SQL parameters
            sql = resolve_parameters(sql_content)

            # 4. Validate SQL
            is_valid, error = validate_sql(sql)
            if not is_valid:
                raise ValueError(f"Invalid SQL: {error}")

            # 5. Inject LIMIT
            sql = inject_limit(sql, task.max_rows, task.datasource.type)

            # 6. Execute query + generate file
            executor = DatabaseExecutor(...)
            generator = ExcelGenerator(file_path)

            row_count = 0
            async for batch in executor.execute_query_stream(sql):
                if not columns:
                    columns = batch[0].keys()
                    await generator.write_header(columns)
                await generator.write_rows(batch)
                row_count += len(batch)

            await generator.close()

            # 7. Update execution log
            execution.status = ExecutionStatus.SUCCESS
            execution.end_time = datetime.utcnow()
            execution.rows_processed = row_count
            execution.file_path = file_path
            await db.commit()

            # 8. Send email
            if task.email_config.is_enabled:
                await send_notification(task, execution)

        except Exception as e:
            execution.status = ExecutionStatus.FAILED
            execution.error_message = str(e)
            await db.commit()
```

## 10. Frontend Architecture

### 10.1 Directory Structure

```
frontend/src/
├── api/                          # API Call Wrappers
│   ├── client.ts                # Axios Instance Configuration (Interceptors)
│   ├── auth.ts                  # Authentication API
│   ├── datasource.ts            # Data Source API
│   ├── script.ts                # Script API
│   ├── task.ts                  # Task API
│   ├── execution.ts             # Execution History API
│   ├── recipient.ts             # Recipient API
│   ├── recipientGroup.ts        # Recipient Group API
│   ├── mailTemplate.ts          # Mail Template API
│   ├── mailSender.ts            # Mail Sender API
│   ├── user.ts                  # User Management API
│   └── role.ts                  # Role Management API
├── components/
│   ├── common/                  # Common Components
│   │   ├── PageHeader.tsx       # Page Header
│   │   ├── FilterBar.tsx        # Filter Bar
│   │   ├── StatusTag.tsx        # Status Tag
│   │   └── TypeTag.tsx          # Type Tag
│   ├── layout/                  # Layout Components
│   │   ├── MainLayout.tsx       # Main Layout (Sidebar + Top Bar)
│   │   ├── Header.tsx           # Top Navigation Bar
│   │   └── Sidebar.tsx          # Sidebar Menu
│   ├── providers/               # Context Providers
│   │   └── I18nProvider.tsx     # Internationalization Provider
│   └── script/                  # Script-related Components
│       └── SqlEditor.tsx        # Monaco SQL Editor
├── pages/                       # Page Components
│   ├── auth/
│   │   └── Login.tsx            # Login Page
│   ├── dashboard/
│   │   └── index.tsx            # Dashboard
│   ├── datasource/
│   │   ├── List.tsx             # Data Source List
│   │   ├── Create.tsx           # Create Data Source
│   │   └── Edit.tsx             # Edit Data Source
│   ├── script/
│   │   ├── List.tsx             # Script List
│   │   ├── Create.tsx           # Create Script
│   │   └── Edit.tsx             # Edit Script
│   ├── task/
│   │   ├── List.tsx             # Task List
│   │   ├── Create.tsx           # Create Task
│   │   └── Detail.tsx           # Task Details
│   ├── execution/
│   │   ├── List.tsx             # Execution History List
│   │   └── Detail.tsx           # Execution Details
│   ├── recipient/
│   │   ├── List.tsx             # Recipient List
│   │   └── Form.tsx             # Recipient Form
│   ├── recipient-group/
│   │   ├── List.tsx             # Recipient Group List
│   │   └── Form.tsx             # Recipient Group Form
│   ├── mail-template/
│   │   ├── List.tsx             # Mail Template List
│   │   └── Form.tsx             # Mail Template Form
│   ├── mail-sender/
│   │   ├── List.tsx             # Mail Sender List
│   │   └── Form.tsx             # Mail Sender Form
│   ├── review/
│   │   ├── ScriptReview.tsx     # Script Review
│   │   └── TaskReview.tsx       # Task Review
│   ├── user/
│   │   ├── UserList.tsx         # User List
│   │   └── UserForm.tsx         # User Form
│   ├── role/
│   │   ├── RoleList.tsx         # Role List
│   │   └── MenuPermissions.tsx  # Menu Permissions Configuration
│   └── settings/
│       ├── Smtp.tsx             # SMTP Settings
│       └── System.tsx           # System Settings
├── stores/                      # Zustand State Management
│   └── userStore.ts             # User State (user, token, roles)
├── types/                       # TypeScript Type Definitions
│   ├── common.ts                # Common Types
│   ├── datasource.ts            # Data Source Types
│   ├── script.ts                # Script Types
│   ├── task.ts                  # Task Types
│   └── user.ts                  # User Types
├── i18n/                        # Internationalization
│   ├── index.ts                 # i18next Configuration
│   └── locales/
│       ├── en/                  # English Translations
│       │   ├── common.json
│       │   ├── datasource.json
│       │   ├── script.json
│       │   └── task.json
│       └── zh/                  # Chinese Translations
│           ├── common.json
│           ├── datasource.json
│           ├── script.json
│           └── task.json
├── styles/                      # Style Files
│   └── index.css                # Global Styles
├── utils/                       # Utility Functions
│   ├── format.ts                # Formatting Utilities
│   └── validators.ts            # Validation Utilities
├── App.tsx                      # Main App Component (Routing Configuration)
├── main.tsx                     # App Entry Point
└── vite-env.d.ts                # Vite Type Declarations
```

### 10.2 Component Design

#### 10.2.1 Layout Components

**MainLayout.tsx** - Main Layout:
```tsx
<Layout style={{ minHeight: '100vh' }}>
  <Header />                    {/* Top Navigation Bar */}
  <Layout>
    <Sidebar />                 {/* Sidebar Menu */}
    <Layout.Content>
      <Outlet />                {/* Router Outlet */}
    </Layout.Content>
  </Layout>
</Layout>
```

**Sidebar.tsx** - Sidebar:
- Dynamic Menu: Displays different menu items based on user role.
- Icon + Text Navigation.
- Supports Expand/Collapse.

**Header.tsx** - Top Bar:
- Logo.
- Language Switch (Chinese/English).
- User Information + Dropdown Menu (Change Password, Logout).

#### 10.2.2 Common Components

**PageHeader.tsx** - Page Header:
```tsx
<PageHeader title="Data Source Management" extra={[
  <Button key="create">New Data Source</Button>
]} />
```

**FilterBar.tsx** - Filter Bar:
```tsx
<FilterBar onSearch={handleSearch}>
  <Input placeholder="Search Name" />
  <Select placeholder="Status" />
</FilterBar>
```

**StatusTag.tsx** - Status Tag:
```tsx
<StatusTag status="active" />    // Green
<StatusTag status="inactive" />  // Gray
<StatusTag status="pending" />   // Orange
```

#### 10.2.3 Business Components

**SqlEditor.tsx** - SQL Editor:
- Based on Monaco Editor.
- Syntax Highlighting (SQL).
- Auto-Completion.
- Format Button (sql-formatter).
- Parameter Hints.

### 10.3 State Management (Zustand)

**userStore.ts** - User State:
```typescript
interface UserState {
  user: User | null;
  token: string | null;
  setUser: (user: User) => void;
  setToken: (token: string) => void;
  logout: () => void;
  initFromStorage: () => void;
  hasRole: (role: RoleType) => boolean;
  isAdmin: () => boolean;
  isReviewer: () => boolean;
  isOperator: () => boolean;
  isExecutor: () => boolean;
}

export const useUserStore = create<UserState>((set, get) => ({
  user: null,
  token: null,

  setUser: (user) => {
    set({ user });
    localStorage.setItem('user', JSON.stringify(user));
  },

  setToken: (token) => {
    set({ token });
    localStorage.setItem('access_token', token);
  },

  logout: () => {
    set({ user: null, token: null });
    localStorage.removeItem('user');
    localStorage.removeItem('access_token');
  },

  hasRole: (role) => {
    const user = get().user;
    return user?.roles?.some(r => r.name === role) ?? false;
  },

  isAdmin: () => get().hasRole('admin'),
  isReviewer: () => get().hasRole('reviewer') || get().isAdmin(),
  isOperator: () => get().hasRole('operator') || get().isAdmin(),
  isExecutor: () => {
    const { hasRole } = get();
    return hasRole('executor') || hasRole('operator') ||
           hasRole('reviewer') || hasRole('admin');
  }
}));
```

**Usage Example**:
```tsx
function TaskList() {
  const { isOperator, isExecutor } = useUserStore();

  return (
    <div>
      {isOperator() && <Button>Create Task</Button>}
      {isExecutor() && <Button>Execute Task</Button>}
    </div>
  );
}
```

### 10.4 Routing Design

**App.tsx** - Route Configuration:
```tsx
<BrowserRouter>
  <Routes>
    <Route path="/login" element={<Login />} />

    <Route path="/" element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
      <Route index element={<Navigate to="/dashboard" />} />
      <Route path="dashboard" element={<Dashboard />} />

      {/* Data Sources - Operator+ */}
      <Route path="datasources" element={
        <RoleProtectedRoute requiredRole="operator">
          <DataSourceList />
        </RoleProtectedRoute>
      } />

      {/* Tasks - Executor+ can view, Operator+ can create */}
      <Route path="tasks" element={
        <RoleProtectedRoute requiredRole="executor">
          <TaskList />
        </RoleProtectedRoute>
      } />
      <Route path="tasks/create" element={
        <RoleProtectedRoute requiredRole="operator">
          <CreateTask />
        </RoleProtectedRoute>
      } />

      {/* Review - Reviewer+ */}
      <Route path="review/tasks" element={
        <RoleProtectedRoute requiredRole="reviewer">
          <TaskReview />
        </RoleProtectedRoute>
      } />

      {/* User Management - Admin */}
      <Route path="users" element={
        <RoleProtectedRoute requiredRole="admin">
          <UserList />
        </RoleProtectedRoute>
      } />
    </Route>
  </Routes>
</BrowserRouter>
```

**ProtectedRoute** - Authentication Protection:
```tsx
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { token } = useUserStore();
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
};
```

**RoleProtectedRoute** - Role Protection:
```tsx
const RoleProtectedRoute: React.FC<{
  children: React.ReactNode;
  requiredRole: 'executor' | 'operator' | 'reviewer' | 'admin';
}> = ({ children, requiredRole }) => {
  const { hasRole, isAdmin } = useUserStore();

  if (isAdmin()) return <>{children}</>;

  const roleHierarchy = {
    'executor': ['executor', 'operator', 'reviewer', 'admin'],
    'operator': ['operator', 'reviewer', 'admin'],
    'reviewer': ['reviewer', 'admin'],
    'admin': ['admin'],
  };

  const hasAccess = roleHierarchy[requiredRole].some(role => hasRole(role));

  if (!hasAccess) {
    return <Navigate to="/dashboard" replace />;
  }

  return <>{children}</>;
};
```

### 10.5 Internationalization (i18next)

**Configuration** (i18n/index.ts):
```typescript
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';

// Import language modules (each language has multiple namespace JSON files)
import enCommon from './locales/en/common.json';
import enDatasource from './locales/en/datasource.json';
import enScript from './locales/en/script.json';
import enTask from './locales/en/task.json';
// ... other namespaces

import zhCommon from './locales/zh/common.json';
import zhDatasource from './locales/zh/datasource.json';
import zhScript from './locales/zh/script.json';
import zhTask from './locales/zh/task.json';
// ... other namespaces

i18n
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    resources: {
      en: {
        common: enCommon,
        datasource: enDatasource,
        script: enScript,
        task: enTask,
        // ... other namespaces
      },
      zh: {
        common: zhCommon,
        datasource: zhDatasource,
        script: zhScript,
        task: zhTask,
        // ... other namespaces
      }
    },
    fallbackLng: 'zh',
    defaultNS: 'common',
    interpolation: {
      escapeValue: false
    }
  });

export default i18n;
```

**Usage Example**:
```tsx
import { useTranslation } from 'react-i18next';

function TaskList() {
  // Using namespaces, multiple namespaces can be specified
  const { t } = useTranslation('task');
  const { t: tCommon, i18n } = useTranslation('common');

  return (
    <div>
      <h1>{t('list.title')}</h1>
      <Button onClick={() => i18n.changeLanguage('en')}>
        {tCommon('actions.switchLanguage')}
      </Button>
    </div>
  );
}
```

**Translation File Example** (locales/zh/task.json):
```json
{
  "list": {
    "title": "Report Tasks",
    "createButton": "Create Task"
  },
  "form": {
    "name": "Task Name",
    "description": "Task Description",
    "script": "SQL Script"
  },
  "status": {
    "draft": "Draft",
    "pending_approval": "Pending Approval",
    "active": "Active",
    "rejected": "Rejected",
    "inactive": "Inactive",
    "pending_delete": "Pending Deletion"
  },
  "actions": {
    "create": "Create Task",
    "edit": "Edit Task",
    "execute": "Execute Task"
  }
}
```

## 11. Secondary Development Guide

### 11.1 Development Environment Setup

#### 11.1.1 Prerequisites

- **Operating System**: Windows / macOS / Linux
- **Python**: 3.9+
- **Node.js**: 16+
- **PostgreSQL**: 15+
- **Redis**: 7+ (Optional, currently unused)

#### 11.1.2 Backend Environment

```bash
# 1. Clone code
git clone <repository-url>
cd self_service/backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env file, configure database connection etc.

# 5. Database migration
alembic upgrade head

# 6. Start development server
uvicorn app.main:app --reload --port 8000
```

#### 11.1.3 Frontend Environment

```bash
# 1. Enter frontend directory
cd self_service/frontend

# 2. Install dependencies
npm install

# 3. Configure API address (if needed)
# Edit src/api/client.ts baseURL

# 4. Start development server
npm run dev
```

#### 11.1.4 Docker Deployment (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

### 11.2 Adding a New API

#### Step 1: Define Data Model (models/)

```python
# backend/app/models/new_feature.py
from sqlalchemy import Column, Integer, String, Boolean
from app.models.base import Base, TimestampMixin

class NewFeature(Base, TimestampMixin):
    __tablename__ = "new_features"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255))
    is_active = Column(Boolean, default=True)
```

#### Step 2: Create Database Migration

```bash
# Generate migration script
alembic revision --autogenerate -m "add new feature table"

# Execute migration
alembic upgrade head
```

#### Step 3: Define Pydantic Schema (schemas/)

```python
# backend/app/schemas/new_feature.py
from pydantic import BaseModel

class NewFeatureBase(BaseModel):
    name: str
    description: str | None = None
    is_active: bool = True

class NewFeatureCreate(NewFeatureBase):
    pass

class NewFeatureUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None

class NewFeatureResponse(NewFeatureBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

#### Step 4: Create API Route (api/v1/)

```python
# backend/app/api/v1/new_features.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api.deps import get_db, get_current_user
from app.models.new_feature import NewFeature
from app.schemas.new_feature import NewFeatureCreate, NewFeatureResponse

router = APIRouter(prefix="/new-features", tags=["New Features"])

@router.get("/", response_model=list[NewFeatureResponse])
async def list_features(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(NewFeature))
    return result.scalars().all()

@router.post("/", response_model=NewFeatureResponse)
async def create_feature(
    feature: NewFeatureCreate,
    db: AsyncSession = Depends(get_db),
    user = Depends(get_current_user)
):
    db_feature = NewFeature(**feature.dict())
    db.add(db_feature)
    await db.commit()
    await db.refresh(db_feature)
    return db_feature

@router.get("/{id}", response_model=NewFeatureResponse)
async def get_feature(id: int, db: AsyncSession = Depends(get_db)):
    feature = await db.get(NewFeature, id)
    if not feature:
        raise HTTPException(status_code=404, detail="Feature not found")
    return feature
```

#### Step 5: Register Route (api/v1/router.py)

```python
# backend/app/api/v1/router.py
from app.api.v1.new_features import router as new_features_router

api_router.include_router(new_features_router)
```

#### Step 6: Add Internationalization (i18n/locales/)

```json
// backend/app/i18n/locales/zh.json
{
  "new_feature": {
    "created": "Feature created successfully",
    "not_found": "Feature not found"
  }
}

// backend/app/i18n/locales/en.json
{
  "new_feature": {
    "created": "Feature created successfully",
    "not_found": "Feature not found"
  }
}
```

### 11.3 Adding a New Page

#### Step 1: Define TypeScript Types (types/)

```typescript
// frontend/src/types/newFeature.ts
export interface NewFeature {
  id: number;
  name: string;
  description?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface NewFeatureCreate {
  name: string;
  description?: string;
  is_active?: boolean;
}
```

#### Step 2: Create API Client (api/)

```typescript
// frontend/src/api/newFeature.ts
import client from './client';
import { NewFeature, NewFeatureCreate } from '../types/newFeature';

export const newFeatureApi = {
  list: () => client.get<NewFeature[]>('/new-features'),

  create: (data: NewFeatureCreate) =>
    client.post<NewFeature>('/new-features', data),

  get: (id: number) =>
    client.get<NewFeature>(`/new-features/${id}`),

  update: (id: number, data: Partial<NewFeatureCreate>) =>
    client.put<NewFeature>(`/new-features/${id}`, data),

  delete: (id: number) =>
    client.delete(`/new-features/${id}`)
};
```

#### Step 3: Create Page Component (pages/)

```tsx
// frontend/src/pages/new-feature/List.tsx
import React, { useEffect, useState } from 'react';
import { Table, Button, Space, message } from 'antd';
import { useNavigate } from 'react-router-dom';
import { newFeatureApi } from '../../api/newFeature';
import { NewFeature } from '../../types/newFeature';

const NewFeatureList: React.FC = () => {
  const navigate = useNavigate();
  const [features, setFeatures] = useState<NewFeature[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadFeatures();
  }, []);

  const loadFeatures = async () => {
    setLoading(true);
    try {
      const response = await newFeatureApi.list();
      setFeatures(response.data.data);
    } catch (error) {
      message.error('Failed to load');
    } finally {
      setLoading(false);
    }
  };

  const columns = [
    { title: 'ID', dataIndex: 'id', key: 'id' },
    { title: 'Name', dataIndex: 'name', key: 'name' },
    { title: 'Description', dataIndex: 'description', key: 'description' },
    {
      title: 'Actions',
      key: 'action',
      render: (_, record) => (
        <Space>
          <Button onClick={() => navigate(`/new-features/edit/${record.id}`)}>
            Edit
          </Button>
        </Space>
      )
    }
  ];

  return (
    <div>
      <Button type="primary" onClick={() => navigate('/new-features/create')}>
        New
      </Button>
      <Table
        dataSource={features}
        columns={columns}
        loading={loading}
        rowKey="id"
      />
    </div>
  );
};

export default NewFeatureList;
```

#### Step 4: Add Route (App.tsx)

```tsx
// frontend/src/App.tsx
import NewFeatureList from './pages/new-feature/List';
import NewFeatureForm from './pages/new-feature/Form';

// Add to Routes
<Route path="new-features" element={<NewFeatureList />} />
<Route path="new-features/create" element={<NewFeatureForm />} />
<Route path="new-features/edit/:id" element={<NewFeatureForm />} />
```

#### Step 5: Add Internationalization Translations (i18n/)

```json
// frontend/src/i18n/locales/zh/newFeature.json
{
  "title": "New Feature Management",
  "create": "Create New Feature",
  "edit": "Edit Feature",
  "name": "Name",
  "description": "Description"
}
```

### 11.4 Extending Scheduling Types

#### Scenario: Add Monthly Execution on Specific Day (15th of the Month)

#### Step 1: Extend Cron Expression Validation

```python
# backend/app/core/cron_utils.py
def validate_monthly_schedule(day_of_month: int, hour: int, minute: int) -> str:
    """
    Generate Cron expression for monthly specific date

    Args:
        day_of_month: Day of month (1-31)
        hour: Hour (0-23)
        minute: Minute (0-59)

    Returns:
        Cron expression string
    """
    if not 1 <= day_of_month <= 31:
        raise ValueError("day_of_month must be between 1 and 31")
    if not 0 <= hour <= 23:
        raise ValueError("hour must be between 0 and 23")
    if not 0 <= minute <= 59:
        raise ValueError("minute must be between 0 and 59")

    return f"{minute} {hour} {day_of_month} * *"

# Usage Example
cron_expr = validate_monthly_schedule(15, 9, 0)  # Monthly on 15th at 09:00
# Result: "0 9 15 * *"
```

#### Step 2: Add Task Scheduling Configuration Options

```python
# backend/app/models/schedule.py
from sqlalchemy import Column, String, Integer

class ScheduleType(str, enum.Enum):
    CRON = "cron"           # Custom Cron Expression
    DAILY = "daily"         # Daily
    WEEKLY = "weekly"       # Weekly
    MONTHLY = "monthly"     # Monthly Specific Date
    QUARTERLY = "quarterly" # Quarterly

class TaskSchedule(Base, TimestampMixin):
    # ... existing fields ...
    schedule_type = Column(Enum(ScheduleType), default=ScheduleType.CRON)
    day_of_month = Column(Integer, nullable=True)  # Date for monthly scheduling
```

#### Step 3: Create Database Migration

```bash
alembic revision --autogenerate -m "add schedule type"
alembic upgrade head
```

#### Step 4: Update Task Creation API

```python
# backend/app/api/v1/tasks.py
from app.core.cron_utils import validate_monthly_schedule

@router.post("/")
async def create_task(task_data: TaskCreate, db: AsyncSession = Depends(get_db)):
    # ... existing logic ...

    # If monthly scheduling, generate Cron expression
    if task_data.schedule.schedule_type == ScheduleType.MONTHLY:
        cron_expression = validate_monthly_schedule(
            day_of_month=task_data.schedule.day_of_month,
            hour=task_data.schedule.hour,
            minute=task_data.schedule.minute
        )
        schedule.cron_expression = cron_expression
```

#### Step 5: Update Frontend Form

```tsx
// frontend/src/pages/task/Create.tsx
const [scheduleType, setScheduleType] = useState<string>('cron');

<Form.Item label="Schedule Type">
  <Select value={scheduleType} onChange={setScheduleType}>
    <Select.Option value="cron">Custom Cron</Select.Option>
    <Select.Option value="daily">Daily</Select.Option>
    <Select.Option value="weekly">Weekly</Select.Option>
    <Select.Option value="monthly">Monthly</Select.Option>
  </Select>
</Form.Item>

{scheduleType === 'monthly' && (
  <>
    <Form.Item label="Date" name="day_of_month">
      <InputNumber min={1} max={31} />
    </Form.Item>
    <Form.Item label="Time" name="time">
      <TimePicker format="HH:mm" />
    </Form.Item>
  </>
)}

{scheduleType === 'cron' && (
  <Form.Item label="Cron Expression" name="cron_expression">
    <Input placeholder="0 9 * * *" />
  </Form.Item>
)}
```

### 11.5 Frequently Asked Questions

#### Q1: How to modify JWT expiration time?

Edit `backend/app/config.py`:
```python
ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
```

#### Q2: How to add support for new database types?

1. Add new enum value in `DatabaseType` in `backend/app/models/datasource.py`.
2. Implement corresponding connection and query methods in `backend/app/executor/database_executor.py`.
3. Update type definitions in `frontend/src/types/datasource.ts`.
4. Create database migration script.

#### Q3: How to customize email template variables?

1. Edit the `_send_notification()` method in `backend/app/scheduler/job_manager.py`.
2. Add new variables to template context:
```python
template_vars = {
    'task_name': task.name,
    'execution_time': execution.start_time,
    'row_count': execution.rows_processed,
    'custom_var': 'custom_value'  # New variable
}
body = template.render(template_vars)
```

#### Q4: How to add file upload functionality?

```python
# backend/app/api/v1/upload.py
from fastapi import File, UploadFile

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    contents = await file.read()
    # Process file
    return {"filename": file.filename, "size": len(contents)}
```

#### Q5: How to optimize large data query performance?

1. Adjust streaming query `chunk_size` (default 1000):
```python
# backend/app/executor/database_executor.py
async for batch in executor.execute_query_stream(sql, chunk_size=5000):
    ...
```

2. Use database indexes to optimize queries.
3. Enable query result caching (Redis - pending implementation).

## 12. Appendices

### 12.1 Common Command Quick Reference

```bash
# Backend
uvicorn app.main:app --reload --port 8000
alembic upgrade head
alembic revision --autogenerate -m "description"
python -m pytest tests/

# Frontend
npm run dev
npm run build
npm run preview

# Docker
docker-compose up -d
docker-compose logs -f backend
docker-compose down
docker-compose exec backend alembic upgrade head
```

### 12.2 Environment Variable Configuration Example

```bash
# .env
DATABASE_URL=postgresql+asyncpg://ards:password@localhost:5432/ards
REDIS_URL=redis://localhost:6379/0  # Optional, currently unused
SECRET_KEY=your-secret-key-change-in-production
ENCRYPTION_KEY=your-32-byte-encryption-key!!!
ACCESS_TOKEN_EXPIRE_MINUTES=60
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=reports@bank.com
SMTP_PASSWORD=smtp_password
SMTP_FROM_EMAIL=reports@bank.com
SMTP_FROM_NAME=ARDS Report System
REPORT_FILES_PATH=./reports
DEFAULT_MAX_ROWS=50000
DEFAULT_QUERY_TIMEOUT=300
```

### 12.3 Database ER Diagram (Mermaid)

```mermaid
erDiagram
    User ||--o{ Role : "has many"
    User ||--o{ DataSource : "creates"
    DataSource ||--o{ Script : "has many"
    Script ||--o{ ScriptVersion : "has many"
    Script ||--o{ ReportTask : "has many"
    ReportTask ||--|| TaskSchedule : "has one"
    ReportTask ||--|| TaskEmailConfig : "has one"
    ReportTask ||--o{ ExecutionLog : "has many"
    TaskEmailConfig ||--o{ EmailRecipientGroup : "uses"
    TaskEmailConfig ||--|| MailTemplate : "uses"
    EmailRecipientGroup ||--o{ EmailRecipient : "contains"
    User ||--o{ ReviewLog : "creates"
```

### 12.4 Reference Resources

- **FastAPI Official Documentation**: https://fastapi.tiangolo.com/
- **React Official Documentation**: https://react.dev/
- **Ant Design Documentation**: https://ant.design/
- **SQLAlchemy Documentation**: https://docs.sqlalchemy.org/
- **APScheduler Documentation**: https://apscheduler.readthedocs.io/
- **Monaco Editor**: https://microsoft.github.io/monaco-editor/

---

