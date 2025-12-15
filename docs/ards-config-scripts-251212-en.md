# ARDS System Configuration and Script 

## 1. Document Information

| Item            | Content                                            |
| --------------- | -------------------------------------------------- |
| Document Name   | ARDS System Configuration and Script Documentation |
| Version         | 1.0.0                                              |
| Target Audience | System Operations Engineers, Deployment Engineers  |
| System Name     | ARDS - Automated Report Distribution System        |

## 2. System Requirements

### 2.1 Hardware Requirements

| Component | Minimum Configuration | Recommended Configuration |
| --------- | --------------------- | ------------------------- |
| CPU       | 2 Cores               | 4 Cores+                  |
| Memory    | 4GB                   | 8GB+                      |
| Disk      | 50GB                  | 100GB+ SSD                |
| Network   | 100Mbps               | 1Gbps                     |

### 2.2 Software Requirements

#### Docker Deployment (Recommended)
- Docker 20.10+
- Docker Compose 2.x+
- Linux OS (Ubuntu 20.04+, CentOS 8+, RHEL 8+)

#### Standalone Deployment
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+ (Optional, not used in current version)
- Nginx 1.20+ (Production Environment)

## 3. Deployment Architecture

### 3.1 Docker Container Architecture

```
┌─────────────────────────────────────────┐
│           Frontend (Nginx)              │
│         Port: 3008 → 80                 │
│    /usr/share/nginx/html                │
└───────────────┬─────────────────────────┘
                │ HTTP Proxy /api
                ↓
┌─────────────────────────────────────────┐
│        Backend (FastAPI)                │
│         Port: 8001 → 8000               │
│       uvicorn app.main:app              │
│    (Using MemoryJobStore Scheduler)     │
└───┬───────────────────────────┬─────────┘
    │                           │
    ↓                           ↓
┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │   Redis (Optional) │
│  Port: 5433→5432│    │  Port: 7379→6379│
│   Database: ards│    │  Not Used/Reserved │
└─────────────────┘    └─────────────────┘
```

> **Note**: The current system version uses memory storage (MemoryJobStore) for the scheduler. Redis is an optional component reserved for future extensions (e.g., distributed task queue, caching, etc.).

### 3.2 Network Configuration

- **Frontend**: Accesses Backend via Nginx reverse proxy.
- **Backend**: Connects directly to PostgreSQL and Redis (container network).
- **External Access**:
  - Frontend: http://localhost:3008
  - Backend API: http://localhost:8001
  - Database: localhost:5433
  - Redis: localhost:7379

### 3.3 Port Mapping

| Service    | Container Port | Host Port | Description         |
| ---------- | -------------- | --------- | ------------------- |
| Frontend   | 80             | 3008      | Nginx HTTP Service  |
| Backend    | 8000           | 8001      | FastAPI Application |
| PostgreSQL | 5432           | 5433      | Database Service    |
| Redis      | 6379           | 7379      | Cache Service       |

> Note: Non-standard ports are used to avoid conflicts with existing local services.

## 4. Environment Variable Configuration

### 4.1 Backend Environment Variables (backend/.env)

Create the environment variable file:
```bash
cd backend
cp .env.example .env
```

Detailed configuration items:

| Variable Name               | Description                          | Default Value                                               | Required | Implementation Status | Example                                     |
| --------------------------- | ------------------------------------ | ----------------------------------------------------------- | -------- | --------------------- | ------------------------------------------- |
| **Database Configuration**  |                                      |                                                             |          |                       |                                             |
| DATABASE_URL                | PostgreSQL connection string         | postgresql+asyncpg://ards:ards_password@localhost:5432/ards | Yes      | ✅ Implemented         | postgresql+asyncpg://user:pass@db:5432/ards |
| **Cache Configuration**     |                                      |                                                             |          |                       |                                             |
| REDIS_URL                   | Redis connection string              | redis://localhost:6379/0                                    | No       | ⚪ Read but Not Used   | redis://redis:6379/0                        |
| **Security Configuration**  |                                      |                                                             |          |                       |                                             |
| SECRET_KEY                  | JWT signing key (>=32 characters)    | change-this-secret-key                                      | Yes      | ✅ Implemented         | ef3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8           |
| ENCRYPTION_KEY              | AES-256 encryption key (32 bytes)    | change-this-32-byte-key-here!!!                             | Yes      | ✅ Implemented         | your-32-byte-key-for-aes-encr!              |
| ACCESS_TOKEN_EXPIRE_MINUTES | JWT expiration time (minutes)        | 60                                                          | No       | ✅ Implemented         | 60                                          |
| REFRESH_TOKEN_EXPIRE_DAYS   | Refresh token expiration time (days) | 7                                                           | No       | 🔵 Planned             | 7                                           |
| **Email Configuration**     |                                      |                                                             |          |                       |                                             |
| SMTP_HOST                   | SMTP server address                  | smtp.example.com                                            | No       | ✅ Implemented         | smtp.gmail.com                              |
| SMTP_PORT                   | SMTP port                            | 587                                                         | No       | ✅ Implemented         | 587 (TLS) or 465 (SSL)                      |
| SMTP_USER                   | SMTP username                        | -                                                           | No       | ✅ Implemented         | reports@bank.com                            |
| SMTP_PASSWORD               | SMTP password                        | -                                                           | No       | ✅ Implemented         | your-smtp-password                          |
| SMTP_FROM_EMAIL             | Sender email address                 | reports@bank.com                                            | No       | ✅ Implemented         | noreply@bank.com                            |
| SMTP_FROM_NAME              | Sender display name                  | ARDS Report System                                          | No       | ✅ Implemented         | Report System                               |
| SMTP_USE_TLS                | Enable TLS                           | true                                                        | No       | 🔵 Planned             | true                                        |
| **File Storage**            |                                      |                                                             |          |                       |                                             |
| REPORT_FILES_PATH           | Report file storage path             | /app/reports                                                | No       | ✅ Implemented         | /app/reports                                |
| REPORT_RETENTION_DAYS       | File retention period (days)         | 30                                                          | No       | 🔵 Planned             | 30                                          |
| **Query Limits**            |                                      |                                                             |          |                       |                                             |
| DEFAULT_MAX_ROWS            | Default maximum query rows           | 50000                                                       | No       | ✅ Implemented         | 50000                                       |
| DEFAULT_QUERY_TIMEOUT       | Query timeout (seconds)              | 300                                                         | No       | ✅ Implemented         | 300                                         |
| **Logging Configuration**   |                                      |                                                             |          |                       |                                             |
| LOG_LEVEL                   | Log level                            | INFO                                                        | No       | 🔵 Planned             | INFO / DEBUG / WARNING                      |

