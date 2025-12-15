# ARDS 系统配置与脚本文档

## 1. 文档信息

| 项目 | 内容 |
|------|------|
| 文档名称 | ARDS 系统配置与脚本文档 |
| 版本 | 1.3.0 |
| 创建日期 | 2025-12-12 |
| 更新日期 | 2025-12-15 |
| 目标读者 | 系统运维工程师、部署工程师 |
| 系统名称 | ARDS - Automated Report Distribution System |

## 2. 系统要求

### 2.1 硬件要求

| 组件 | 最低配置 | 推荐配置 |
|------|---------|---------|
| CPU | 2核 | 4核+ |
| 内存 | 4GB | 8GB+ |
| 硬盘 | 50GB | 100GB+ SSD |
| 网络 | 100Mbps | 1Gbps |

### 2.2 软件要求

#### Docker部署方式（推荐）
- Docker 20.10+
- Docker Compose 2.x+
- Linux操作系统（Ubuntu 20.04+、CentOS 8+、RHEL 8+）

#### 独立部署方式
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+（可选，当前版本未使用）
- Nginx 1.20+（生产环境）

## 3. 部署架构

### 3.1 Docker容器架构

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
│    (使用MemoryJobStore调度器)           │
└───┬───────────────────────────┬─────────┘
    │                           │
    ↓                           ↓
┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │   Redis (可选)  │
│  Port: 5433→5432│    │  Port: 7379→6379│
│   Database: ards│    │  未使用/预留    │
└─────────────────┘    └─────────────────┘
```

> **注意**：当前系统版本调度器使用内存存储（MemoryJobStore），Redis为可选组件，可用于未来扩展（如分布式任务队列、缓存等）

### 3.2 网络配置

- **Frontend**: 通过Nginx反向代理访问Backend
- **Backend**: 直接连接PostgreSQL和Redis（容器内网络）
- **外部访问**:
  - 前端: http://localhost:3008
  - 后端API: http://localhost:8001
  - 数据库: localhost:5433
  - Redis: localhost:7379

### 3.3 端口映射

| 服务 | 容器内端口 | 宿主机端口 | 说明 |
|------|-----------|-----------|------|
| Frontend | 80 | 3008 | Nginx HTTP服务 |
| Backend | 8000 | 8001 | FastAPI应用 |
| PostgreSQL | 5432 | 5433 | 数据库服务 |
| Redis | 6379 | 7379 | 缓存服务 |

> 注: 使用非标准端口避免与本地已有服务冲突

## 4. 环境变量配置

### 4.1 后端环境变量 (backend/.env)

创建环境变量文件:
```bash
cd backend
cp .env.example .env
```

配置项详细说明:

| 变量名 | 说明 | 默认值 | 必填 | 实现状态 | 示例 |
|--------|------|--------|------|---------|------|
| **数据库配置** |
| DATABASE_URL | PostgreSQL连接字符串 | postgresql+asyncpg://ards:ards_password@localhost:5432/ards | 是 | ✅ 已实现 | postgresql+asyncpg://user:pass@db:5432/ards |
| **缓存配置** |
| REDIS_URL | Redis连接字符串 | redis://localhost:6379/0 | 否 | ⚪ 已读取未使用 | redis://redis:6379/0 |
| **安全配置** |
| SECRET_KEY | JWT签名密钥 (>=32字符) | change-this-secret-key | 是 | ✅ 已实现 | ef3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8 |
| ENCRYPTION_KEY | AES-256加密密钥 (32字节) | change-this-32-byte-key-here!!! | 是 | ✅ 已实现 | your-32-byte-key-for-aes-encr! |
| ACCESS_TOKEN_EXPIRE_MINUTES | JWT过期时间（分钟） | 60 | 否 | ✅ 已实现 | 60 |
| REFRESH_TOKEN_EXPIRE_DAYS | 刷新令牌过期时间（天） | 7 | 否 | 🔵 规划中 | 7 |
| **邮件配置** |
| SMTP_HOST | SMTP服务器地址 | smtp.example.com | 否 | ✅ 已实现 | smtp.gmail.com |
| SMTP_PORT | SMTP端口 | 587 | 否 | ✅ 已实现 | 587 (TLS) 或 465 (SSL) |
| SMTP_USER | SMTP用户名 | - | 否 | ✅ 已实现 | reports@bank.com |
| SMTP_PASSWORD | SMTP密码 | - | 否 | ✅ 已实现 | your-smtp-password |
| SMTP_FROM_EMAIL | 发件人邮箱 | reports@bank.com | 否 | ✅ 已实现 | noreply@bank.com |
| SMTP_FROM_NAME | 发件人显示名称 | ARDS Report System | 否 | ✅ 已实现 | 报表系统 |
| SMTP_USE_TLS | 是否启用TLS | true | 否 | 🔵 规划中 | true |
| **文件存储** |
| REPORT_FILES_PATH | 报表文件存储路径 | /app/reports | 否 | ✅ 已实现 | /app/reports |
| REPORT_RETENTION_DAYS | 文件保留天数 | 30 | 否 | 🔵 规划中 | 30 |
| **查询限制** |
| DEFAULT_MAX_ROWS | 默认最大查询行数 | 50000 | 否 | ✅ 已实现 | 50000 |
| DEFAULT_QUERY_TIMEOUT | 查询超时时间（秒） | 300 | 否 | ✅ 已实现 | 300 |
| **日志配置** |
| LOG_LEVEL | 日志级别 | INFO | 否 | 🔵 规划中 | INFO / DEBUG / WARNING |

> **配置状态说明**：
> - ✅ **已实现**: 变量已在代码中读取并使用
> - ⚪ **已读取未使用**: 变量已在 `config.py` 中定义并读取，但当前代码**未实际使用**：
>   - `REDIS_URL`: 已读取到 `settings.REDIS_URL`，但当前调度器使用内存存储（MemoryJobStore），Redis为可选组件，预留用于未来扩展
> - 🔵 **规划中/未实现**: 变量在 `.env.example` 中定义，但当前代码**未实际读取**，属于规划中功能：
>   - `REFRESH_TOKEN_EXPIRE_DAYS`: 刷新令牌功能未实现，当前仅使用访问令牌
>   - `SMTP_USE_TLS`: 邮件发送使用数据库 `mail_sender` 表的 `use_tls` 字段，不读取环境变量
>   - `REPORT_RETENTION_DAYS`: 自动文件清理功能未实现，需手动清理或通过crontab定时清理
>   - `LOG_LEVEL`: 日志级别在代码中硬编码为 INFO，修改此环境变量不会生效
> - 如需启用这些功能，需要修改 `backend/app/config.py` 配置类并实现相应逻辑

#### 生产环境配置示例:

```bash
# Database
# 注意事项：
# 1. 密码需与docker-compose.yml中的POSTGRES_PASSWORD一致
# 2. Docker容器内使用服务名 "db" 作为主机名，宿主机使用 "localhost"
# 3. 密码中包含特殊字符需要URL编码（如 @ 编码为 %40，# 编码为 %23）
DATABASE_URL=postgresql+asyncpg://ards:ards_password_change_in_production@db:5432/ards

