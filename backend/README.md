# ARDS Backend - Automated Report Distribution System

FastAPI backend for the Automated Report Distribution System (ARDS).

## Features

- **Multi-Database Support**: MySQL, PostgreSQL, Oracle, SQL Server
- **Script Management**: Version-controlled SQL scripts
- **Report Tasks**: Scheduled and on-demand report generation
- **Security**: AES-256-GCM encryption for credentials, JWT authentication
- **Streaming**: Memory-efficient large dataset handling
- **Email Integration**: Automated report distribution via SMTP
- **Audit Logging**: Comprehensive activity tracking

## Project Structure

```
backend/
├── app/
│   ├── api/              # API routes (to be implemented)
│   ├── core/             # Core functionality
│   │   ├── exceptions.py      # Custom exceptions
│   │   ├── security.py        # Encryption, JWT, password hashing
│   │   ├── sql_validator.py   # SQL validation and sanitization
│   │   └── parameter_resolver.py  # Date parameter resolution
│   ├── executor/         # Execution engines
│   │   ├── database_executor.py   # Multi-DB query executor
│   │   ├── excel_generator.py     # Streaming Excel generation
│   │   ├── csv_generator.py       # Streaming CSV generation
│   │   └── email_sender.py        # SMTP email sender
│   ├── models/           # SQLAlchemy models
│   │   ├── datasource.py
│   │   ├── script.py
│   │   ├── task.py
│   │   ├── schedule.py
│   │   ├── email_config.py
│   │   ├── execution.py
│   │   ├── user.py
│   │   └── audit.py
│   ├── schemas/          # Pydantic schemas
│   │   ├── common.py
│   │   ├── datasource.py
│   │   ├── script.py
│   │   └── task.py
│   ├── config.py         # Configuration management
│   ├── database.py       # Database setup
│   └── main.py           # FastAPI application
├── alembic/              # Database migrations
├── requirements.txt      # Python dependencies
└── .env.example          # Environment variables template
```

## Installation

### Prerequisites

- Python 3.10+
- PostgreSQL 14+
- Redis (optional, for caching)

### Setup

1. **Clone the repository**

2. **Create virtual environment**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database**
```bash
# Create database
createdb ards

# Run migrations
alembic upgrade head
```

6. **Start the server**
```bash
python -m app.main
# or
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000

## Configuration

Key environment variables in `.env`:

- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT signing key (min 32 chars)
- `ENCRYPTION_KEY`: AES-256 encryption key (exactly 32 bytes)
- `SMTP_*`: Email configuration
- `DEFAULT_MAX_ROWS`: Maximum rows per query (default: 50000)
- `DEFAULT_QUERY_TIMEOUT`: Query timeout in seconds (default: 300)

## Security Features

### Password Encryption
Database credentials are encrypted using **AES-256-GCM**:
- 256-bit key for strong encryption
- GCM mode provides authentication
- Random nonce per encryption

### SQL Validation
Queries are validated to prevent dangerous operations:
- Blacklist: DROP, TRUNCATE, ALTER, UPDATE, DELETE, INSERT, etc.
- Only SELECT and WITH (CTEs) allowed
- No multiple statements

### Parameter Resolution
Safe date parameter substitution:
- `${today}` - Current date
- `${yesterday}` - Previous day
- `${month_begin}` - First day of current month
- `${month_end}` - Last day of current month
- `${last_month_begin}` - First day of last month
- `${last_month_end}` - Last day of last month
- `${yyyyMMdd}` - Current date in yyyyMMdd format

## API Endpoints

### Health Check
```
GET /health
GET /
```

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### (API routes to be implemented)
- `/api/v1/datasources` - DataSource management
- `/api/v1/scripts` - Script management
- `/api/v1/tasks` - Report task management
- `/api/v1/executions` - Execution logs
- `/api/v1/users` - User management

## Database Models

### DataSource
Stores database connection configurations with encrypted passwords.

### Script & ScriptVersion
Version-controlled SQL scripts. Each update creates a new version.

### ReportTask
Report generation tasks with output format, limits, and timeout settings.

### TaskSchedule
Cron-based scheduling for automated report execution.

### TaskEmailConfig
Email distribution settings with template support.

### ExecutionLog
Tracks all report executions with status, timing, and error details.

### User & Role
User authentication and role-based access control.

### AuditLog
Comprehensive activity logging for security and compliance.

## Streaming Architecture

The system uses streaming to handle large datasets efficiently:

### Database Executor
- Server-side cursors for MySQL
- Prepared statements for PostgreSQL
- Chunked fetching for Oracle
- Constant memory usage regardless of result size

### Excel Generator
- `xlsxwriter` with `constant_memory=True`
- Row-by-row writing
- No full dataset in memory

### CSV Generator
- Async file I/O with `aiofiles`
- Chunked writing
- Minimal memory footprint

## Development

### Running Tests
```bash
pytest
```

### Code Style
```bash
black app/
flake8 app/
```

### Creating Migrations
```bash
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

## Production Deployment

1. **Set secure keys**
   - Generate strong SECRET_KEY and ENCRYPTION_KEY
   - Use environment variables, not .env file

2. **Configure CORS**
   - Update `allow_origins` in `main.py` with specific domains

3. **Database**
   - Use connection pooling
   - Set appropriate `pool_size` and `max_overflow`

4. **SMTP**
   - Use dedicated SMTP server
   - Enable TLS/SSL

5. **File Storage**
   - Use persistent volume for `REPORT_FILES_PATH`
   - Implement cleanup for old reports

6. **Monitoring**
   - Enable logging
   - Set up error tracking (e.g., Sentry)

## License

Proprietary - Banking System