> **Configuration Status Legend**:
> - ✅ **Implemented**: Variable is read and used in the code.
> - ⚪ **Read but Not Used**: Variable is defined and read in `config.py`, but the current code **does not actually use it**:
>   - `REDIS_URL`: Read into `settings.REDIS_URL`, but the current scheduler uses memory storage (MemoryJobStore). Redis is optional and reserved for future extensions.
> - 🔵 **Planned/Not Implemented**: Variable is defined in `.env.example`, but the current code **does not read it**, indicating a planned feature:
>   - `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token functionality not implemented; currently only access tokens are used.
>   - `SMTP_USE_TLS`: Email sending uses the `use_tls` field from the `mail_sender` database table, not this environment variable.
>   - `REPORT_RETENTION_DAYS`: Automatic file cleanup not implemented; manual cleanup or scheduled cleanup via crontab is required.
>   - `LOG_LEVEL`: Log level is hardcoded to INFO in the code; modifying this environment variable will not take effect.
> - To enable these features, modifications to the `backend/app/config.py` configuration class and corresponding logic implementation are required.

#### Production Environment Configuration Example:

```bash
# Database
# Notes:
# 1. Password must match POSTGRES_PASSWORD in docker-compose.yml
# 2. Use service name "db" as the hostname within Docker containers; use "localhost" on the host machine.
# 3. Special characters in passwords require URL encoding (e.g., @ becomes %40, # becomes %23).
DATABASE_URL=postgresql+asyncpg://ards:ards_password_change_in_production@db:5432/ards

# Redis (Optional, not used in current version)
REDIS_URL=redis://redis:6379/0

# Security - MUST CHANGE for production
SECRET_KEY=ef3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3
ENCRYPTION_KEY=prod-32byte-aes-key-change-it!

# JWT
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# SMTP - Use real mail server
SMTP_HOST=smtp.company.com
SMTP_PORT=587
SMTP_USER=ards-system@bank.com
SMTP_PASSWORD=secure_smtp_password
SMTP_FROM_EMAIL=ards-reports@bank.com
SMTP_FROM_NAME=Bank Report System
SMTP_USE_TLS=true

# File Storage
REPORT_FILES_PATH=/app/reports
REPORT_RETENTION_DAYS=90

# Query Limits
DEFAULT_MAX_ROWS=100000
DEFAULT_QUERY_TIMEOUT=600

# Logging
LOG_LEVEL=INFO
```

### 4.2 Frontend Environment Variables (frontend/.env)

The frontend primarily configures the API proxy via `vite.config.ts`. Typically, no additional environment variables are needed:

```typescript
// frontend/vite.config.ts
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8001',  // Development environment
        changeOrigin: true
      }
    }
  }
})
```

> In production, reverse proxy is configured via Nginx; this configuration is not needed.

### 4.3 Docker Compose Environment Variables

Configure directly in `docker-compose.yml` or use a `.env` file:

```yaml
services:
  db:
    environment:
      POSTGRES_USER: ards
      POSTGRES_PASSWORD: ${DB_PASSWORD:-ards_password_change_in_production}  # Supports environment variable override
      POSTGRES_DB: ards

  backend:
    environment:
      DATABASE_URL: postgresql+asyncpg://ards:${DB_PASSWORD:-ards_password_change_in_production}@db:5432/ards
      SECRET_KEY: ${SECRET_KEY:-change_this_to_a_secure_random_string_in_production}
      ENCRYPTION_KEY: ${ENCRYPTION_KEY:-change_this_32_byte_key_in_prod!}
      # ... other configurations
```

Create a project root `.env` file to override default values:
```bash
# Project root .env
DB_PASSWORD=YourSecureDBPassword123!
SECRET_KEY=your-production-jwt-secret-key-32-chars-min
ENCRYPTION_KEY=your-production-32byte-aes-key!
```

## 5. Docker Deployment Guide

### 5.1 Obtain Code

```bash
# Clone repository
git clone https://github.com/your-org/ards.git
cd ards/self_service

# Or extract release package
tar -xzf ards-v1.0.0.tar.gz
cd ards-v1.0.0
```

### 5.2 Configure Environment Variables

```bash
# 1. Create backend environment variable file
cd backend
cp .env.example .env
vi .env  # Modify configurations according to actual environment

# 2. Create project root directory environment variables (optional)
cd ..
cat > .env <<EOF
DB_PASSWORD=YourSecureDBPassword
SECRET_KEY=YourSecureJWTSecretKey32CharsMin
ENCRYPTION_KEY=YourSecure32ByteAESEncryptionK
EOF
```

### 5.3 Build Images

```bash
# Method 1: Auto-build using Docker Compose
docker-compose build

# Method 2: Build services separately (suitable for updating a single service)
docker-compose build backend
docker-compose build frontend

# Method 3: Rebuild without cache (when significant code changes)
docker-compose build --no-cache
```

### 5.4 Start Services

```bash
# Start all services (background mode)
docker-compose up -d

# Start and view logs
docker-compose up

# Start specific services
docker-compose up -d db redis backend
```

### 5.5 Verify Deployment

#### 5.5.1 Check Container Status
```bash
docker-compose ps

# Expected output:
# NAME              STATUS          PORTS
# ards-backend      Up 2 minutes    0.0.0.0:8001->8000/tcp
# ards-db           Up 2 minutes    0.0.0.0:5433->5432/tcp
# ards-frontend     Up 2 minutes    0.0.0.0:3008->80/tcp
# ards-redis        Up 2 minutes    0.0.0.0:7379->6379/tcp
```

#### 5.5.2 Health Check
```bash
# Backend health check
curl http://localhost:8001/health
# Expected response: {"status":"healthy","service":"ARDS Backend","version":"1.0.0"}

# API documentation
curl http://localhost:8001/docs
# Accessible via browser (Swagger UI)

# Frontend access
curl http://localhost:3008
# Returns HTML page
```

#### 5.5.3 View Logs
```bash
# All service logs
docker-compose logs -f

# Specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Last 100 lines
docker-compose logs --tail=100 backend
```

#### 5.5.4 Database Connection Test
```bash
# Enter database container
docker exec -it ards-db psql -U ards -d ards

# View tables
\dt