# Redis（可选，当前版本未使用）
REDIS_URL=redis://redis:6379/0

# Security - 生产环境必须更改
SECRET_KEY=ef3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3
ENCRYPTION_KEY=prod-32byte-aes-key-change-it!

# JWT
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7

# SMTP - 使用真实邮件服务器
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

### 4.2 前端环境变量 (frontend/.env)

前端主要通过`vite.config.ts`配置API代理，通常无需额外环境变量:

```typescript
// frontend/vite.config.ts
export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8001',  // 开发环境
        changeOrigin: true
      }
    }
  }
})
```

> 生产环境由Nginx配置反向代理，无需此配置

### 4.3 Docker Compose环境变量

在`docker-compose.yml`中直接配置或使用`.env`文件:

```yaml
services:
  db:
    environment:
      POSTGRES_USER: ards
      POSTGRES_PASSWORD: ${DB_PASSWORD:-ards_password_change_in_production}  # 支持环境变量覆盖
      POSTGRES_DB: ards

  backend:
    environment:
      DATABASE_URL: postgresql+asyncpg://ards:${DB_PASSWORD:-ards_password_change_in_production}@db:5432/ards
      SECRET_KEY: ${SECRET_KEY:-change_this_to_a_secure_random_string_in_production}
      ENCRYPTION_KEY: ${ENCRYPTION_KEY:-change_this_32_byte_key_in_prod!}
      # ... 其他配置
```

创建项目根目录`.env`文件覆盖默认值:
```bash
# 项目根目录 .env
DB_PASSWORD=YourSecureDBPassword123!
SECRET_KEY=your-production-jwt-secret-key-32-chars-min
ENCRYPTION_KEY=your-production-32byte-aes-key!
```

## 5. Docker部署指南

### 5.1 获取代码

```bash
# 克隆仓库
git clone https://github.com/your-org/ards.git
cd ards/self_service

# 或解压发布包
tar -xzf ards-v1.0.0.tar.gz
cd ards-v1.0.0
```

### 5.2 配置环境变量

```bash
# 1. 创建后端环境变量文件
cd backend
cp .env.example .env
vi .env  # 根据实际环境修改配置

# 2. 创建项目根目录环境变量（可选）
cd ..
cat > .env <<EOF
DB_PASSWORD=YourSecureDBPassword
SECRET_KEY=YourSecureJWTSecretKey32CharsMin
ENCRYPTION_KEY=YourSecure32ByteAESEncryptionK
EOF
```

### 5.3 构建镜像

```bash
# 方式1: 使用Docker Compose自动构建
docker-compose build

# 方式2: 分别构建各服务（适用于单独更新某个服务）
docker-compose build backend
docker-compose build frontend

# 方式3: 不使用缓存重新构建（代码大量变更时）
docker-compose build --no-cache
```

### 5.4 启动服务

```bash
# 启动所有服务（后台运行）
docker-compose up -d

# 启动并查看日志
docker-compose up

# 启动特定服务
docker-compose up -d db redis backend
```

### 5.5 验证部署

#### 5.5.1 检查容器状态
```bash
docker-compose ps

# 预期输出：
# NAME              STATUS          PORTS
# ards-backend      Up 2 minutes    0.0.0.0:8001->8000/tcp
# ards-db           Up 2 minutes    0.0.0.0:5433->5432/tcp
# ards-frontend     Up 2 minutes    0.0.0.0:3008->80/tcp
# ards-redis        Up 2 minutes    0.0.0.0:7379->6379/tcp
```

#### 5.5.2 健康检查
```bash
# 后端健康检查
curl http://localhost:8001/health
# 预期响应: {"status":"healthy","service":"ARDS Backend","version":"1.0.0"}

# API文档
curl http://localhost:8001/docs
# 可在浏览器访问 Swagger UI

# 前端访问
curl http://localhost:3008
# 返回HTML页面
```

#### 5.5.3 查看日志
```bash
# 所有服务日志
docker-compose logs -f

# 特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend

# 最近100行
docker-compose logs --tail=100 backend
```

#### 5.5.4 数据库连接测试
```bash
# 进入数据库容器
docker exec -it ards-db psql -U ards -d ards

# 查看表
\dt

# 退出
\q
```

## 6. 数据库管理

### 6.1 数据库初始化

首次部署需要执行数据库迁移和初始化数据。系统支持两种初始化方式：

#### 6.1.1 开发环境（快速初始化）

开发环境可以使用 `Base.metadata.create_all()` 方法直接创建所有表结构：

```python
# backend/app/database.py 中的 init_db() 函数
# 会调用 Base.metadata.create_all() 自动创建所有表
# 注意：此方式不会记录迁移历史，仅适合开发环境快速搭建
```

**使用方法**：
```bash
# 启动数据库容器
docker-compose up -d db

# 在后端代码启动时会自动调用 init_db()
# 或手动在Python shell中执行
docker-compose exec backend python -c "from app.database import init_db; import asyncio; asyncio.run(init_db())"
```

这种方式适合开发调试，但**不推荐生产环境使用**（无法追踪数据库版本变更历史）。

#### 6.1.2 生产环境（推荐使用Alembic迁移）

生产环境**强烈推荐**使用Alembic迁移管理数据库版本，可追踪版本历史并支持回滚：

