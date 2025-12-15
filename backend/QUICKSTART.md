# ARDS Backend - Quick Start Guide

## Prerequisites

- Python 3.10 or higher
- PostgreSQL 14 or higher
- Git

## 5-Minute Setup

### Step 1: Clone and Navigate
```bash
cd /mnt/d/work_other_idea/cursor/self_service/backend
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv

# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set Up Database
```bash
# Create PostgreSQL database
createdb ards

# Or using psql:
psql -U postgres -c "CREATE DATABASE ards;"
```

### Step 5: Configure Environment
```bash
cp .env.example .env
```

Edit `.env` and set at minimum:
```env
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5432/ards
SECRET_KEY=your-secret-key-min-32-characters-long
ENCRYPTION_KEY=exactly-32-characters-for-aes!!
```

### Step 6: Run Database Migrations
```bash
alembic upgrade head
```

### Step 7: Start the Server
```bash
python -m app.main
```

Visit: http://localhost:8000/docs

## Verify Installation

### Check Health Endpoint
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "ARDS Backend",
  "version": "1.0.0"
}
```

### Access API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Next Steps

### Create Initial User (Manual SQL for now)
```sql
-- Connect to database
psql -U postgres -d ards

-- Create admin role
INSERT INTO roles (name, description, created_at, updated_at)
VALUES ('admin', 'Administrator', NOW(), NOW());

-- Create admin user (password: admin123)
-- Hash generated using: passlib.hash.bcrypt.hash("admin123")
INSERT INTO users (username, email, password_hash, full_name, is_active, is_superuser, created_at, updated_at)
VALUES ('admin', 'admin@bank.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5yvPp9.5/X5UO', 'System Admin', true, true, NOW(), NOW());

-- Link user to role
INSERT INTO user_roles (user_id, role_id)
SELECT u.id, r.id FROM users u, roles r WHERE u.username = 'admin' AND r.name = 'admin';
```

### Test DataSource Creation (Using Python)
```python
import asyncio
from app.database import AsyncSessionLocal
from app.models.datasource import DataSource, DatabaseType
from app.core.security import encrypt_password

async def create_test_datasource():
    async with AsyncSessionLocal() as session:
        ds = DataSource(
            name="Test MySQL",
            type=DatabaseType.MYSQL,
            host="localhost",
            port=3306,
            database="testdb",
            username="testuser",
            password_encrypted=encrypt_password("testpass"),
            description="Test database connection",
            is_active=True
        )
        session.add(ds)
        await session.commit()
        print(f"Created DataSource: {ds.id}")

asyncio.run(create_test_datasource())
```

## Development Mode

### Run with Auto-Reload
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Enable Debug Logging
Edit `.env`:
```env
LOG_LEVEL=DEBUG
```

## Common Issues

### Issue: "ModuleNotFoundError: No module named 'app'"
**Solution**: Make sure you're in the `backend` directory and virtual environment is activated.

### Issue: "Connection refused" on database
**Solution**:
1. Check PostgreSQL is running: `pg_isready`
2. Verify DATABASE_URL in `.env`
3. Check PostgreSQL is listening: `netstat -an | grep 5432`

### Issue: "Encryption error"
**Solution**: Ensure ENCRYPTION_KEY in `.env` is exactly 32 characters.

### Issue: Alembic can't connect
**Solution**:
1. Check DATABASE_URL in `.env`
2. Verify `alembic.ini` has correct connection string
3. Test connection: `psql $DATABASE_URL`

## Database Commands

### Create Migration
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations
```bash
alembic upgrade head
```

### Rollback Migration
```bash
alembic downgrade -1
```

### View Migration History
```bash
alembic history
```

### Reset Database (DANGER)
```bash
dropdb ards
createdb ards
alembic upgrade head
```

## Testing

### Run Tests (when implemented)
```bash
pytest
```

### Run with Coverage
```bash
pytest --cov=app --cov-report=html
```

### Test Individual Module
```bash
pytest tests/test_security.py
```

## Production Checklist

Before deploying to production:

- [ ] Change SECRET_KEY and ENCRYPTION_KEY
- [ ] Set DATABASE_URL to production database
- [ ] Configure SMTP settings
- [ ] Set CORS allowed origins
- [ ] Enable HTTPS only
- [ ] Set up database backups
- [ ] Configure logging destination
- [ ] Set up monitoring/alerts
- [ ] Review security settings
- [ ] Test with production-like data volume

## Useful Commands

### Database Shell
```bash
psql -U postgres -d ards
```

### Python Shell with App Context
```python
python
>>> from app.database import AsyncSessionLocal
>>> from app.models import *
>>> from app.core import *
```

### Check Database Tables
```sql
\dt
```

### View Table Structure
```sql
\d datasources
```

### Count Records
```sql
SELECT COUNT(*) FROM datasources;
```

## Configuration Reference

### Required Environment Variables
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing key (min 32 chars)
- `ENCRYPTION_KEY` - AES encryption key (exactly 32 chars)

### Optional Environment Variables
- `REDIS_URL` - Redis connection (for caching)
- `SMTP_*` - Email configuration
- `REPORT_FILES_PATH` - Report storage location
- `DEFAULT_MAX_ROWS` - Query result limit (default: 50000)
- `DEFAULT_QUERY_TIMEOUT` - Query timeout seconds (default: 300)

## Support

### API Documentation
- Interactive API: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

### Logs
Check application logs for errors:
```bash
# If running directly
python -m app.main

# If using uvicorn
uvicorn app.main:app --log-level debug
```

### Database Logs
Check PostgreSQL logs:
```bash
# Linux
tail -f /var/log/postgresql/postgresql-14-main.log

# Mac
tail -f /usr/local/var/log/postgres.log
```

## What's Working

✅ Database models and migrations
✅ Configuration management
✅ Security (encryption, JWT, validation)
✅ SQL validation and sanitization
✅ Parameter resolution
✅ Database executors (streaming)
✅ Excel/CSV generators (streaming)
✅ Email sender
✅ API schemas
✅ Exception handling
✅ Health check endpoint

## What's Next (Needs Implementation)

⏳ API routes (Agent 2)
⏳ Authentication middleware (Agent 2)
⏳ Task execution service (Agent 2)
⏳ Frontend (Agent 3)
⏳ Scheduler integration
⏳ File cleanup service

## Quick Reference

### Import Paths
```python
from app.config import settings
from app.database import AsyncSessionLocal, get_db
from app.models import DataSource, Script, ReportTask
from app.schemas import DataSourceCreate, ScriptCreate
from app.core.security import encrypt_password, hash_password
from app.core.sql_validator import validate_sql
from app.core.parameter_resolver import resolve_parameters
from app.executor.database_executor import DatabaseExecutor
from app.executor.excel_generator import ExcelGenerator
```

### Example: Create DataSource
```python
from app.core.security import encrypt_password

datasource_data = {
    "name": "Production DB",
    "type": "postgresql",
    "host": "db.example.com",
    "port": 5432,
    "database": "prod",
    "username": "readonly",
    "password_encrypted": encrypt_password("secret123")
}
```

### Example: Validate SQL
```python
from app.core.sql_validator import validate_sql

is_valid, error = validate_sql("SELECT * FROM users")
if is_valid:
    print("SQL is safe")
else:
    print(f"Invalid: {error}")
```

### Example: Resolve Parameters
```python
from app.core.parameter_resolver import resolve_parameters

sql = "SELECT * FROM transactions WHERE date = '${today}'"
resolved = resolve_parameters(sql)
# Result: SELECT * FROM transactions WHERE date = '2025-12-07'
```

---

**You're all set! Start building amazing automated reports! 🚀**