# Exit
\q
```

## 6. Database Management

### 6.1 Database Initialization

First-time deployment requires executing database migrations and initializing data. The system supports two initialization methods:

#### 6.1.1 Development Environment (Quick Initialization)

Development environment can use the `Base.metadata.create_all()` method to directly create all table structures:

```python
# init_db() function in backend/app/database.py
# Calls Base.metadata.create_all() to automatically create all tables
# Note: This method does not record migration history and is only suitable for rapid setup in development environments.
```

**Usage**:
```bash
# Start database container
docker-compose up -d db

# init_db() is automatically called on backend code startup
# Or manually execute in Python shell
docker-compose exec backend python -c "from app.database import init_db; import asyncio; asyncio.run(init_db())"
```

This method is suitable for development and debugging but **not recommended for production environments** (cannot track database version change history).

#### 6.1.2 Production Environment (Recommended: Alembic Migrations)

**Strongly recommended** for production environments: use Alembic migrations to manage database versions, enabling version history tracking and rollback support:

```bash
# Method 1: Execute inside container
docker exec -it ards-backend bash
cd /app
alembic upgrade head
python /app/../scripts/init_db.py
exit

# Method 2: Use docker-compose exec (recommended)
docker-compose exec backend alembic upgrade head
docker-compose exec backend python ../scripts/init_db.py
```

> **Explanation**:
> - `alembic upgrade head`: Executes database migration scripts, creates table structures, and records migration version.
> - `init_db.py`: Creates default administrator account (admin/admin123).
> - **Important**: The `init_db.py` script has fixed field name errors from earlier versions, correctly using the `password_hash` field to store encrypted passwords (consistent with the SQLAlchemy model `User.password_hash`).

#### 6.1.3 Comparison of Two Initialization Methods

| Feature                  | create_all() (Development)           | Alembic (Production)                        |
| ------------------------ | ------------------------------------ | ------------------------------------------- |
| Speed                    | Fast                                 | Slower (needs to execute migration scripts) |
| Version Tracking         | ❌ None                               | ✅ Complete migration history                |
| Rollback Support         | ❌ Not supported                      | ✅ Supports version rollback                 |
| Database Synchronization | ⚠️ May be inconsistent with models    | ✅ Ensures consistency                       |
| Applicable Scenarios     | Development debugging, quick testing | Production deployment, version upgrades     |
| Recommendation           | Usable for development environments  | **Mandatory for production environments**   |

### 6.2 Alembic Migration Commands

#### 6.2.1 Execute Migration (Upgrade Database)
```bash
# Upgrade to latest version
docker-compose exec backend alembic upgrade head

# Upgrade to specific version
docker-compose exec backend alembic upgrade <revision_id>

# Upgrade one version
docker-compose exec backend alembic upgrade +1
```

#### 6.2.2 Rollback Migration
```bash
# Rollback to previous version
docker-compose exec backend alembic downgrade -1

# Rollback to specific version
docker-compose exec backend alembic downgrade <revision_id>

# Rollback to initial state
docker-compose exec backend alembic downgrade base
```

#### 6.2.3 View Migration History
```bash
# View current version
docker-compose exec backend alembic current

# View migration history
docker-compose exec backend alembic history

# Detailed history
docker-compose exec backend alembic history --verbose
```

#### 6.2.4 Create New Migration (Development Environment)
```bash
# Auto-generate migration script
docker-compose exec backend alembic revision --autogenerate -m "add new table"

# Manually create empty migration script
docker-compose exec backend alembic revision -m "custom migration"
```

> **Note**: The `sqlalchemy.url` configuration in `backend/alembic.ini` is currently a hardcoded value:
> ```
> sqlalchemy.url = postgresql+asyncpg://ards:password@localhost:5432/ards
> ```
> When actually executing migrations, `alembic/env.py` reads the configuration from the `DATABASE_URL` environment variable and overrides this value. Ensure the environment variable is correctly set or the correct container environment is entered (environment variables are automatically configured inside the container) before executing migrations.

### 6.3 Initial Data Import

#### 6.3.1 Create Administrator Account

Use the `init_db.py` script to create the default administrator account:

```bash
# Use default account (admin/admin123)
docker-compose exec backend python ../scripts/init_db.py

# Custom administrator account (via environment variables)
docker-compose exec -e ADMIN_USER=myadmin \
  -e ADMIN_PASS=SecurePass123! \
  -e ADMIN_EMAIL=admin@bank.com \
  backend python ../scripts/init_db.py
```

> **init_db.py Script Explanation**:
> - Checks if administrator user already exists to avoid duplicate creation.
> - Uses the `password_hash` field to store encrypted passwords (fixed field name errors from earlier versions).
> - Supports custom administrator information via environment variables.
> - Creates a super administrator account by default (is_superuser=True).

#### 6.3.2 Import SQL Data
```bash
# Method 1: Import via container
docker exec -i ards-db psql -U ards -d ards < backup.sql

# Method 2: Use pg_restore
docker exec -i ards-db pg_restore -U ards -d ards < backup.dump

# Method 3: Execute from inside container
docker cp data.sql ards-db:/tmp/
docker exec -it ards-db psql -U ards -d ards -f /tmp/data.sql
```

## 7. Service Management

### 7.1 Start Services
```bash
# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d backend

# Start in dependency order
docker-compose up -d db redis
docker-compose up -d backend
docker-compose up -d frontend
```

### 7.2 Stop Services
```bash
# Stop all services
docker-compose stop

# Stop specific service
docker-compose stop backend

# Stop and remove containers (preserve data volumes)
docker-compose down

# Stop and remove containers and data volumes
docker-compose down -v
```

### 7.3 Restart Services
```bash
# Restart all services
docker-compose restart

# Restart specific service
docker-compose restart backend

# Use provided script (recommended for production)
./scripts/restart-prod.sh
# Interactive menu options:
# 1 - Restart only (configuration changes)
# 2 - Rebuild and restart (code changes, using cache)
# 3 - Full rebuild (major version upgrade, no cache)
```

### 7.4 View Logs
```bash
# View all logs in real-time
docker-compose logs -f

# Specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# View last N lines
docker-compose logs --tail=100 backend

# Show timestamps
docker-compose logs -f -t backend

# Multi-service logs
docker-compose logs -f backend frontend
```

### 7.5 Enter Container
```bash
# Enter backend container
docker-compose exec backend bash

# Enter database container
docker-compose exec db bash
# Or directly enter psql
docker-compose exec db psql -U ards -d ards