```bash
# 方式1: 在容器内执行
docker exec -it ards-backend bash
cd /app
alembic upgrade head
python /app/../scripts/init_db.py
exit

# 方式2: 使用docker-compose exec（推荐）
docker-compose exec backend alembic upgrade head
docker-compose exec backend python ../scripts/init_db.py
```

> **说明**：
> - `alembic upgrade head`: 执行数据库迁移脚本，创建表结构并记录迁移版本
> - `init_db.py`: 创建默认管理员账户（admin/admin123）
> - **重要**: `init_db.py` 脚本已修复早期版本的字段名错误，正确使用 `password_hash` 字段存储加密密码（与 SQLAlchemy 模型 `User.password_hash` 一致）

#### 6.1.3 两种初始化方式对比

| 特性 | create_all() (开发) | Alembic (生产) |
|------|---------------------|---------------|
| 速度 | 快速 | 较慢（需执行迁移脚本） |
| 版本追踪 | ❌ 无 | ✅ 有完整迁移历史 |
| 回滚支持 | ❌ 不支持 | ✅ 支持版本回滚 |
| 数据库同步 | ⚠️ 可能与模型不一致 | ✅ 保证一致性 |
| 适用场景 | 开发调试、快速测试 | 生产部署、版本升级 |
| 推荐度 | 开发环境可用 | **生产环境必须** |

### 6.2 Alembic迁移命令

#### 6.2.1 执行迁移（升级数据库）
```bash
# 升级到最新版本
docker-compose exec backend alembic upgrade head

# 升级到指定版本
docker-compose exec backend alembic upgrade <revision_id>

# 升级1个版本
docker-compose exec backend alembic upgrade +1
```

#### 6.2.2 回滚迁移
```bash
# 回滚到上一个版本
docker-compose exec backend alembic downgrade -1

# 回滚到指定版本
docker-compose exec backend alembic downgrade <revision_id>

# 回滚到初始状态
docker-compose exec backend alembic downgrade base
```

#### 6.2.3 查看迁移历史
```bash
# 查看当前版本
docker-compose exec backend alembic current

# 查看迁移历史
docker-compose exec backend alembic history

# 详细历史
docker-compose exec backend alembic history --verbose
```

#### 6.2.4 创建新迁移（开发环境）
```bash
# 自动生成迁移脚本
docker-compose exec backend alembic revision --autogenerate -m "add new table"

# 手动创建空迁移脚本
docker-compose exec backend alembic revision -m "custom migration"
```

> **注意**：当前 `backend/alembic.ini` 中的 `sqlalchemy.url` 配置为硬编码值：
> ```
> sqlalchemy.url = postgresql+asyncpg://ards:password@localhost:5432/ards
> ```
> 实际执行迁移时，`alembic/env.py` 会从环境变量 `DATABASE_URL` 读取配置并覆盖此值。确保在执行迁移前已正确设置环境变量或进入正确的容器环境（容器内已自动配置环境变量）。

### 6.3 初始数据导入

#### 6.3.1 创建管理员账户

使用 `init_db.py` 脚本创建默认管理员账户：

```bash
# 使用默认账户 (admin/admin123)
docker-compose exec backend python ../scripts/init_db.py

# 自定义管理员账户（通过环境变量）
docker-compose exec -e ADMIN_USER=myadmin \
  -e ADMIN_PASS=SecurePass123! \
  -e ADMIN_EMAIL=admin@bank.com \
  backend python ../scripts/init_db.py
```

> **init_db.py 脚本说明**：
> - 检查管理员用户是否已存在，避免重复创建
> - 使用 `password_hash` 字段存储加密密码（已修复早期版本的字段名错误）
> - 支持通过环境变量自定义管理员信息
> - 默认创建超级管理员账户（is_superuser=True）

#### 6.3.2 导入SQL数据
```bash
# 方式1: 通过容器导入
docker exec -i ards-db psql -U ards -d ards < backup.sql

# 方式2: 使用pg_restore
docker exec -i ards-db pg_restore -U ards -d ards < backup.dump

# 方式3: 从容器内执行
docker cp data.sql ards-db:/tmp/
docker exec -it ards-db psql -U ards -d ards -f /tmp/data.sql
```

## 7. 服务管理

### 7.1 启动服务
```bash
# 启动所有服务
docker-compose up -d

# 启动特定服务
docker-compose up -d backend

# 按依赖顺序启动
docker-compose up -d db redis
docker-compose up -d backend
docker-compose up -d frontend
```

### 7.2 停止服务
```bash
# 停止所有服务
docker-compose stop

# 停止特定服务
docker-compose stop backend

# 停止并删除容器（保留数据卷）
docker-compose down

# 停止并删除容器和数据卷
docker-compose down -v
```

### 7.3 重启服务
```bash
# 重启所有服务
docker-compose restart

# 重启特定服务
docker-compose restart backend

# 使用提供的脚本（生产环境推荐）
./scripts/restart-prod.sh
# 交互式菜单选择重启模式：
# 1 - 仅重启（配置变更）
# 2 - 重建后重启（代码变更，使用缓存）
# 3 - 完全重建（大版本升级，不使用缓存）
```

### 7.4 查看日志
```bash
# 实时查看所有日志
docker-compose logs -f

# 特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend

# 查看最近N行
docker-compose logs --tail=100 backend

# 显示时间戳
docker-compose logs -f -t backend

# 多服务日志
docker-compose logs -f backend frontend
```

### 7.5 进入容器
```bash
# 进入后端容器
docker-compose exec backend bash

# 进入数据库容器
docker-compose exec db bash
# 或直接进入psql
docker-compose exec db psql -U ards -d ards

# 进入Redis容器
docker-compose exec redis redis-cli

# 以root用户进入
docker-compose exec -u root backend bash
```

## 8. Nginx配置

### 8.1 反向代理配置 (frontend/nginx.conf)

```nginx
server {
    listen 80;
    server_name localhost;
    root /usr/share/nginx/html;
    index index.html;

    # Gzip压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    gzip_min_length 1000;

    # API反向代理到后端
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
        proxy_read_timeout 300s;  # 长时间查询支持
    }

    # SPA单页应用路由支持
    location / {
        try_files $uri $uri/ /index.html;
    }

    # 静态资源缓存
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
```

### 8.2 生产环境HTTPS配置

如需外部访问（非Docker内部），建议在宿主机配置Nginx作为入口网关:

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

    # SSL证书
    ssl_certificate /etc/nginx/ssl/ards.crt;
    ssl_certificate_key /etc/nginx/ssl/ards.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # 安全头
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # 日志
    access_log /var/log/nginx/ards_access.log;
    error_log /var/log/nginx/ards_error.log;

    # 反向代理到前端容器
    location / {
        proxy_pass http://localhost:3008;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # 客户端最大上传大小
    client_max_body_size 50M;
}
```

启用配置:
```bash
sudo ln -s /etc/nginx/sites-available/ards.conf /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 9. 日志管理

### 9.1 日志位置

#### Docker容器日志
```bash
# 容器标准输出日志
docker logs ards-backend
docker logs ards-frontend

# Docker日志文件位置
/var/lib/docker/containers/<container_id>/<container_id>-json.log
```

#### 应用日志
```bash
# 后端日志（容器内）
docker-compose exec backend ls -l /app/logs/

# 报表文件
docker-compose exec backend ls -l /app/reports/

# 从容器复制日志到宿主机
docker cp ards-backend:/app/logs ./backend-logs
docker cp ards-backend:/app/reports ./reports
```

#### 数据库日志
```bash
# PostgreSQL日志
docker-compose exec db cat /var/lib/postgresql/data/log/postgresql.log
```

### 9.2 日志级别配置

修改后端日志级别:
```bash
# 方式1: 环境变量
# backend/.env
LOG_LEVEL=DEBUG  # DEBUG | INFO | WARNING | ERROR | CRITICAL

# 方式2: Docker Compose
services:
  backend:
    environment:
      LOG_LEVEL: DEBUG
```

修改Nginx访问日志:
```nginx
# frontend/nginx.conf
access_log /var/log/nginx/access.log combined;
error_log /var/log/nginx/error.log warn;
```

### 9.3 日志轮转

#### Docker日志轮转（推荐）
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

#### 系统日志轮转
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

## 10. 备份与恢复

### 10.1 数据库备份

#### 10.1.1 全量备份
```bash
# SQL格式备份
docker exec ards-db pg_dump -U ards -d ards > ards_backup_$(date +%Y%m%d_%H%M%S).sql

# 自定义格式备份（推荐，支持并行恢复）
docker exec ards-db pg_dump -U ards -d ards -Fc > ards_backup_$(date +%Y%m%d_%H%M%S).dump

# 目录格式备份
docker exec ards-db pg_dump -U ards -d ards -Fd -f /tmp/ards_backup
docker cp ards-db:/tmp/ards_backup ./ards_backup_$(date +%Y%m%d)
```

#### 10.1.2 定时备份脚本
```bash
#!/bin/bash
# /opt/scripts/backup_ards.sh

BACKUP_DIR="/backup/ards/$(date +%Y%m)"
mkdir -p "$BACKUP_DIR"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/ards_${TIMESTAMP}.dump"

# 执行备份
docker exec ards-db pg_dump -U ards -d ards -Fc > "$BACKUP_FILE"

# 压缩（可选）
gzip "$BACKUP_FILE"

# 删除30天前的备份
find /backup/ards/ -type f -mtime +30 -delete

echo "Backup completed: ${BACKUP_FILE}.gz"
```

添加到crontab:
```bash
# 每天凌晨2点执行备份
0 2 * * * /opt/scripts/backup_ards.sh >> /var/log/ards_backup.log 2>&1
```

### 10.2 数据库恢复

#### 10.2.1 从SQL备份恢复
```bash
# 删除现有数据库（可选）
docker exec -it ards-db psql -U ards -c "DROP DATABASE IF EXISTS ards;"
docker exec -it ards-db psql -U ards -c "CREATE DATABASE ards;"

# 恢复数据
docker exec -i ards-db psql -U ards -d ards < ards_backup_20251212_020000.sql
```

#### 10.2.2 从dump文件恢复
```bash
# 方式1: 直接恢复
gunzip -c ards_backup_20251212_020000.dump.gz | \
  docker exec -i ards-db pg_restore -U ards -d ards --clean --if-exists

# 方式2: 并行恢复（更快）
gunzip ards_backup_20251212_020000.dump.gz
docker cp ards_backup_20251212_020000.dump ards-db:/tmp/
docker exec ards-db pg_restore -U ards -d ards -j 4 --clean --if-exists /tmp/ards_backup_20251212_020000.dump
```

### 10.3 文件备份

#### 10.3.1 报表文件备份
```bash
# 备份Docker数据卷
docker run --rm \
  -v self_service_report_files:/data \
  -v $(pwd):/backup \
  alpine tar czf /backup/reports_$(date +%Y%m%d).tar.gz /data

# 或直接从容器复制
docker cp ards-backend:/app/reports ./reports_backup_$(date +%Y%m%d)
tar czf reports_backup_$(date +%Y%m%d).tar.gz reports_backup_$(date +%Y%m%d)
```

#### 10.3.2 完整数据卷备份
```bash
#!/bin/bash
# 备份所有数据卷

BACKUP_DIR="/backup/ards-volumes/$(date +%Y%m)"
mkdir -p "$BACKUP_DIR"

# 备份PostgreSQL数据
docker run --rm \
  -v self_service_postgres_data:/data \
  -v "$BACKUP_DIR":/backup \
  alpine tar czf /backup/postgres_$(date +%Y%m%d).tar.gz /data

# 备份Redis数据
docker run --rm \
  -v self_service_redis_data:/data \
  -v "$BACKUP_DIR":/backup \
  alpine tar czf /backup/redis_$(date +%Y%m%d).tar.gz /data

# 备份报表文件
docker run --rm \
  -v self_service_report_files:/data \
  -v "$BACKUP_DIR":/backup \
  alpine tar czf /backup/reports_$(date +%Y%m%d).tar.gz /data

echo "Volume backup completed: $BACKUP_DIR"
```

#### 10.3.3 恢复数据卷
```bash
# 恢复PostgreSQL数据卷
docker run --rm \
  -v self_service_postgres_data:/data \
  -v /backup/ards-volumes/202512:/backup \
  alpine sh -c "cd / && tar xzf /backup/postgres_20251212.tar.gz"

# 恢复报表文件
docker run --rm \
  -v self_service_report_files:/data \
  -v /backup/ards-volumes/202512:/backup \
  alpine sh -c "cd / && tar xzf /backup/reports_20251212.tar.gz"
```