# Enter Redis container
docker-compose exec redis redis-cli

# Enter as root user
docker-compose exec -u root backend bash
```

## 8. Nginx Configuration

### 8.1 Reverse Proxy Configuration (frontend/nginx.conf)

```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    # Gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    gzip_min_length 1000;

    # API reverse proxy to backend
    location /api {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        proxy_read_timeout 300s;  # Long query support
    }

    # SPA routing support
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Static resource caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

### 8.2 Production Environment HTTPS Configuration

If external access is needed (outside Docker internal network), it's recommended to configure Nginx on the host machine as an entry gateway:

```nginx
# /etc/nginx/sites-available/ards.conf
server {
    listen 80;
    server_name ards.bank.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name ards.bank.com;

    # SSL certificates
    ssl_certificate /etc/nginx/ssl/ards.crt;
    ssl_certificate_key /etc/nginx/ssl/ards.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Logging
    access_log /var/log/nginx/ards_access.log;
    error_log /var/log/nginx/ards_error.log;

    # Reverse proxy to frontend container
    location / {
        proxy_pass http://localhost:3008;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Client maximum upload size
    client_max_body_size 50M;
}
```

Enable configuration:
```bash
sudo ln -s /etc/nginx/sites-available/ards.conf /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 9. Log Management

### 9.1 Log Locations

#### Docker Container Logs
```bash
# Container standard output logs
docker logs ards-backend
docker logs ards-frontend

# Docker log file location
/var/lib/docker/containers/<container_id>/<container_id>-json.log
```

#### Application Logs
```bash
# Backend logs (inside container)
docker-compose exec backend ls -l /app/logs/

# Report files
docker-compose exec backend ls -l /app/reports/

# Copy logs from container to host
docker cp ards-backend:/app/logs ./backend-logs
docker cp ards-backend:/app/reports ./reports
```

#### Database Logs
```bash
# PostgreSQL logs
docker-compose exec db cat /var/lib/postgresql/data/log/postgresql.log
```

### 9.2 Log Level Configuration

Modify backend log level:
```bash
# Method 1: Environment variable
# backend/.env
LOG_LEVEL=DEBUG  # DEBUG | INFO | WARNING | ERROR | CRITICAL

# Method 2: Docker Compose
services:
  backend:
    environment:
      LOG_LEVEL: DEBUG
```

Modify Nginx access logs:
```nginx
# frontend/nginx.conf
access_log /var/log/nginx/access.log combined;
error_log /var/log/nginx/error.log warn;
```

### 9.3 Log Rotation

#### Docker Log Rotation (Recommended)
```yaml
# docker-compose.yml
services:
  backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

#### System Log Rotation
```bash
# /etc/logrotate.d/ards
/var/log/nginx/ards_*.log {
    daily
    rotate 30
    missingok
    notifempty
    compress
    delaycompress
    sharedscripts
    postrotate
        [ -f /var/run/nginx.pid ] && kill -USR1 `cat /var/run/nginx.pid`
    endscript
}
```

## 10. Backup and Recovery

### 10.1 Database Backup

#### 10.1.1 Full Backup
```bash
# SQL format backup
docker exec ards-db pg_dump -U ards -d ards > ards_backup_$(date +%Y%m%d_%H%M%S).sql

# Custom format backup (recommended, supports parallel restore)
docker exec ards-db pg_dump -U ards -d ards -Fc > ards_backup_$(date +%Y%m%d_%H%M%S).dump

# Directory format backup
docker exec ards-db pg_dump -U ards -d ards -Fd -f /tmp/ards_backup
docker cp ards-db:/tmp/ards_backup ./ards_backup_$(date +%Y%m%d)
```

#### 10.1.2 Scheduled Backup Script
```bash
#!/bin/bash
# /opt/scripts/backup_ards.sh

BACKUP_DIR="/backup/ards/$(date +%Y%m)"
mkdir -p "$BACKUP_DIR"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/ards_${TIMESTAMP}.dump"

# Execute backup
docker exec ards-db pg_dump -U ards -d ards -Fc > "$BACKUP_FILE"

# Compress (optional)
gzip "$BACKUP_FILE"

# Delete backups older than 30 days
find /backup/ards/ -type f -mtime +30 -delete

echo "Backup completed: ${BACKUP_FILE}.gz"
```

Add to crontab:
```bash
# Execute backup daily at 2 AM
0 2 * * * /opt/scripts/backup_ards.sh >> /var/log/ards_backup.log 2>&1
```

### 10.2 Database Recovery

#### 10.2.1 Restore from SQL Backup
```bash
# Drop existing database (optional)
docker exec -it ards-db psql -U ards -c "DROP DATABASE IF EXISTS ards;"
docker exec -it ards-db psql -U ards -c "CREATE DATABASE ards;"

# Restore data
docker exec -i ards-db psql -U ards -d ards < ards_backup_20251212_020000.sql
```

#### 10.2.2 Restore from Dump File
```bash
# Method 1: Direct restore
gunzip -c ards_backup_20251212_020000.dump.gz | \
  docker exec -i ards-db pg_restore -U ards -d ards --clean --if-exists

# Method 2: Parallel restore (faster)
gunzip ards_backup_20251212_020000.dump.gz
docker cp ards_backup_20251212_020000.dump ards-db:/tmp/
docker exec ards-db pg_restore -U ards -d ards -j 4 --clean --if-exists /tmp/ards_backup_20251212_020000.dump
```

### 10.3 File Backup

#### 10.3.1 Report File Backup
```bash
# Backup Docker data volume
docker run --rm \
  -v self_service_report_files:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/reports_$(date +%Y%m%d).tar.gz /data

# Or copy directly from container
docker cp ards-backend:/app/reports ./reports_backup_$(date +%Y%m%d)
tar czf reports_backup_$(date +%Y%m%d).tar.gz reports_backup_$(date +%Y%m%d)
```

#### 10.3.2 Complete Data Volume Backup
```bash
#!/bin/bash
# Backup all data volumes

BACKUP_DIR="/backup/ards-volumes/$(date +%Y%m)"
mkdir -p "$BACKUP_DIR"

# Backup PostgreSQL data
docker run --rm \
  -v self_service_postgres_data:/data \
  -v "$BACKUP_DIR":/backup \
  alpine tar czf /backup/postgres_$(date +%Y%m%d).tar.gz /data

# Backup Redis data
docker run --rm \
  -v self_service_redis_data:/data \
  -v "$BACKUP_DIR":/backup \
  alpine tar czf /backup/redis_$(date +%Y%m%d).tar.gz /data

# Backup report files
docker run --rm \
  -v self_service_report_files:/data \
  -v "$BACKUP_DIR":/backup \
  alpine tar czf /backup/reports_$(date +%Y%m%d).tar.gz /data

echo "Volume backup completed: $BACKUP_DIR"
```