## 11. 监控与告警

### 11.1 健康检查

#### 11.1.1 Docker Compose健康检查
```yaml
# 已内置在docker-compose.yml中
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

检查健康状态:
```bash
docker-compose ps
# 查看HEALTH列状态
```

#### 11.1.2 API健康检查脚本
```bash
#!/bin/bash
# /opt/scripts/health_check.sh

BACKEND_URL="http://localhost:8001/health"
FRONTEND_URL="http://localhost:3008"

# 检查后端
if curl -f -s "$BACKEND_URL" > /dev/null; then
    echo "Backend: OK"
else
    echo "Backend: FAILED"
    # 发送告警
    # send_alert "ARDS Backend is down"
fi

# 检查前端
if curl -f -s "$FRONTEND_URL" > /dev/null; then
    echo "Frontend: OK"
else
    echo "Frontend: FAILED"
    # send_alert "ARDS Frontend is down"
fi
```

#### 11.1.3 数据库连接监控
```bash
# 查看数据库活动连接
docker exec ards-db psql -U ards -d ards -c "SELECT count(*) FROM pg_stat_activity WHERE datname='ards';"

# 查看长时间运行的查询
docker exec ards-db psql -U ards -d ards -c "
SELECT pid, now() - query_start AS duration, query
FROM pg_stat_activity
WHERE state = 'active' AND now() - query_start > interval '5 minutes';"
```

### 11.2 性能监控

#### 11.2.1 容器资源使用
```bash
# 实时监控
docker stats

# 特定容器
docker stats ards-backend ards-db

# 单次采样
docker stats --no-stream
```

#### 11.2.2 数据库性能
```bash
# 数据库大小
docker exec ards-db psql -U ards -d ards -c "
SELECT pg_size_pretty(pg_database_size('ards'));"

# 表大小
docker exec ards-db psql -U ards -d ards -c "
SELECT
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 10;"

# 慢查询日志（需在postgresql.conf启用）
# log_min_duration_statement = 1000  # 记录超过1秒的查询
```

#### 11.2.3 磁盘空间监控
```bash
# 宿主机磁盘
df -h

# Docker数据卷空间
docker system df
docker system df -v

# 清理未使用资源
docker system prune -a --volumes
```

## 12. 版本升级

### 12.1 升级步骤

#### 12.1.1 准备工作
```bash
# 1. 备份数据（必须）
./scripts/backup_ards.sh

# 2. 查看当前版本
docker exec ards-backend python -c "from app.main import app; print(app.version)"

# 3. 下载新版本代码
git fetch
git log --oneline origin/main ^main  # 查看变更
```

#### 12.1.2 升级流程
```bash
# 1. 停止服务
docker-compose down

# 2. 更新代码
git pull origin main
# 或解压新版本压缩包

# 3. 检查配置变更
diff backend/.env.example backend/.env
# 根据提示更新环境变量

# 4. 重建镜像
docker-compose build --no-cache

# 5. 启动数据库和Redis
docker-compose up -d db redis

# 6. 执行数据库迁移
docker-compose up -d backend
sleep 10
docker-compose exec backend alembic upgrade head

# 7. 启动前端
docker-compose up -d frontend

# 8. 验证升级
curl http://localhost:8001/health
docker-compose logs -f backend | head -n 50
```

#### 12.1.3 使用升级脚本（推荐）
```bash
# 生产环境升级脚本
./scripts/restart-prod.sh

# 选择选项3: 完全重建（大版本升级）
# 脚本会自动：
# - 停止服务
# - 无缓存重建镜像
# - 执行数据库迁移
# - 健康检查
# - 显示升级日志
```

### 12.2 回滚步骤

#### 12.2.1 代码回滚
```bash
# 1. 停止服务
docker-compose down

# 2. 回滚代码
git log --oneline -10  # 查找之前的版本
git checkout <previous_version_tag>

# 3. 回滚数据库
docker-compose up -d db
docker-compose exec backend alembic downgrade <previous_revision>

# 4. 重建并启动
docker-compose build
docker-compose up -d

# 5. 验证
curl http://localhost:8001/health
```

#### 12.2.2 数据库回滚
```bash
# 查看迁移历史
docker-compose exec backend alembic history

# 回滚到指定版本
docker-compose exec backend alembic downgrade <revision_id>

# 或使用备份恢复（如果数据库结构变更过大）
docker exec -i ards-db psql -U ards -d ards < ards_backup_before_upgrade.sql
```

## 13. 常见运维问题

### 13.1 服务无法启动

#### 问题1: 端口占用
```bash
# 检查端口占用
netstat -tuln | grep -E '3008|8001|5433|7379'
lsof -i :8001

# 解决方案1: 修改docker-compose.yml端口映射
services:
  backend:
    ports:
      - "8002:8000"  # 改用8002端口

# 解决方案2: 停止占用端口的进程
kill -9 <pid>
```

#### 问题2: 容器启动失败
```bash
# 查看容器日志
docker-compose logs backend

# 常见错误及解决方法：

# a. 数据库连接失败
# 日志: sqlalchemy.exc.OperationalError
# 解决: 检查DATABASE_URL配置，确保db容器已启动
docker-compose up -d db
docker-compose logs db

# b. 环境变量缺失
# 日志: KeyError: 'SECRET_KEY'
# 解决: 检查.env文件是否存在且配置正确
cat backend/.env

# c. Python依赖问题
# 日志: ModuleNotFoundError
# 解决: 重建镜像
docker-compose build --no-cache backend
```

#### 问题3: Docker Compose版本问题
```bash
# 检查Docker Compose版本
docker-compose version

# 如果版本过低，升级Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 13.2 数据库连接失败

#### 问题1: 密码认证失败
```bash
# 检查数据库密码
docker-compose exec db psql -U ards -d ards
# 如果提示密码错误

# 解决方案: 重置数据库密码
docker-compose exec db psql -U postgres -c "ALTER USER ards WITH PASSWORD 'new_password';"

# 同步更新backend/.env
DATABASE_URL=postgresql+asyncpg://ards:new_password@db:5432/ards
docker-compose restart backend
```

#### 问题2: 连接池耗尽
```bash
# 查看活动连接数
docker exec ards-db psql -U ards -d ards -c "
SELECT count(*), state FROM pg_stat_activity
WHERE datname='ards' GROUP BY state;"

# 杀死空闲连接
docker exec ards-db psql -U ards -d ards -c "
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname='ards' AND state='idle' AND state_change < now() - interval '10 minutes';"

# 调整连接池配置（backend/app/database.py）
# pool_size=10  # 减小连接池
# max_overflow=20
```

#### 问题3: 数据库迁移失败
```bash
# 查看迁移状态
docker-compose exec backend alembic current

# 标记迁移为完成（如果手动执行过）
docker-compose exec backend alembic stamp head

# 修复迁移冲突
docker-compose exec backend alembic history
docker-compose exec backend alembic merge heads
docker-compose exec backend alembic upgrade head
```

### 13.3 邮件发送失败

#### 问题1: SMTP连接超时
```bash
# 检查SMTP配置
docker-compose exec backend env | grep SMTP

# 测试SMTP连接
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

# 解决方案：
# 1. 检查防火墙规则
# 2. 验证SMTP服务器地址和端口
# 3. 确认SMTP用户名和密码正确
```

#### 问题2: 邮件被拒绝
```bash
# 查看后端日志
docker-compose logs backend | grep -i smtp

# 常见原因：
# a. 发件人地址不在白名单
# 解决: 在SMTP服务器添加 SMTP_FROM_EMAIL 到白名单

# b. 缺少SPF/DKIM记录
# 解决: 配置DNS记录

# c. 收件人地址无效
# 解决: 检查收件人组配置
```

### 13.4 调度任务不执行

#### 问题1: APScheduler未启动
```bash
# 检查后端日志
docker-compose logs backend | grep -i scheduler

# 预期输出:
# Job scheduler started
# Added job for task X with cron: ...

# 如果没有，检查启动流程
docker-compose restart backend
docker-compose logs -f backend
```

#### 问题2: Cron表达式错误
```bash
# 进入后端容器测试
docker-compose exec backend python

>>> from croniter import croniter
>>> from datetime import datetime
>>> cron = croniter('0 2 * * *', datetime.now())
>>> print(cron.get_next(datetime))  # 下次执行时间

# 修正Cron表达式后，在任务管理界面重新保存
```

#### 问题3: 任务执行失败
```bash
# 查看执行日志表
docker exec ards-db psql -U ards -d ards -c "
SELECT id, task_id, status, error_message, start_time
FROM execution_logs
WHERE status='FAILED'
ORDER BY start_time DESC
LIMIT 10;"

# 常见失败原因：
# a. SQL语法错误
# b. 数据源连接失败
# c. 查询超时
# d. 内存不足

# 手动重试任务
curl -X POST http://localhost:8001/api/v1/executions/{execution_id}/retry \
  -H "Authorization: Bearer $TOKEN"
```

### 13.5 磁盘空间不足

#### 问题排查
```bash
# 检查磁盘使用
df -h

# Docker空间占用
docker system df -v

# 清理步骤：

# 1. 清理旧的报表文件（容器内）
docker-compose exec backend find /app/reports -type f -mtime +30 -delete

# 2. 清理Docker悬空镜像
docker image prune -a

# 3. 清理未使用的容器和网络
docker system prune

# 4. 清理旧的数据库备份
find /backup/ards -type f -mtime +60 -delete

# 5. 数据库VACUUM（回收空间）
docker exec ards-db psql -U ards -d ards -c "VACUUM FULL;"
```

#### 配置自动清理
```bash
# 添加到crontab
# 每周日凌晨3点清理30天前的报表文件
0 3 * * 0 docker-compose exec -T backend find /app/reports -type f -mtime +30 -delete

# 每月1号凌晨4点清理Docker资源
0 4 1 * * docker system prune -a -f --filter "until=720h"
```

### 13.6 性能优化

#### 问题1: 查询缓慢
```bash
# 1. 开启慢查询日志
docker exec ards-db psql -U postgres -c "ALTER SYSTEM SET log_min_duration_statement = 1000;"
docker-compose restart db

# 2. 分析慢查询
docker exec ards-db psql -U ards -d ards -c "
SELECT query, calls, total_time, mean_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;"

# 3. 添加索引（根据实际查询）
docker exec ards-db psql -U ards -d ards -c "
CREATE INDEX idx_execution_logs_task_start
ON execution_logs(task_id, start_time DESC);"

# 4. 分析执行计划
docker exec ards-db psql -U ards -d ards -c "
EXPLAIN ANALYZE SELECT * FROM execution_logs WHERE task_id=1 ORDER BY start_time DESC;"
```

#### 问题2: 内存占用高
```bash
# 检查内存使用
docker stats --no-stream

# 优化PostgreSQL内存配置
# 修改docker-compose.yml
services:
  db:
    command: postgres -c shared_buffers=256MB -c effective_cache_size=1GB

# 限制容器内存
services:
  backend:
    mem_limit: 2g
    mem_reservation: 1g
```

## 14. 安全加固

### 14.1 修改默认密码
```bash
# 1. 数据库密码
docker-compose exec db psql -U postgres -c "
ALTER USER ards WITH PASSWORD 'NewSecurePassword123!';"

# 2. 管理员用户密码（通过API）
curl -X PUT http://localhost:8001/api/v1/users/1/password \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -d '{"old_password": "admin123", "new_password": "NewAdminPass123!"}'

# 3. 更新环境变量
vi backend/.env
# 修改 SECRET_KEY 和 ENCRYPTION_KEY
docker-compose restart backend
```

### 14.2 限制网络访问
```bash
# 修改docker-compose.yml，只暴露前端端口
services:
  backend:
    # 移除或注释掉ports，只在内网访问
    # ports:
    #   - "8001:8000"

  db:
    # 生产环境不暴露数据库端口
    # ports:
    #   - "5433:5432"
```

### 14.3 启用防火墙
```bash
# Ubuntu/Debian
sudo ufw allow 3008/tcp  # 前端
sudo ufw allow 443/tcp   # HTTPS
sudo ufw deny 8001/tcp   # 禁止外部访问后端
sudo ufw enable

# CentOS/RHEL
sudo firewall-cmd --permanent --add-port=3008/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --reload
```