#### 10.3.3 Restore Data Volume
```bash
# Restore PostgreSQL data volume
docker run --rm \
  -v self_service_postgres_data:/data \
  -v /backup/ards-volumes/202512:/backup \
  alpine sh -c "cd / && tar xzf /backup/postgres_20251212.tar.gz"

# Restore report files
docker run --rm \
  -v self_service_report_files:/data \
  -v /backup/ards-volumes/202512:/backup \
  alpine sh -c "cd / && tar xzf /backup/reports_20251212.tar.gz"
```

## 11. Monitoring and Alerting

### 11.1 Health Check

#### 11.1.1 Docker Compose Health Check
```yaml
# Built-in in docker-compose.yml
services:
  db:
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ards"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
```

Check health status:
```bash
docker-compose ps
# View HEALTH column status
```

#### 11.1.2 API Health Check Script
```bash
#!/bin/bash
# /opt/scripts/health_check.sh

BACKEND_URL="http://localhost:8001/health"
FRONTEND_URL="http://localhost:3008"

# Check backend
if curl -f -s "$BACKEND_URL" > /dev/null; then
    echo "Backend: OK"
else
    echo "Backend: FAILED"
    # Send alert
    # send_alert "ARDS Backend is down"
fi

# Check frontend
if curl -f -s "$FRONTEND_URL" > /dev/null; then
    echo "Frontend: OK"
else
    echo "Frontend: FAILED"
    # send_alert "ARDS Frontend is down"
fi
```

#### 11.1.3 Database Connection Monitoring
```bash
# View database active connections
docker exec ards-db psql -U ards -d ards -c "SELECT count(*) FROM pg_stat_activity WHERE datname='ards';"

# View long-running queries
docker exec ards-db psql -U ards -d ards -c "
SELECT pid, now() - query_start AS duration, query
FROM pg_stat_activity
WHERE state = 'active' AND now() - query_start > interval '5 minutes';"
```

### 11.2 Performance Monitoring

#### 11.2.1 Container Resource Usage
```bash
# Real-time monitoring
docker stats

# Specific containers
docker stats ards-backend ards-db

# Single sample
docker stats --no-stream
```

#### 11.2.2 Database Performance
```bash
# Database size
docker exec ards-db psql -U ards -d ards -c "
SELECT pg_size_pretty(pg_database_size('ards'));"

# Table sizes
docker exec ards-db psql -U ards -d ards -c "
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 10;"

# Slow query log (needs to be enabled in postgresql.conf)
# log_min_duration_statement = 1000  # Log queries exceeding 1 second
```

#### 11.2.3 Disk Space Monitoring
```bash
# Host machine disk
df -h

# Docker data volume space
docker system df
docker system df -v

# Cleanup unused resources
docker system prune -a --volumes
```

## 12. Version Upgrade

### 12.1 Upgrade Steps

#### 12.1.1 Preparation
```bash
# 1. Backup data (mandatory)
./scripts/backup_ards.sh

# 2. Check current version
docker exec ards-backend python -c "from app.main import app; print(app.version)"

# 3. Download new version code
git fetch
git log --oneline origin/main ^main  # View changes
```

#### 12.1.2 Upgrade Process
```bash
# 1. Stop services
docker-compose down

# 2. Update code
git pull origin main
# Or extract new version archive

# 3. Check configuration changes
diff backend/.env.example backend/.env
# Update environment variables as indicated

# 4. Rebuild images
docker-compose build --no-cache

# 5. Start database and Redis
docker-compose up -d db redis

# 6. Execute database migration
docker-compose up -d backend
sleep 10
docker-compose exec backend alembic upgrade head

# 7. Start frontend
docker-compose up -d frontend

# 8. Verify upgrade
curl http://localhost:8001/health
docker-compose logs -f backend | head -n 50
```

#### 12.1.3 Using Upgrade Script (Recommended)
```bash
# Production environment upgrade script
./scripts/restart-prod.sh

# Select option 3: Full rebuild (major version upgrade)
# Script automatically:
# - Stops services
# - Rebuilds images without cache
# - Executes database migration
# - Performs health check
# - Displays upgrade logs
```

### 12.2 Rollback Steps

#### 12.2.1 Code Rollback
```bash
# 1. Stop services
docker-compose down

# 2. Rollback code
git log --oneline -10  # Find previous version
git checkout <previous_version_tag>

# 3. Rollback database
docker-compose up -d db
docker-compose exec backend alembic downgrade <previous_revision>

# 4. Rebuild and start
docker-compose build
docker-compose up -d

# 5. Verify
curl http://localhost:8001/health
```

#### 12.2.2 Database Rollback
```bash
# View migration history
docker-compose exec backend alembic history

# Rollback to specific version
docker-compose exec backend alembic downgrade <revision_id>

# Or use backup restore (if database schema changes are extensive)
docker exec -i ards-db psql -U ards -d ards < ards_backup_before_upgrade.sql
```

## 13. Common Operations Issues

### 13.1 Services Fail to Start

#### Issue 1: Port Occupied
```bash
# Check port usage
netstat -tuln | grep -E '3008|8001|5433|7379'
lsof -i :8001

# Solution 1: Modify docker-compose.yml port mapping
services:
  backend:
    ports:
      - "8002:8000"  # Use port 8002 instead

# Solution 2: Stop process occupying the port
kill -9 <pid>
```

#### Issue 2: Container Startup Failure
```bash
# View container logs
docker-compose logs backend

# Common errors and solutions:

# a. Database connection failure
# Log: sqlalchemy.exc.OperationalError
# Solution: Check DATABASE_URL configuration, ensure db container is started
docker-compose up -d db
docker-compose logs db

# b. Missing environment variable
# Log: KeyError: 'SECRET_KEY'
# Solution: Check if .env file exists and is correctly configured
cat backend/.env

# c. Python dependency issue
# Log: ModuleNotFoundError
# Solution: Rebuild image
docker-compose build --no-cache backend
```

#### Issue 3: Docker Compose Version Issue
```bash
# Check Docker Compose version
docker-compose version

# If version is too low, upgrade Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 13.2 Database Connection Failure

#### Issue 1: Password Authentication Failed
```bash
# Check database password
docker-compose exec db psql -U ards -d ards
# If password error is prompted

# Solution: Reset database password
docker-compose exec db psql -U postgres -c "ALTER USER ards WITH PASSWORD 'new_password';"

# Synchronously update backend/.env
DATABASE_URL=postgresql+asyncpg://ards:new_password@db:5432/ards
docker-compose restart backend
```

#### Issue 2: Connection Pool Exhausted
```bash
# View active connection count
docker exec ards-db psql -U ards -d ards -c "
SELECT count(*), state FROM pg_stat_activity
WHERE datname='ards' GROUP BY state;"

# Kill idle connections
docker exec ards-db psql -U ards -d ards -c "
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname='ards' AND state='idle' AND state_change < now() - interval '10 minutes';"

# Adjust connection pool configuration (backend/app/database.py)
# pool_size=10  # Reduce pool size
# max_overflow=20
```

#### Issue 3: Database Migration Failure
```bash
# Check migration status
docker-compose exec backend alembic current

# Mark migration as complete (if executed manually)
docker-compose exec backend alembic stamp head

# Fix migration conflict
docker-compose exec backend alembic history
docker-compose exec backend alembic merge heads
docker-compose exec backend alembic upgrade head
```

### 13.3 Email Sending Failure

#### Issue 1: SMTP Connection Timeout
```bash
# Check SMTP configuration
docker-compose exec backend env | grep SMTP

# Test SMTP connection
docker-compose exec backend python -c "
import asyncio
import aiosmtplib
from app.config import settings

async def test():
    smtp = aiosmtplib.SMTP(
        hostname=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        use_tls=True
    )
    await smtp.connect()
    await smtp.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
    print('SMTP connection successful')
    await smtp.quit()

asyncio.run(test())
"

# Solutions:
# 1. Check firewall rules
# 2. Verify SMTP server address and port
# 3. Confirm SMTP username and password are correct
```

#### Issue 2: Email Rejected
```bash
# View backend logs
docker-compose logs backend | grep -i smtp

# Common causes:
# a. Sender address not in whitelist
# Solution: Add SMTP_FROM_EMAIL to whitelist on SMTP server

# b. Missing SPF/DKIM records
# Solution: Configure DNS records

# c. Invalid recipient address
# Solution: Check recipient group configuration
```

### 13.4 Scheduled Tasks Not Executing

#### Issue 1: APScheduler Not Started
```bash
# Check backend logs
docker-compose logs backend | grep -i scheduler

# Expected output:
# Job scheduler started
# Added job for task X with cron: ...

# If not, check startup process
docker-compose restart backend
docker-compose logs -f backend
```

#### Issue 2: Cron Expression Error
```bash
# Enter backend container to test
docker-compose exec backend python

>>> from croniter import croniter
>>> from datetime import datetime
>>> cron = croniter('0 2 * * *', datetime.now())
>>> print(cron.get_next(datetime))  # Next execution time

# After fixing Cron expression, re-save in task management interface
```

#### Issue 3: Task Execution Failure
```bash
# View execution logs table
docker exec ards-db psql -U ards -d ards -c "
SELECT id, task_id, status, error_message, start_time
FROM execution_logs
WHERE status='FAILED'
ORDER BY start_time DESC
LIMIT 10;"

# Common failure reasons:
# a. SQL syntax error
# b. Data source connection failure
# c. Query timeout
# d. Insufficient memory

# Manually retry task
curl -X POST http://localhost:8001/api/v1/executions/{execution_id}/retry \
  -H "Authorization: Bearer $TOKEN"
```

### 13.5 Insufficient Disk Space

#### Issue Diagnosis
```bash
# Check disk usage
df -h

# Docker space usage
docker system df -v

# Cleanup steps:

# 1. Clean up old report files (inside container)
docker-compose exec backend find /app/reports -type f -mtime +30 -delete

# 2. Clean up dangling Docker images
docker image prune -a

# 3. Clean up unused containers and networks
docker system prune

# 4. Clean up old database backups
find /backup/ards -type f -mtime +60 -delete

# 5. Database VACUUM (reclaim space)
docker exec ards-db psql -U ards -d ards -c "VACUUM FULL;"
```

#### Configure Automatic Cleanup
```bash
# Add to crontab
# Clean up report files older than 30 days every Sunday at 3 AM
0 3 * * 0 docker-compose exec -T backend find /app/reports -type f -mtime +30 -delete

# Clean up Docker resources on the 1st of each month at 4 AM
0 4 1 * * docker system prune -a -f --filter "until=720h"
```

### 13.6 Performance Optimization

#### Issue 1: Slow Queries
```bash
# 1. Enable slow query log
docker exec ards-db psql -U postgres -c "ALTER SYSTEM SET log_min_duration_statement = 1000;"
docker-compose restart db

# 2. Analyze slow queries
docker exec ards-db psql -U ards -d ards -c "
SELECT query, calls, total_time, mean_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;"

# 3. Add indexes (based on actual queries)
docker exec ards-db psql -U ards -d ards -c "
CREATE INDEX idx_execution_logs_task_start
ON execution_logs(task_id, start_time DESC);"

# 4. Analyze execution plan
docker exec ards-db psql -U ards -d ards -c "
EXPLAIN ANALYZE SELECT * FROM execution_logs WHERE task_id=1 ORDER BY start_time DESC;"
```

#### Issue 2: High Memory Usage
```bash
# Check memory usage
docker stats --no-stream

# Optimize PostgreSQL memory configuration
# Modify docker-compose.yml
services:
  db:
    command: postgres -c shared_buffers=256MB -c effective_cache_size=1GB

# Limit container memory
services:
  backend:
    mem_limit: 2g
    mem_reservation: 1g
```

## 14. Security Hardening

### 14.1 Change Default Passwords
```bash
# 1. Database password
docker-compose exec db psql -U postgres -c "
ALTER USER ards WITH PASSWORD 'NewSecurePassword123!';"

# 2. Administrator user password (via API)
curl -X PUT http://localhost:8001/api/v1/users/1/password \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"old_password": "admin123", "new_password": "NewAdminPass123!"}'

# 3. Update environment variables
vi backend/.env
# Modify SECRET_KEY and ENCRYPTION_KEY
docker-compose restart backend
```

### 14.2 Restrict Network Access
```bash
# Modify docker-compose.yml to expose only frontend port
services:
  backend:
    # Remove or comment out ports, only accessible internally
    # ports:
    #   - "8001:8000"

  db:
    # Do not expose database port in production
    # ports:
    #   - "5433:5432"