## 15. 附录

### 15.1 实用脚本说明

项目在 `scripts/` 目录下提供了一系列运维脚本，用于简化日常管理任务：

| 脚本 | 路径 | 说明 |
|------|------|------|
| `start.sh` | `scripts/start.sh` | 启动所有服务（后台模式） |
| `stop.sh` | `scripts/stop.sh` | 停止所有服务 |
| `stop-service.sh` | `scripts/stop-service.sh` | 停止指定服务（选择性停止） |
| `restart-prod.sh` | `scripts/restart-prod.sh` | 生产环境重启（交互式菜单） |
| `restart-dev.sh` | `scripts/restart-dev.sh` | 开发环境重启（快速重启） |
| `export-database.sh` | `scripts/export-database.sh` | 导出数据库备份 |
| `export-images.sh` | `scripts/export-images.sh` | 导出Docker镜像（离线部署用） |
| `import-images.sh` | `scripts/import-images.sh` | 导入Docker镜像 |
| `init_db.py` | `scripts/init_db.py` | 初始化数据库和管理员账户 |
| `translate_db_zh_to_en.py` | `scripts/translate_db_zh_to_en.py` | 数据库字段中英文翻译工具 |
| `translate_db_zh_to_en.md` | `scripts/translate_db_zh_to_en.md` | 翻译脚本使用说明文档 |

#### 15.1.1 服务管理脚本

**基本启停脚本**
```bash
# 启动所有服务
./scripts/start.sh

# 停止所有服务
./scripts/stop.sh
```

**restart-prod.sh - 生产环境重启脚本**

提供交互式菜单，适合生产环境谨慎操作：
```bash
./scripts/restart-prod.sh

# 交互式菜单选项：
# 1 - 仅重启（适用于配置变更）
#     - 停止容器
#     - 重新启动容器
#     - 不重新构建镜像
#
# 2 - 重建后重启（适用于代码变更，使用缓存）
#     - 停止容器
#     - 使用缓存重新构建镜像
#     - 启动容器
#
# 3 - 完全重建（适用于大版本升级，不使用缓存）
#     - 停止容器
#     - 无缓存重新构建镜像
#     - 启动容器
#     - 执行数据库迁移
```

**restart-dev.sh - 开发环境快速重启脚本**

与 `restart-prod.sh` 的区别：
- 无交互式菜单，直接执行重启
- 使用较短的等待超时时间
- 适合开发调试时频繁重启

```bash
./scripts/restart-dev.sh
# 自动执行：停止 → 使用缓存重建 → 启动
```

#### 15.1.2 数据库管理脚本

**export-database.sh - 数据库备份脚本**

导出PostgreSQL数据库为SQL文件：
```bash
./scripts/export-database.sh

# 输出文件示例:
# backup/ards_backup_20251212_143022.sql
```

备份文件保存在 `backup/` 目录下，文件名包含时间戳。

**init_db.py - 数据库初始化脚本**

创建默认管理员账户（首次部署时使用）：
```bash
# 使用默认管理员账户 (admin/admin123)
docker-compose exec backend python ../scripts/init_db.py

# 或在容器外执行（需要配置环境变量）
cd backend
python ../scripts/init_db.py
```

> **init_db.py 脚本说明**：
> - 版本修复: 早期版本使用错误字段名 `hashed_password`，现已修正为 `password_hash`
> - 字段一致性: 与 SQLAlchemy 模型 `User.password_hash` 保持一致
> - 幂等性: 脚本会检查管理员是否已存在，避免重复创建
> - 默认密码: admin/admin123（**生产环境部署后请立即修改密码**）

**translate_db_zh_to_en.py - 数据库翻译工具**

用于将数据库中的中文字段翻译为英文（国际化支持）：
```bash
docker-compose exec backend python ../scripts/translate_db_zh_to_en.py
```

#### 15.1.3 Docker镜像管理脚本

用于在无网络环境下部署系统。

**export-images.sh - 导出Docker镜像**

将所有ARDS相关的Docker镜像导出为tar文件：
```bash
./scripts/export-images.sh

# 输出文件保存在 images/ 目录下：
# - ards-backend.tar
# - ards-frontend.tar
# - postgres-15-alpine.tar
# - redis-7-alpine.tar
```

**import-images.sh - 导入Docker镜像**

从tar文件导入Docker镜像（离线环境部署）：
```bash
./scripts/import-images.sh

# 自动加载 images/ 目录下的所有 .tar 文件
```

**离线部署流程**：
```bash
# 在有网络的机器上：
1. ./scripts/export-images.sh
2. 将 images/ 目录和代码打包

# 在离线机器上：
1. 解压代码和镜像包
2. ./scripts/import-images.sh
3. ./scripts/start.sh
```

### 15.2 常用命令速查

```bash
# 快速启动
docker-compose up -d

# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f backend

# 重启服务
docker-compose restart backend

# 进入容器
docker-compose exec backend bash

# 数据库迁移
docker-compose exec backend alembic upgrade head

# 数据库备份
docker exec ards-db pg_dump -U ards -d ards > backup.sql

# 健康检查
curl http://localhost:8001/health

# 清理资源
docker system prune -a
```

### 15.3 环境变量速查表

| 变量 | 说明 | 默认值 |
|------|------|--------|
| DATABASE_URL | 数据库连接 | postgresql+asyncpg://ards:password@db:5432/ards |
| REDIS_URL | Redis连接 | redis://redis:6379/0 |
| SECRET_KEY | JWT密钥 | change-this-secret-key |
| ENCRYPTION_KEY | AES密钥 | change-this-32-byte-key-here!!! |
| SMTP_HOST | 邮件服务器 | smtp.example.com |
| SMTP_PORT | SMTP端口 | 587 |
| DEFAULT_MAX_ROWS | 最大查询行数 | 50000 |

### 15.4 技术支持

- 项目文档: `docs/`
- 问题反馈: GitHub Issues
- 邮件支持: support@bank.com
- 内部文档: http://wiki.bank.com/ards

---

**文档版本**: v1.3.0
**最后更新**: 2025-12-15
**维护团队**: IT运维部