```

### 14.3 Enable Firewall
```bash
# Ubuntu/Debian
sudo ufw allow 3008/tcp  # Frontend
sudo ufw allow 443/tcp   # HTTPS
sudo ufw deny 8001/tcp   # Deny external access to backend
sudo ufw enable

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=3008/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --reload
```

## 15. Appendix

### 15.1 Utility Scripts Description

The project provides a series of operations scripts in the `scripts/` directory to simplify daily management tasks:

| Script                     | Path                               | Description                                        |
| -------------------------- | ---------------------------------- | -------------------------------------------------- |
| `start.sh`                 | `scripts/start.sh`                 | Start all services (background mode)               |
| `stop.sh`                  | `scripts/stop.sh`                  | Stop all services                                  |
| `stop-service.sh`          | `scripts/stop-service.sh`          | Stop specified service (selective stop)            |
| `restart-prod.sh`          | `scripts/restart-prod.sh`          | Production environment restart (interactive menu)  |
| `restart-dev.sh`           | `scripts/restart-dev.sh`           | Development environment restart (quick restart)    |
| `export-database.sh`       | `scripts/export-database.sh`       | Export database backup                             |
| `export-images.sh`         | `scripts/export-images.sh`         | Export Docker images (for offline deployment)      |
| `import-images.sh`         | `scripts/import-images.sh`         | Import Docker images                               |
| `init_db.py`               | `scripts/init_db.py`               | Initialize database and administrator account      |
| `translate_db_zh_to_en.py` | `scripts/translate_db_zh_to_en.py` | Database field Chinese-to-English translation tool |
| `translate_db_zh_to_en.md` | `scripts/translate_db_zh_to_en.md` | Translation script usage documentation             |

#### 15.1.1 Service Management Scripts

**Basic Start/Stop Scripts**
```bash
# Start all services
./scripts/start.sh

# Stop all services
./scripts/stop.sh
```

**restart-prod.sh - Production Environment Restart Script**

Provides an interactive menu, suitable for cautious operations in production:
```bash
./scripts/restart-prod.sh

# Interactive menu options:
# 1 - Restart only (suitable for configuration changes)
#     - Stop containers
#     - Restart containers
#     - Do not rebuild images
#
# 2 - Rebuild and restart (suitable for code changes, using cache)
#     - Stop containers
#     - Rebuild images using cache
#     - Start containers
#
# 3 - Full rebuild (suitable for major version upgrades, no cache)
#     - Stop containers
#     - Rebuild images without cache
#     - Start containers
#     - Execute database migration
```

**restart-dev.sh - Development Environment Quick Restart Script**

Differences from `restart-prod.sh`:
- No interactive menu, directly executes restart.
- Uses shorter wait timeout periods.
- Suitable for frequent restarts during development debugging.

```bash
./scripts/restart-dev.sh
# Automatically executes: stop → rebuild using cache → start
```

#### 15.1.2 Database Management Scripts

**export-database.sh - Database Backup Script**

Exports PostgreSQL database as an SQL file:
```bash
./scripts/export-database.sh

# Example output file:
# backup/ards_backup_20251212_143022.sql
```

Backup files are saved in the `backup/` directory with filenames containing timestamps.

**init_db.py - Database Initialization Script**

Creates default administrator account (used during first deployment):
```bash
# Use default administrator account (admin/admin123)
docker-compose exec backend python ../scripts/init_db.py

# Or execute outside container (requires environment variable configuration)
cd backend
python ../scripts/init_db.py
```

> **init_db.py Script Explanation**:
> - Version Fix: Early versions used the wrong field name `hashed_password`; now corrected to `password_hash`.
> - Field Consistency: Consistent with the SQLAlchemy model `User.password_hash`.
> - Idempotency: Script checks if administrator already exists to avoid duplicate creation.
> - Default Password: admin/admin123 (**Immediately change password after production deployment**).

**translate_db_zh_to_en.py - Database Translation Tool**

Used to translate Chinese fields in the database to English (for internationalization support):
```bash
docker-compose exec backend python ../scripts/translate_db_zh_to_en.py
```

#### 15.1.3 Docker Image Management Scripts

Used for deploying the system in offline environments.

**export-images.sh - Export Docker Images**

Exports all ARDS-related Docker images as tar files:
```bash
./scripts/export-images.sh

# Output files saved in images/ directory:
# - ards-backend.tar
# - ards-frontend.tar
# - postgres-15-alpine.tar
# - redis-7-alpine.tar
```

**import-images.sh - Import Docker Images**

Imports Docker images from tar files (for offline environment deployment):
```bash
./scripts/import-images.sh

# Automatically loads all .tar files in the images/ directory
```

**Offline Deployment Process**:
```bash
# On machine with network:
1. ./scripts/export-images.sh
2. Package the images/ directory and code

# On offline machine:
1. Extract code and image packages
2. ./scripts/import-images.sh
3. ./scripts/start.sh
```

### 15.2 Quick Command Reference

```bash
# Quick start
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend

# Restart service
docker-compose restart backend

# Enter container
docker-compose exec backend bash

# Database migration
docker-compose exec backend alembic upgrade head

# Database backup
docker exec ards-db pg_dump -U ards -d ards > backup.sql

# Health check
curl http://localhost:8001/health

# Cleanup resources
docker system prune -a
```

### 15.3 Environment Variable Quick Reference

| Variable         | Description         | Default Value                                   |
| ---------------- | ------------------- | ----------------------------------------------- |
| DATABASE_URL     | Database connection | postgresql+asyncpg://ards:password@db:5432/ards |
| REDIS_URL        | Redis connection    | redis://redis:6379/0                            |
| SECRET_KEY       | JWT key             | change-this-secret-key                          |
| ENCRYPTION_KEY   | AES key             | change-this-32-byte-key-here!!!                 |
| SMTP_HOST        | Mail server         | smtp.example.com                                |
| SMTP_PORT        | SMTP port           | 587                                             |
| DEFAULT_MAX_ROWS | Maximum query rows  | 50000                                           |

### 15.4 Technical Support

- Project Documentation: `docs/`
- Issue Reporting: GitHub Issues
- Email Support: support@bank.com
- Internal Documentation: http://wiki.bank.com/ards

---

**Document Version**: v1.3.0
**Last Updated**: 2025-12-15
**Maintenance Team**: IT Operations Department

**Update History**:
- v1.3.0 (2025-12-15):
  - **Environment Variable Configuration Corrections**:
    - Corrected `DATABASE_URL` default password: `password` → `ards_password` (consistent with .env.example)
    - Added `⚪ Read but Not Used` status category to distinguish variables that are read but not actually used.
    - Corrected `REDIS_URL` status: changed from "🔵 Planned" to "⚪ Read but Not Used" (variable is read in config.py).
  - **Script List Supplement**:
    - Added `stop-service.sh` script (stops specified service).
    - Added `translate_db_zh_to_en.md` translation script documentation.
  - **New Appendix B: Production Environment Quick Reference**:
    - B.1 Port Configuration Quick Reference (includes container name, port mapping, status check).
    - B.2 Database Connection Configuration (WSL IP scheme, localhost scheme, user explanation, troubleshooting).
    - B.3 Production Environment Directory Structure (/data/apps/devpm/ complete structure and offline deployment process).
- v1.2.0 (2025-12-14):
  - **Environment Variable Configuration Optimization**:
    - Added "Implementation Status" column, clearly distinguishing between implemented (✅) and planned (🔵) variables.
    - Clearly marked `REDIS_URL`, `REFRESH_TOKEN_EXPIRE_DAYS`, `SMTP_USE_TLS`, `REPORT_RETENTION_DAYS`, `LOG_LEVEL` as planned/not implemented features.
    - Added detailed explanations and alternative solutions for each unimplemented variable.
  - **Redis Dependency Clarification Correction**:
    - Clarified Redis as an optional component (not required); current scheduler uses memory storage (MemoryJobStore).
    - Explained Redis is reserved for future extensions (distributed task queue, caching, etc.).
  - **Database Initialization Description Enhancement**:
    - Added comparison table for development vs. production environment initialization methods.
    - Clarified `create_all()` and Alembic application scenarios, advantages, and disadvantages.
    - Emphasized that Alembic migration is mandatory for production environments (enables version tracking and rollback).
  - **init_db.py Fix Explanation**:
    - Added script version fix explanation (field name corrected from `hashed_password` to `password_hash`).
    - Explained field consistency with SQLAlchemy model `User.password_hash`.
    - Added script idempotency and default password security warnings.
  - **Database Password Configuration Optimization**:
    - Added database connection string notes (password consistency, hostname differences, special character encoding).
    - Added password URL encoding examples (e.g., @ becomes %40).
  - All scripts fully explained in documentation (already included in v1.1.0).
- v1.1.0 (2025-12-14):
  - Added utility scripts description (all scripts under scripts/ directory).
  - Initial environment variable configuration status corrections.
  - Clarified Redis as an optional component.
  - Added database initialization method explanations.
  - Added Alembic configuration notes.
- v1.0.0 (2025-12-12): Initial version.

---

## Appendix B: Production Environment Quick Reference

### B.1 Port Configuration Quick Reference

| Service  | Container Name | Host Port | Container Port | Status Check      |
| -------- | -------------- | --------- | -------------- | ----------------- |
| Frontend | ards-frontend  | 3008      | 80             | Up                |
| Backend  | ards-backend   | 8001      | 8000           | Up                |
| Database | ards-db        | 5433      | 5432           | Up (health check) |
| Redis    | ards-redis     | 7379      | 6379           | Up (health check) |

**Access Address**: http://localhost:3008

**Port Change History**:
- Frontend: 3002 → 3008
- Redis: 6379 → 7379

### B.2 Database Connection Configuration

#### Scheme 1: Use WSL IP (For Windows host connecting to Docker in WSL)

| Parameter | Value                                            |
| --------- | ------------------------------------------------ |
| Host      | 172.22.150.176 (WSL IP, actual value may differ) |
| Port      | 5433                                             |
| Database  | ards                                             |
| Username  | ards                                             |
| Password  | ards202512                                       |

> Obtain WSL IP: Run `hostname -I | awk '{print $1}'` in WSL.

#### Scheme 2: Use localhost (For connections within the same environment)

| Parameter | Value      |
| --------- | ---------- |
| Host      | 127.0.0.1  |
| Port      | 5433       |
| Database  | ards       |
| Username  | ards       |
| Password  | ards202512 |

#### Database User Explanation

| User    | Password                           | Purpose                                    |
| ------- | ---------------------------------- | ------------------------------------------ |
| ards    | ards_password_change_in_production | Backend service connection (inside Docker) |
| navicat | ards202512                         | Navicat/DBeaver local connection           |

> **Note**:
> - The backend inside Docker containers uses the `ards` user; DATABASE_URL is configured as:
>   `postgresql+asyncpg://ards:ards_password_change_in_production@db:5432/ards`
> - External database tools (e.g., Navicat) can use either the `navicat` user or the `ards` user.

#### Database Connection Troubleshooting

1. **Delete Old Connection**: Delete old connection configurations in Navicat and recreate them.
2. **Disable SSL**: Ensure "Use SSL" is not checked.
3. **Firewall Check**: Check if Windows firewall allows port 5433.
4. **Port Verification**: Run `netstat -tuln | grep 5433` to confirm port listening.

### B.3 Production Environment Directory Structure

```
/data/apps/devpm/
├── config/
│   ├── docker-compose.prod.yml    # Production environment Docker Compose configuration
│   └── .env.production            # Production environment environment variables
├── image/                         # Upload new images to this directory
│   └── devpm-app-images-YYYYMMDD.tar.gz
├── scripts/
│   ├── import-images.sh           # Import images script
│   └── restart-prod.sh            # Production environment restart script
└── volume/                        # Docker data volume mount directory
```

#### Directory Purpose Explanation

| Directory  | Purpose             | Explanation                                            |
| ---------- | ------------------- | ------------------------------------------------------ |
| `config/`  | Configuration files | Stores production environment specific configurations  |
| `image/`   | Image files         | Upload `.tar.gz` image packages for offline deployment |
| `scripts/` | Operations scripts  | Production environment specific scripts                |
| `volume/`  | Data storage        | PostgreSQL, Redis data persistence                     |

#### Offline Deployment Process

```bash
# 1. Upload image package to image/ directory
scp devpm-app-images-20251215.tar.gz user@server:/data/apps/devpm/image/

# 2. Import images
cd /data/apps/devpm/scripts
./import-images.sh

# 3. Restart services
./restart-prod.sh
```