**更新历史**:
- v1.3.0 (2025-12-15):
  - **环境变量配置修正**:
    - 修正 `DATABASE_URL` 默认密码：`password` → `ards_password`（与 .env.example 一致）
    - 新增 `⚪ 已读取未使用` 状态分类，区分已读取但未实际使用的变量
    - 修正 `REDIS_URL` 状态：从"🔵 规划中"改为"⚪ 已读取未使用"（变量已在 config.py 中读取）
  - **脚本列表补充**:
    - 添加 `stop-service.sh` 脚本（停止指定服务）
    - 添加 `translate_db_zh_to_en.md` 翻译脚本说明文档
  - **新增附录B: 生产环境快速参考**:
    - B.1 端口配置速查表（含容器名、端口映射、状态检查）
    - B.2 数据库连接配置（WSL IP 方案、localhost 方案、用户说明、故障排查）
    - B.3 生产环境目录结构（/data/apps/devpm/ 完整结构及离线部署流程）
- v1.2.0 (2025-12-14):
  - **环境变量配置优化**:
    - 添加"实现状态"列，清晰区分已实现(✅)和规划中(🔵)的变量
    - 明确标注 `REDIS_URL`、`REFRESH_TOKEN_EXPIRE_DAYS`、`SMTP_USE_TLS`、`REPORT_RETENTION_DAYS`、`LOG_LEVEL` 为规划中/未实现功能
    - 补充各未实现变量的详细说明和替代方案
  - **Redis依赖说明修正**:
    - 明确Redis为可选组件（非必需），当前调度器使用内存存储（MemoryJobStore）
    - 说明Redis预留用于未来扩展（分布式任务队列、缓存等）
  - **数据库初始化说明完善**:
    - 添加开发环境与生产环境初始化方式对比表
    - 明确 `create_all()` 和 Alembic 的适用场景和优缺点
    - 强调生产环境必须使用Alembic迁移（可追踪版本、支持回滚）
  - **init_db.py修复说明**:
    - 补充脚本版本修复说明（字段名从 `hashed_password` 修正为 `password_hash`）
    - 说明字段与 SQLAlchemy 模型 `User.password_hash` 的一致性
    - 添加脚本幂等性和默认密码安全提示
  - **数据库密码配置优化**:
    - 补充数据库连接字符串注意事项（密码一致性、主机名差异、特殊字符编码）
    - 添加密码URL编码示例（如 @ 编码为 %40）
  - 所有脚本已在文档中完整说明（v1.1.0已包含）
- v1.1.0 (2025-12-14):
  - 添加实用脚本说明（所有scripts/目录下的脚本）
  - 初步修正环境变量配置状态
  - 明确Redis为可选组件
  - 补充数据库初始化方式说明
  - 添加Alembic配置注意事项
- v1.0.0 (2025-12-12): 初始版本

---

## 附录B: 生产环境快速参考

### B.1 端口配置速查

| 服务 | 容器名 | 宿主机端口 | 容器内端口 | 状态检查 |
|------|--------|-----------|-----------|----------|
| Frontend | ards-frontend | 3008 | 80 | Up |
| Backend | ards-backend | 8001 | 8000 | Up |
| Database | ards-db | 5433 | 5432 | Up (健康检查) |
| Redis | ards-redis | 7379 | 6379 | Up (健康检查) |

**访问地址**: http://localhost:3008

**端口变更历史**:
- Frontend: 3002 → 3008
- Redis: 6379 → 7379

### B.2 数据库连接配置

#### 方案1: 使用 WSL IP（适用于 Windows 宿主机连接 WSL 中的 Docker）

| 参数 | 值 |
|------|------|
| 主机 | 172.22.150.176 (WSL IP，实际值可能不同) |
| 端口 | 5433 |
| 数据库 | ards |
| 用户名 | ards |
| 密码 | ards202512 |

> 获取 WSL IP: 在 WSL 中运行 `hostname -I | awk '{print $1}'`

#### 方案2: 使用 localhost（适用于同一环境内连接）

| 参数 | 值 |
|------|------|
| 主机 | 127.0.0.1 |
| 端口 | 5433 |
| 数据库 | ards |
| 用户名 | ards |
| 密码 | ards202512 |

#### 数据库用户说明

| 用户 | 密码 | 用途 |
|------|------|------|
| ards | ards_password_change_in_production | 后端服务连接（Docker 内部） |
| navicat | ards202512 | Navicat/DBeaver 本地连接 |

> **注意**:
> - Docker 容器内后端使用 `ards` 用户，DATABASE_URL 配置为:
>   `postgresql+asyncpg://ards:ards_password_change_in_production@db:5432/ards`
> - 外部数据库工具（如 Navicat）使用 `navicat` 用户或 `ards` 用户均可

#### 数据库连接故障排查

1. **删除旧连接**: 在 Navicat 中删除旧的连接配置，重新创建
2. **禁用 SSL**: 确保没有勾选 "使用 SSL"
3. **防火墙检查**: 检查 Windows 防火墙是否放行 5433 端口
4. **端口验证**: 运行 `netstat -tuln | grep 5433` 确认端口监听

### B.3 生产环境目录结构

```
/data/apps/devpm/
├── config/
│   ├── docker-compose.prod.yml    # 生产环境 Docker Compose 配置
│   └── .env.production            # 生产环境环境变量
├── image/                         # 上传新镜像到此目录
│   └── devpm-app-images-YYYYMMDD.tar.gz
├── scripts/
│   ├── import-images.sh           # 导入镜像脚本
│   └── restart-prod.sh            # 生产环境重启脚本
└── volume/                        # Docker 数据卷挂载目录
```

#### 目录用途说明

| 目录 | 用途 | 说明 |
|------|------|------|
| `config/` | 配置文件 | 存放生产环境专用配置 |
| `image/` | 镜像文件 | 离线部署时上传 `.tar.gz` 镜像包 |
| `scripts/` | 运维脚本 | 生产环境专用脚本 |
| `volume/` | 数据存储 | PostgreSQL、Redis 数据持久化 |

#### 离线部署流程

```bash
# 1. 上传镜像包到 image/ 目录
scp devpm-app-images-20251215.tar.gz user@server:/data/apps/devpm/image/

# 2. 导入镜像
cd /data/apps/devpm/scripts
./import-images.sh

# 3. 重启服务
./restart-prod.sh
```
