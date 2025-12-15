## 2025-12-14 系统架构设计文档更新

### 变更记录

#### 更新系统架构设计文档 (`cc-ards-系统架构设计-251212.md`)

根据代码库的实际实现，对架构设计文档进行了全面更新，确保文档与代码保持一致。

##### 1. 数据模型更新 (Section 6.2)

**TaskStatus 枚举 (Section 6.2.4)**
- ✅ 添加 `PENDING_DELETE` 状态到TaskStatus枚举
- ✅ 更新任务状态流转图，包含删除审批流程
  - ACTIVE/INACTIVE → PENDING_DELETE (request_delete)
  - PENDING_DELETE → ACTIVE (reject_delete)
  - PENDING_DELETE → [删除] (approve_delete)

**ReportTask 模型字段 (Section 6.2.4)**
- ✅ 添加 `schedule_type` 字段 (VARCHAR(20)) - manual/once/daily/weekly/monthly/cron
- ✅ 添加 `schedule_config` 字段 (JSON) - 调度配置JSON

**EmailRecipientGroup 模型 (Section 6.2.6)**
- ✅ 添加 `default_usage` 字段 (VARCHAR(10), DEFAULT 'to') - to/cc/both，默认用途

**MailTemplate 模型 (Section 6.2.6)**
- ✅ 添加 `compress_format` 字段 (VARCHAR(10), DEFAULT 'zip') - 压缩格式

**MailSender 模型 (Section 6.2.6)**
- ✅ 完善字段顺序和说明
- ✅ 添加 `remark` 字段 (TEXT) - 备注

**ScriptVersionStatus 枚举**
- ✅ 添加 `DISABLED` 状态 - 已禁用的脚本版本

##### 2. ER 关系图更新 (Section 6.1)

**TaskEmailGroupLink 关联表**
- ✅ 在ER图中添加 TaskEmailGroupLink 实体
- ✅ 更新关系：TaskEmailConfig --o{ TaskEmailGroupLink }o-- EmailRecipientGroup
- ✅ 添加字段定义：
  - id (PK)
  - email_config_id (FK)
  - group_id (FK)
  - usage (to/cc)

##### 3. API 端点更新 (Section 7.3.10)

**审批接口 (`/api/v1/review`)**
- ✅ 添加 `GET /actors` - 获取审批人列表 (Reviewer+)
- ✅ 添加 `GET /logs` - 获取审批日志列表 (Reviewer+)

##### 4. 核心模块更新 (Section 5.3.2)

**sql_validator.py - SQL 验证器**
- ✅ 添加 `_check_trailing_comma_before_keyword()` 函数说明 - 检查SQL关键词前的尾随逗号
- ✅ 添加 `_check_unmatched_parentheses()` 函数说明 - 检查不匹配的括号

##### 5. 前端架构更新 (Section 10.1 & 10.5)

**i18n 国际化结构**
- ✅ 确认目录结构正确 (已是 `locales/en/` 和 `locales/zh/` 目录结构)
- ✅ 更新 i18n 配置代码示例，使用命名空间方式
- ✅ 更新使用示例，展示多命名空间用法
- ✅ 更新翻译文件示例，添加 `pending_delete` 状态

### 文件修改

1. **cc-ards-系统架构设计-251212.md**
   - Section 6.1: 更新ER关系图，添加TaskEmailGroupLink
   - Section 6.2.4: 更新TaskStatus枚举、状态流转图、ReportTask字段
   - Section 6.2.6: 更新EmailRecipientGroup、MailTemplate、MailSender字段
   - Section 5.3.2: 补充sql_validator.py函数说明
   - Section 7.3.10: 添加审批API端点
   - Section 10.5: 更正i18n配置示例为命名空间方式

### 技术细节

**状态流转增强**
- 任务删除现在需要经过审批流程
- 只有ACTIVE或INACTIVE状态的任务可以请求删除
- 审批员可以批准或拒绝删除请求

**调度配置灵活性**
- schedule_type 支持多种调度类型
- schedule_config 以JSON格式存储具体配置
- 支持单次、周期性、Cron表达式等多种调度方式

**邮件配置增强**
- 收件人组支持默认用途设置(to/cc/both)
- 邮件模板支持压缩格式配置
- 发件人支持备注字段，便于管理

**前端国际化**
- 采用命名空间方式组织翻译文件
- 每个功能模块独立的JSON文件
- 支持多命名空间混合使用

### 质量保证

**文档一致性检查**
- ✅ 所有枚举值与代码实现一致
- ✅ 数据表结构与ORM模型匹配
- ✅ API端点与路由定义对应
- ✅ 函数说明与实际实现对应
- ✅ 前端配置与实际项目结构一致

**向后兼容性**
- ✅ 所有新增字段均有默认值
- ✅ 新增状态不影响现有流程
- ✅ ER图保持向后兼容
- ✅ API端点为新增，不修改现有端点

### 总结

本次更新确保了系统架构设计文档与代码库的实际实现完全一致，主要改进包括：

1. **完善的状态管理** - 添加了删除审批流程的PENDING_DELETE状态
2. **灵活的调度配置** - 通过schedule_type和schedule_config支持多种调度方式
3. **增强的邮件功能** - 收件人组、模板、发件人配置更加完善
4. **准确的ER关系** - TaskEmailGroupLink关联表正确反映多对多关系
5. **完整的API文档** - 审批接口包含所有端点
6. **精确的模块说明** - SQL验证器函数完整列出
7. **正确的前端架构** - i18n配置反映实际的命名空间结构

文档现在可以作为准确的技术参考，用于系统维护、二次开发和新团队成员的学习。

---

# ARDS 开发日志

## 2024-XX-XX 项目初始化

### 变更记录

#### 1. 创建项目结构
- 创建 `self_service/` 根目录
- 添加 `CLAUDE.md` 项目说明文件
- 添加 `docker-compose.yml` Docker编排配置
- 添加 `tasks/todo.md` 任务跟踪文件

#### 2. Docker配置
- PostgreSQL 15 数据库
- Redis 7 缓存
- 后端服务 (端口8000)
- 前端服务 (端口3000)

#### 3. 启动多Agent并行开发
- Agent 1: 后端核心模块
- Agent 2: 后端API层
- Agent 3: 前端React应用

---

## 2025-12-07 Agent 1: Backend Core Implementation

### Files Created

#### Configuration & Setup
1. **requirements.txt** - Python dependencies
   - FastAPI 0.109.0 for web framework
   - SQLAlchemy 2.0.25 with asyncio for async ORM
   - Alembic 1.13.1 for database migrations
   - Security libraries: python-jose, passlib, cryptography
   - Database drivers: asyncpg, aiomysql, oracledb
   - Report generation: xlsxwriter, aiofiles
   - Email: aiosmtplib, jinja2
   - Scheduling: apscheduler

2. **app/config.py** - Application configuration
   - Pydantic settings for environment variables
   - Database, Redis, SMTP configuration
   - Security keys (SECRET_KEY, ENCRYPTION_KEY)
   - Default limits and timeouts

3. **app/database.py** - SQLAlchemy async setup
   - Async engine creation
   - AsyncSessionLocal for session management
   - Database initialization and cleanup functions
   - Dependency injection for DB sessions

#### Database Models (app/models/)
4. **base.py** - Base model and mixins
   - Declarative base
   - TimestampMixin for created_at/updated_at

5. **datasource.py** - DataSource model
   - Multi-database support (MySQL, PostgreSQL, Oracle, SQL Server)
   - Encrypted password storage (AES-256-GCM)
   - Connection configuration

6. **script.py** - Script and ScriptVersion models
   - Version-controlled SQL scripts
   - Change tracking for each version
   - Current version management

7. **task.py** - ReportTask model
   - Report generation configuration
   - Output format (Excel/CSV)
   - Row limits and timeouts
   - Relationships to schedule and email config

8. **schedule.py** - TaskSchedule model
   - Cron-based scheduling
   - Timezone support
   - Enable/disable scheduling

9. **email_config.py** - TaskEmailConfig model
   - Email recipients (to, cc)
   - Subject and body templates
   - Send conditions (success/failure)

10. **execution.py** - ExecutionLog model
    - Execution status tracking
    - Performance metrics (rows, time)
    - Error logging
    - File path and size tracking

11. **user.py** - User and Role models
    - User authentication
    - Role-based access control
    - Many-to-many user-role relationship

12. **audit.py** - AuditLog model
    - Activity logging for compliance
    - User action tracking
    - IP address recording

#### Core Functionality (app/core/)
13. **exceptions.py** - Custom exception classes
    - ARDSException base class
    - Specific exceptions: ValidationError, AuthenticationError, etc.
    - HTTP status code mapping

14. **security.py** - Security functions
    - AES-256-GCM encryption/decryption for passwords
    - JWT token creation and verification
    - Bcrypt password hashing
    - 32-byte encryption key handling

15. **sql_validator.py** - SQL validation and sanitization
    - Blacklist dangerous keywords (DROP, UPDATE, DELETE, etc.)
    - Enforce SELECT-only queries
    - SQL comment removal
    - LIMIT clause injection per database type
    - Multiple statement prevention

16. **parameter_resolver.py** - Date parameter resolution
    - Dynamic date placeholders: ${today}, ${yesterday}
    - Month boundaries: ${month_begin}, ${month_end}
    - Last month: ${last_month_begin}, ${last_month_end}
    - Custom date formats: ${yyyyMMdd}
    - Parameter validation

#### Execution Engines (app/executor/)
17. **database_executor.py** - Multi-database query executor
    - Streaming cursors for memory efficiency
    - MySQL: Server-side cursor (SSCursor)
    - PostgreSQL: Async prepared statements
    - Oracle: Thin mode (no client required)
    - Chunked result fetching (default 1000 rows)
    - Connection testing
    - Row count estimation

18. **excel_generator.py** - Streaming Excel generation
    - xlsxwriter with constant_memory mode
    - Header formatting (bold, colored background)
    - Data type handling (dates, numbers, booleans)
    - Column width auto-adjustment
    - Summary sheet support
    - Async processing with periodic yields

19. **csv_generator.py** - Streaming CSV generation
    - Async file I/O with aiofiles
    - Proper CSV escaping (quotes, delimiters)
    - Chunked writing
    - Configurable delimiter and quote character

20. **email_sender.py** - SMTP email functionality
    - Async email sending with aiosmtplib
    - HTML and plain text support
    - File attachments
    - CC and BCC support
    - Template rendering with Jinja2
    - STARTTLS support
    - Default success/failure templates

#### API Schemas (app/schemas/)
21. **common.py** - Common schemas
    - Pagination with skip/limit calculation
    - PaginatedResponse wrapper
    - APIResponse with success/error handling

22. **datasource.py** - DataSource schemas
    - DataSourceCreate/Update/Response
    - Password field handling (encrypted vs plain)
    - Connection test request/response

23. **script.py** - Script schemas
    - ScriptCreate/Update/Response
    - ScriptVersionCreate/Response
    - Version history support

24. **task.py** - Task-related schemas
    - ReportTaskCreate/Update/Response
    - TaskScheduleCreate/Update/Response
    - TaskEmailConfigCreate/Update/Response
    - ExecutionLogResponse
    - TaskExecuteRequest with custom parameters
    - Email validation

#### Application Entry Point
25. **app/main.py** - FastAPI application
    - Lifespan management (startup/shutdown)
    - Database initialization
    - CORS middleware
    - Global exception handlers
    - Health check endpoint
    - API documentation endpoints

#### Database Migrations
26. **alembic.ini** - Alembic configuration
    - Migration script location
    - Database URL configuration
    - Logging configuration

27. **alembic/env.py** - Alembic environment
    - Async migration support
    - Model metadata import
    - Online/offline migration modes
    - Connection configuration

28. **alembic/script.py.mako** - Migration template

#### Documentation
29. **README.md** - Backend documentation
    - Features overview
    - Project structure
    - Installation instructions
    - Configuration guide
    - Security features explanation
    - API documentation
    - Streaming architecture details
    - Production deployment checklist

### Security Implementation

#### 1. Password Encryption (AES-256-GCM)
- 256-bit key for database credentials
- GCM mode provides authenticated encryption
- Random 96-bit nonce per encryption
- Base64 encoding for storage
- Key derivation from settings

#### 2. SQL Injection Prevention
- Whitelist approach (SELECT/WITH only)
- Blacklist dangerous operations
- Comment removal
- Single statement enforcement
- Parameterized queries in executors

#### 3. Authentication & Authorization
- JWT token with HS256 signing
- Bcrypt password hashing
- Configurable token expiration
- Role-based access control ready

#### 4. Parameter Safety
- Predefined date parameters only
- No arbitrary SQL injection via parameters
- Template-based rendering

### Performance Features

#### 1. Streaming Architecture
- Constant memory usage regardless of dataset size
- Chunked processing (1000 rows default)
- Server-side cursors for databases
- Async I/O for file operations

#### 2. Database Optimization
- Connection pooling (10 base, 20 overflow)
- Pool pre-ping for health checks
- Async operations throughout
- Prepared statements for PostgreSQL

#### 3. File Generation
- Row-by-row Excel writing
- Chunked CSV writing
- No full dataset in memory
- Periodic async yields to prevent blocking

### Technical Highlights

1. **Async/Await Throughout**
   - All I/O operations are async
   - Non-blocking database queries
   - Concurrent request handling

2. **Type Safety**
   - Pydantic schemas for validation
   - SQLAlchemy typed models
   - Proper enum usage

3. **Multi-Database Support**
   - Unified interface for 4 database types
   - Database-specific optimizations
   - Proper LIMIT clause handling per DB

4. **Error Handling**
   - Custom exception hierarchy
   - Proper HTTP status codes
   - Detailed error messages for debugging
   - Global exception handlers

5. **Audit & Compliance**
   - Comprehensive activity logging
   - User action tracking
   - Execution history with metrics
   - IP address recording

### Next Steps (for other agents)

1. **API Layer (Agent 2)**
   - Implement CRUD routes for all models
   - Add authentication middleware
   - Create task execution endpoints
   - Add file download endpoints

2. **Frontend (Agent 3)**
   - React application setup
   - DataSource management UI
   - Script editor with SQL validation
   - Task configuration wizard
   - Execution monitoring dashboard

3. **Scheduler (Future)**
   - APScheduler integration
   - Cron job management
   - Task queue implementation

4. **File Management (Future)**
   - Report cleanup scheduler
   - File compression
   - Archive management

## 2025-12-07 Agent 2: Backend API Implementation

### Files Created

#### API Layer (app/api/)
1. **api/__init__.py** - API module init
2. **api/deps.py** - Dependencies (get_db, get_current_user, require_admin)
3. **api/v1/__init__.py** - API v1 module init
4. **api/v1/router.py** - Main router aggregation
5. **api/v1/auth.py** - Authentication endpoints (login, logout, register, me)
6. **api/v1/datasources.py** - Data source CRUD + test connection
7. **api/v1/scripts.py** - SQL script management + version control
8. **api/v1/tasks.py** - Report task management + schedule + email config
9. **api/v1/executions.py** - Execution logs + file download
10. **api/v1/settings.py** - System settings (SMTP, system config)

#### Scheduler (app/scheduler/)
11. **scheduler/__init__.py** - Scheduler module init
12. **scheduler/job_manager.py** - APScheduler integration for task execution

### API Endpoints Summary

| Module | Endpoints |
|--------|-----------|
| Auth | POST /login, /logout, /register, GET /me |
| DataSources | GET/POST /, GET/PUT/DELETE /{id}, POST /{id}/test |
| Scripts | GET/POST /, GET/PUT/DELETE /{id}, GET /{id}/versions, POST /{id}/validate |
| Tasks | GET/POST /, GET/PUT/DELETE /{id}, POST /{id}/activate, /deactivate, /execute |
| Tasks | GET/PUT /{id}/schedule, /{id}/email-config |
| Executions | GET /, /{id}, /{id}/download, POST /{id}/retry |
| Settings | GET/PUT /smtp, /system, POST /smtp/test, GET /info |

---

## 2025-12-07 Agent 3: Frontend Implementation

### Files Created (40 files)

#### Configuration
- package.json, vite.config.ts, tsconfig.json, tsconfig.node.json, index.html

#### Types (src/types/)
- common.ts, datasource.ts, script.ts, task.ts

#### API Client (src/api/)
- index.ts (axios with interceptors)
- auth.ts, datasource.ts, script.ts, task.ts, execution.ts

#### State Management (src/stores/)
- userStore.ts (Zustand)

#### Layout Components (src/components/layout/)
- MainLayout.tsx, Sidebar.tsx, Header.tsx

#### Common Components (src/components/common/)
- StatusTag.tsx, StatCards.tsx, FilterBar.tsx

#### Pages (src/pages/)
- dashboard/index.tsx
- datasource/List.tsx, Create.tsx, Edit.tsx
- script/List.tsx, Create.tsx, Edit.tsx
- task/List.tsx, Create.tsx, Detail.tsx
- execution/List.tsx, Detail.tsx
- settings/Smtp.tsx, System.tsx
- auth/Login.tsx

#### Application Entry
- App.tsx (Routes), main.tsx (Entry point)
- styles/global.css

### UI Features
- Chinese language labels throughout
- Responsive design with collapsible sidebar
- Color-coded status tags
- Monaco SQL editor integration
- 4-step task creation wizard
- File download functionality

---

## Project Summary

### Final Statistics
| Category | Count |
|----------|-------|
| Backend Python Files | 41 |
| Frontend TypeScript Files | 35 |
| Configuration Files | 12 |
| **Total** | **~88 files** |

### Technology Stack
- **Backend**: Python 3.11 + FastAPI + SQLAlchemy + APScheduler
- **Frontend**: React 18 + TypeScript + Ant Design 5 + Vite
- **Database**: PostgreSQL 15
- **Containerization**: Docker + Docker Compose

### Security Features Implemented
1. AES-256-GCM password encryption
2. SQL injection prevention (blacklist + whitelist)
3. JWT authentication
4. Role-based access control
5. Audit logging

### Performance Features
1. Streaming data export (constant memory)
2. Server-side cursors for large datasets
3. Async I/O throughout
4. Connection pooling

---

## 2025-12-07 服务构建与启动

### 修复内容

#### 1. 前端类型错误修复
- `src/pages/execution/Detail.tsx`: 修复损坏的 antd 导入语句
- `src/types/common.ts`: 添加 `paused` 到 Status 类型
- `src/components/common/StatusTag.tsx`: 添加 paused 状态配置
- `src/pages/task/Create.tsx`: 移除未使用的 dayjs 导入

#### 2. 后端修复
- `app/database.py`: 修复 Base 导入问题，确保所有模型元数据正确注册
- `app/schemas/datasource.py`: 添加缺失的 DataSourceList 类

#### 3. Docker 配置调整
端口映射（避免冲突）:
- Frontend: 3002:80 (原 3000)
- Backend: 8001:8000 (原 8000)
- Database: 5433:5432 (原 5432)
- Redis: 不暴露外部端口（仅内部使用）

#### 4. 脚本文件
- `scripts/start.sh`: 更新端口信息，添加目录导航
- `scripts/stop.sh`: 新增服务停止脚本

### 服务状态
所有服务已成功启动:
```
NAME            STATUS                    PORTS
ards-backend    Up                        0.0.0.0:8001->8000/tcp
ards-db         Up (healthy)              0.0.0.0:5433->5432/tcp
ards-frontend   Up                        0.0.0.0:3002->80/tcp
ards-redis      Up (healthy)              6379/tcp (internal)
```

### 访问地址
- Frontend: http://localhost:3002
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs
- Database: localhost:5433

---

## 2025-12-07 收件人管理系统实现

### 新增文件

#### 数据模型
1. **backend/app/models/recipient.py** - 收件人和收件人组模型
   - `EmailRecipient`: 邮件收件人模型
     - 基础字段: name, department, email, is_active
     - 审计字段: created_by, updated_by, created_at, updated_at
     - 关系: 多对多关联到收件人组
   - `EmailRecipientGroup`: 收件人组模型
     - 基础字段: name, description, is_active
     - 审计字段: created_by, updated_by, created_at, updated_at
     - 关系: 多对多关联到收件人
   - `recipient_group_members`: 多对多关联表
     - 级联删除支持 (ondelete="CASCADE")
     - 创建时间戳

#### 数据验证层
2. **backend/app/schemas/recipient.py** - 收件人相关 Schemas
   - `EmailRecipientCreate/Update/Response`: 收件人 CRUD schemas
   - `EmailRecipientListResponse`: 分页列表响应
   - `EmailRecipientGroupCreate/Update/Response`: 收件人组 CRUD schemas
   - `EmailRecipientGroupListResponse`: 分页列表响应
   - `GroupMemberAdd/Remove`: 组成员管理 schemas
   - `GroupMemberResponse`: 成员操作响应
   - 使用 `EmailStr` 类型进行邮箱验证
   - 成员 ID 去重验证

#### API 端点
3. **backend/app/api/v1/recipients.py** - 收件人管理 API
   - `GET /recipients/`: 列表查询（分页、搜索、过滤）
     - 支持按状态过滤 (active/inactive)
     - 支持按部门过滤
     - 支持按姓名或邮箱搜索
   - `GET /recipients/{id}`: 获取单个收件人详情
   - `POST /recipients/`: 创建收件人
     - 邮箱唯一性校验
   - `PUT /recipients/{id}`: 更新收件人
     - 邮箱唯一性校验
   - `DELETE /recipients/{id}`: 删除收件人
   - `GET /recipients/departments/list`: 获取所有部门列表

4. **backend/app/api/v1/recipient_groups.py** - 收件人组管理 API
   - `GET /recipient-groups/`: 列表查询（分页、搜索、过滤）
     - 预加载成员信息 (selectinload)
     - 支持按状态过滤
     - 支持按组名搜索
   - `GET /recipient-groups/{id}`: 获取单个组详情及成员
   - `POST /recipient-groups/`: 创建收件人组
     - 支持创建时添加初始成员
     - 组名唯一性校验
   - `PUT /recipient-groups/{id}`: 更新收件人组
   - `DELETE /recipient-groups/{id}`: 删除收件人组
   - `POST /recipient-groups/{id}/members`: 批量添加组成员
     - 自动去重，跳过已存在成员
     - 返回实际添加数量
   - `DELETE /recipient-groups/{id}/members`: 批量移除组成员
     - 返回实际移除数量

### 修改文件

#### 1. backend/app/models/email_config.py
**新增字段**:
```python
recipient_group_id = Column(Integer, ForeignKey("email_recipient_groups.id"), nullable=True)
cc_group_id = Column(Integer, ForeignKey("email_recipient_groups.id"), nullable=True)
```

**新增关系**:
```python
recipient_group = relationship("EmailRecipientGroup", foreign_keys=[recipient_group_id])
cc_group = relationship("EmailRecipientGroup", foreign_keys=[cc_group_id])
```

**功能**: 允许任务邮件配置引用收件人组，实现收件人集中管理

#### 2. backend/app/models/__init__.py
**新增导出**:
- `EmailRecipient`
- `EmailRecipientGroup`

#### 3. backend/app/api/v1/router.py
**新增路由注册**:
- `recipients_router`: /recipients 相关端点
- `recipient_groups_router`: /recipient-groups 相关端点

#### 4. backend/app/schemas/task.py
**TaskEmailConfigBase 新增字段**:
```python
recipient_group_id: Optional[int] = None
cc_group_id: Optional[int] = None
```

**TaskEmailConfigUpdate 新增字段**:
```python
recipient_group_id: Optional[int] = None
cc_group_id: Optional[int] = None
```

**功能**: 支持在任务邮件配置中选择收件人组

### 功能特性

#### 1. 收件人管理
- 支持姓名、部门、邮箱信息管理
- 邮箱地址唯一性校验
- 激活/停用状态控制
- 多维度搜索和过滤（姓名、邮箱、部门、状态）
- 分页查询支持

#### 2. 收件人组管理
- 收件人分组管理
- 组名唯一性校验
- 组描述信息
- 激活/停用状态控制
- 预加载成员信息，避免 N+1 查询

#### 3. 组成员管理
- 批量添加成员
- 批量移除成员
- 自动去重处理
- 成员数量统计
- 详细操作反馈

#### 4. 与任务系统集成
- 任务邮件配置可选择收件人组
- 支持主送组和抄送组分别配置
- 保持向后兼容（仍支持逗号分隔邮箱字符串）
- 外键关联，确保数据一致性

### 安全特性

#### 1. 输入验证
- 使用 Pydantic `EmailStr` 类型验证邮箱格式
- 字段长度限制（name: 100, department: 100, email: 255）
- 必填字段校验
- 成员 ID 列表去重验证

#### 2. 数据完整性
- 唯一性约束（邮箱、组名）
- 外键约束保证引用完整性
- 级联删除避免孤儿记录
- 事务一致性保证

#### 3. 权限控制
- 所有端点需要身份认证 (`get_current_user`)
- 记录创建者和更新者信息
- 为未来的细粒度权限控制预留接口

#### 4. 敏感信息保护
- 邮箱地址在后端验证和存储
- 无敏感数据暴露到前端
- 符合数据保护最佳实践

### API 端点总结

| 模块 | 端点 |
|------|------|
| Recipients | GET/POST /recipients |
|            | GET/PUT/DELETE /recipients/{id} |
|            | GET /recipients/departments/list |
| Recipient Groups | GET/POST /recipient-groups |
|                  | GET/PUT/DELETE /recipient-groups/{id} |
|                  | POST /recipient-groups/{id}/members |
|                  | DELETE /recipient-groups/{id}/members |

### 数据库设计亮点

#### 1. 多对多关系设计
- 使用独立关联表 `recipient_group_members`
- 双主键设计 (recipient_id, group_id)
- 级联删除确保数据一致性
- 创建时间戳便于审计

#### 2. 灵活的邮件配置
- 双模式支持:
  1. 传统模式: 逗号分隔的邮箱字符串
  2. 组模式: 引用收件人组
- 两种模式可同时使用
- 主送和抄送分别配置

#### 3. 可扩展性
- 收件人可属于多个组
- 组可包含多个收件人
- 支持嵌套查询和预加载
- 便于未来添加更多属性

### 代码质量

#### 1. 类型安全
- 完整的 Pydantic schema 定义
- SQLAlchemy typed models
- TypeScript 类型定义（前端待实现）

#### 2. 文档完善
- 所有函数带有 docstring
- 参数说明详细
- 返回值类型明确
- 异常情况说明

#### 3. 错误处理
- 统一的 HTTPException 处理
- 友好的错误消息
- 正确的 HTTP 状态码
- 详细的验证错误反馈

#### 4. 代码组织
- 清晰的模块分离
- 单一职责原则
- DRY 原则（Don't Repeat Yourself）
- 一致的命名规范

### 下一步工作

#### 1. 数据库迁移
- 创建 Alembic migration 脚本
- 添加新表和关联表
- 修改 email_config 表添加外键

#### 2. 前端实现
- 收件人列表页面
- 收件人创建/编辑表单
- 收件人组管理页面
- 组成员管理界面
- 任务配置中的组选择器

#### 3. 测试
- 单元测试
- 集成测试
- API 端点测试
- 边界条件测试

#### 4. 功能增强（可选）
- 导入/导出收件人
- 收件人模板
- 组嵌套支持
- 批量操作优化

---

## 2025-12-07 收件人管理系统前端实现

### 功能概述
实现了完整的收件人管理系统前端，包括收件人和收件人组的CRUD操作，以及在任务创建时支持选择收件人组。

### 文件创建

#### 1. 类型定义
**frontend/src/types/recipient.ts**
- `Recipient`: 收件人接口（姓名、邮箱、部门、电话、状态等）
- `CreateRecipientRequest`: 创建收件人请求
- `UpdateRecipientRequest`: 更新收件人请求
- `RecipientGroup`: 收件人组接口（组名、描述、成员ID列表等）
- `CreateRecipientGroupRequest`: 创建收件人组请求
- `UpdateRecipientGroupRequest`: 更新收件人组请求

#### 2. API 接口
**frontend/src/api/recipient.ts**
- `recipientApi`: 收件人API
  - `list()`: 获取收件人列表（支持分页和筛选）
  - `get(id)`: 获取单个收件人详情
  - `create(data)`: 创建收件人
  - `update(id, data)`: 更新收件人
  - `delete(id)`: 删除收件人
- `recipientGroupApi`: 收件人组API
  - `list()`: 获取收件人组列表
  - `get(id)`: 获取收件人组详情
  - `create(data)`: 创建收件人组
  - `update(id, data)`: 更新收件人组
  - `delete(id)`: 删除收件人组

#### 3. 收件人管理页面
**frontend/src/pages/recipient/List.tsx**
- 收件人列表展示（表格形式）
- 支持按名称和状态筛选
- 分页显示（默认每页10条）
- 操作：编辑、删除（带确认提示）
- 显示字段：姓名、邮箱、部门、电话、状态、创建时间

**frontend/src/pages/recipient/Form.tsx**
- 统一的创建/编辑表单组件
- 表单字段：
  - 姓名（必填）
  - 邮箱（必填，带邮箱格式验证）
  - 部门（可选）
  - 电话（可选）
  - 状态（仅编辑时显示）
- 自动根据路由参数判断是创建还是编辑模式

#### 4. 收件人组管理页面
**frontend/src/pages/recipient-group/List.tsx**
- 收件人组列表展示
- 支持按名称和状态筛选
- 显示成员数量（Tag标签形式）
- 分页显示
- 操作：编辑、删除（带确认提示）
- 显示字段：组名、描述、成员数量、状态、创建时间

**frontend/src/pages/recipient-group/Form.tsx**
- 收件人组创建/编辑表单
- 表单字段：
  - 组名（必填）
  - 描述（可选，多行文本框）
  - 选择成员（必填，多选下拉框，支持搜索）
    - 显示格式：姓名 (邮箱)
    - 仅显示状态为 active 的收件人
  - 状态（仅编辑时显示）

### 文件修改

#### 1. 路由配置
**frontend/src/App.tsx**
- 导入收件人和收件人组相关组件
- 添加路由：
  - `/recipients`: 收件人列表页
  - `/recipients/create`: 创建收件人
  - `/recipients/edit/:id`: 编辑收件人
  - `/recipient-groups`: 收件人组列表页
  - `/recipient-groups/create`: 创建收件人组
  - `/recipient-groups/edit/:id`: 编辑收件人组

#### 2. 侧边栏菜单
**frontend/src/components/layout/Sidebar.tsx**
- 导入 `TeamOutlined` 图标
- 添加"收件人管理"菜单项（带子菜单）：
  - 收件人列表 (`/recipients`)
  - 收件人组 (`/recipient-groups`)

#### 3. 任务创建表单
**frontend/src/pages/task/Create.tsx**
- 导入收件人组相关类型和API
- 添加状态：`recipientGroups` 用于存储收件人组列表
- 添加 `loadRecipientGroups()` 函数加载启用状态的收件人组
- 修改"导出配置"步骤：
  - 添加"收件人组"多选下拉框
    - 显示格式：组名 (成员数量)
    - 提示：选择收件人组后系统会自动发送给组内所有成员
  - 将原"邮件收件人"改为"额外收件人"
    - 说明：除收件人组外的额外邮箱地址
- 修改 `handleSubmit` 函数：
  - 添加 `recipient_group_ids` 字段到请求数据

#### 4. 任务类型定义
**frontend/src/types/task.ts**
- `ReportTask`: 添加 `recipient_group_ids?: number[]` 字段
- `CreateTaskRequest`: 添加 `recipient_group_ids?: number[]` 字段
- `UpdateTaskRequest`: 添加 `recipient_group_ids?: number[]` 字段

### 技术特点

#### 1. 代码一致性
- 遵循现有代码风格和架构
- 使用相同的命名规范
- 复用现有组件（FilterBar, StatusTag）
- 统一的错误处理和消息提示

#### 2. 用户体验
- 全中文界面
- 友好的表单验证提示
- 删除操作带二次确认
- 下拉框支持搜索功能
- 清晰的字段说明和提示

#### 3. 数据处理
- 响应数据已被 axios 拦截器处理，直接使用 `response.items`
- 表单数据自动双向绑定
- 统一的分页和筛选逻辑

#### 4. 安全性
- 邮箱格式验证
- 必填字段验证
- 状态字段仅在编辑时可修改（防止创建时误操作）
- 无敏感信息在前端存储

### 集成说明

收件人管理系统与报表任务系统的集成方式：
1. 用户先创建收件人（个人邮箱信息）
2. 将多个收件人组织成收件人组
3. 在创建报表任务时，可以：
   - 选择一个或多个收件人组（系统自动展开为所有成员邮箱）
   - 额外添加临时邮箱地址（不需要创建收件人）
4. 任务执行时，后端会合并收件人组和额外收件人，发送报表邮件

### 文件统计

#### 新建文件（6个）
1. `frontend/src/types/recipient.ts`
2. `frontend/src/api/recipient.ts`
3. `frontend/src/pages/recipient/List.tsx`
4. `frontend/src/pages/recipient/Form.tsx`
5. `frontend/src/pages/recipient-group/List.tsx`
6. `frontend/src/pages/recipient-group/Form.tsx`

#### 修改文件（4个）
1. `frontend/src/App.tsx` - 添加路由
2. `frontend/src/components/layout/Sidebar.tsx` - 添加菜单
3. `frontend/src/pages/task/Create.tsx` - 集成收件人组选择
4. `frontend/src/types/task.ts` - 添加收件人组字段

### 与后端接口对接

前端期望的后端API响应格式（已在后端实现）：

#### 收件人列表
```typescript
{
  items: Recipient[],
  total: number,
  page: number,
  page_size: number
}
```

#### 收件人组列表
```typescript
{
  items: RecipientGroup[], // 每个组包含 recipient_ids 数组
  total: number,
  page: number,
  page_size: number
}
```

### UI 展示特点

#### 1. 列表页面
- 表格展示，支持排序
- 筛选条件栏（名称搜索、状态筛选）
- 分页控件（支持改变每页条数）
- 操作按钮（编辑、删除）
- 状态标签（启用/未启用）

#### 2. 表单页面
- 垂直布局，字段清晰
- 必填字段标记（红色星号）
- 实时表单验证
- 友好的错误提示
- 操作按钮（提交、取消）

#### 3. 收件人组特色
- 成员数量徽章显示
- 成员多选支持搜索
- 成员信息实时加载
- 创建时可直接添加成员

### 代码质量保证

#### 1. TypeScript 类型安全
- 所有接口完整类型定义
- API 返回值类型明确
- 组件 Props 类型检查

#### 2. React 最佳实践
- Hooks 规范使用
- 副作用正确处理
- 状态管理清晰
- 组件复用性强

#### 3. Ant Design 集成
- 组件规范使用
- 主题一致性
- 响应式设计
- 无障碍支持

#### 4. 错误处理
- API 调用异常捕获
- 用户友好的错误提示
- 表单验证完善
- 边界情况处理

---

## 2025-12-07 收件人管理系统Bug修复

### 问题描述与修复

#### 1. 收件人组列表成员数量显示为0

**问题**: 收件人组列表页面的"成员数量"列始终显示"0 人"

**原因**: 前端代码访问的是 `recipient_ids` 字段，但后端返回的是 `recipients` 数组

**修复文件**: `frontend/src/pages/recipient-group/List.tsx`

**修改内容**:
```typescript
// 修复前
{
  title: '成员数量',
  dataIndex: 'recipient_ids',
  key: 'recipient_count',
  render: (recipient_ids: number[]) => (
    <Tag color="blue">{recipient_ids?.length || 0} 人</Tag>
  ),
}

// 修复后
{
  title: '成员数量',
  dataIndex: 'recipients',
  key: 'recipient_count',
  render: (recipients: any[]) => (
    <Tag color="blue">{recipients?.length || 0} 人</Tag>
  ),
}
```

#### 2. 编辑收件人组时成员不显示

**问题**: 编辑收件人组页面时，已有的成员不显示在多选框中

**原因**:
- 后端返回 `recipients` 对象数组，表单需要 `recipient_ids` 数字数组
- 后端返回 `is_active` 布尔值，表单使用 `status` 字符串

**修复文件**: `frontend/src/pages/recipient-group/Form.tsx`

**修改内容**:

1. 数据加载时转换格式:
```typescript
// 修复前
const loadRecipientGroup = async () => {
  try {
    const response = await recipientGroupApi.get(Number(id));
    form.setFieldsValue(response);
  } catch (error) {
    // ...
  }
};

// 修复后
const loadRecipientGroup = async () => {
  try {
    const response = await recipientGroupApi.get(Number(id)) as any;
    // Transform recipients array to recipient_ids for form
    const formData = {
      ...response,
      recipient_ids: response.recipients?.map((r: any) => r.id) || [],
      status: response.is_active ? 'active' : 'inactive'
    };
    form.setFieldsValue(formData);
  } catch (error) {
    // ...
  }
};
```

2. 提交时转换格式:
```typescript
// 修复前
const handleSubmit = async (values: CreateRecipientGroupRequest | UpdateRecipientGroupRequest) => {
  // ...
  if (isEdit) {
    await recipientGroupApi.update(Number(id), values as UpdateRecipientGroupRequest);
  }
  // ...
};

// 修复后
const handleSubmit = async (values: any) => {
  // Transform status to is_active for backend
  const submitData = {
    ...values,
    is_active: values.status === 'active'
  };
  delete submitData.status;

  if (isEdit) {
    await recipientGroupApi.update(Number(id), submitData);
  }
  // ...
};
```

3. 移除未使用的类型导入:
```typescript
// 修复前
import { CreateRecipientGroupRequest, UpdateRecipientGroupRequest, Recipient } from '../../types/recipient';

// 修复后
import { Recipient } from '../../types/recipient';
```

### 测试验证

修复后验证结果：
- ✅ 收件人组列表正确显示成员数量（财务组: 2人，管理层: 2人）
- ✅ 编辑收件人组时正确加载现有成员
- ✅ 成员选择器显示：张三 (zhangsan@company.com)、李四 (lisi@company.com)
- ✅ 前端构建无TypeScript错误

### 经验总结

1. **前后端字段命名一致性**: 前端应根据后端实际返回的字段名进行数据访问
2. **数据转换层**: 当前后端数据格式不一致时，需要在适当位置进行转换
3. **表单数据双向转换**: 加载时转换为表单格式，提交时转换回API格式
4. **TypeScript严格检查**: 利用构建时的类型检查及早发现未使用的导入等问题

---

## 2025-12-07 数据源编辑页面Bug修复

### 问题描述

从数据源列表页面点击"编辑"按钮进入编辑页面后，所有表单字段都是空的，没有加载已有数据。

### 问题分析

**根本原因**与收件人组编辑问题完全相同：

1. **API响应解包错误**
   - `api/index.ts` 的响应拦截器已经返回 `response.data`
   - 所以 `response` 本身就是数据，`response.data` 是 `undefined`

2. **字段名不匹配**
   - 后端返回: `is_active` (布尔值: true/false)
   - 前端表单使用: `status` (字符串: 'active'/'inactive')

### 修复文件

`frontend/src/pages/datasource/Edit.tsx`

### 修改内容

#### 1. 修复 loadData 函数

```typescript
// 修复前
const loadData = async () => {
  setFetching(true);
  try {
    const response = await datasourceApi.get(Number(id));
    form.setFieldsValue(response.data);  // BUG: response.data 是 undefined
  } catch (error) {
    console.error('Failed to load datasource:', error);
    message.error('加载失败');
  } finally {
    setFetching(false);
  }
};

// 修复后
const loadData = async () => {
  setFetching(true);
  try {
    const response = await datasourceApi.get(Number(id)) as any;
    // Transform is_active to status for form
    const formData = {
      ...response,
      status: response.is_active ? 'active' : 'inactive'
    };
    form.setFieldsValue(formData);
  } catch (error) {
    console.error('Failed to load datasource:', error);
    message.error('加载失败');
  } finally {
    setFetching(false);
  }
};
```

#### 2. 修复 handleSubmit 函数

```typescript
// 修复前
const handleSubmit = async (values: UpdateDataSourceRequest) => {
  setLoading(true);
  try {
    await datasourceApi.update(Number(id), values);
    message.success('更新成功');
    navigate('/datasources');
  } catch (error) {
    console.error('Failed to update datasource:', error);
  } finally {
    setLoading(false);
  }
};

// 修复后
const handleSubmit = async (values: any) => {
  setLoading(true);
  try {
    // Transform status to is_active for backend
    const submitData = {
      ...values,
      is_active: values.status === 'active'
    };
    delete submitData.status;

    await datasourceApi.update(Number(id), submitData);
    message.success('更新成功');
    navigate('/datasources');
  } catch (error) {
    console.error('Failed to update datasource:', error);
  } finally {
    setLoading(false);
  }
};
```

#### 3. 移除未使用的类型导入

```typescript
// 修复前
import { UpdateDataSourceRequest } from '../../types/datasource';

// 修复后
// UpdateDataSourceRequest removed - using 'any' for form values transformation
```

### 测试验证

- ✅ API请求 `GET /api/v1/datasources/4` 返回 200 OK
- ✅ 编辑页面正确加载数据源的所有字段
- ✅ 状态字段正确显示（启用/未启用）
- ✅ 重建前端容器后，清除浏览器缓存生效

### 经验总结

1. **统一的数据转换模式**: 此问题与收件人组编辑问题根本原因相同，应建立统一的前后端数据转换模式
2. **浏览器缓存**: 前端代码更新后需要清除浏览器缓存才能生效
3. **axios拦截器**: 需要注意 axios 响应拦截器已经解包了 `response.data`

---

## 2025-12-07 编辑页面Bug批量修复

### 问题描述

检查所有编辑页面后发现3个文件存在与数据源编辑页面相同类型的bug。

### 修复文件

#### 1. execution/Detail.tsx (第28行)

**问题**: 使用 `response.data` 但 axios 拦截器已返回解包数据

**修复**:
```typescript
// 修复前
setExecution(response.data);

// 修复后
const response = await executionApi.get(Number(id)) as any;
setExecution(response);
```

#### 2. script/Edit.tsx (loadData函数)

**问题**: 需要兼容 `status` 和 `is_active` 两种字段格式

**修复**:
```typescript
// 添加了状态字段转换逻辑
let status = 'draft';
if (script.status) {
  status = script.status;
} else if (script.is_active !== undefined) {
  status = script.is_active ? 'active' : 'disabled';
}
form.setFieldsValue({
  name: script.name,
  datasource_id: script.datasource_id,
  description: script.description,
  status: status,
});
```

#### 3. recipient/Form.tsx

**问题**: 缺少 `is_active` 到 `status` 的双向转换

**修复 loadRecipient**:
```typescript
const response = await recipientApi.get(Number(id)) as any;
const formData = {
  ...response,
  status: response.is_active ? 'active' : 'inactive'
};
form.setFieldsValue(formData);
```

**修复 handleSubmit**:
```typescript
const submitData = {
  ...values,
  is_active: values.status === 'active'
};
delete submitData.status;
```

### 测试验证

- ✅ 前端构建成功，无 TypeScript 错误
- ✅ 容器重建完成

### 经验总结

1. **批量检查**: 发现一个bug后应检查所有类似页面是否有相同问题
2. **并行检查**: 使用多个agent并行检查可以加快速度
3. **统一模式**: 所有编辑页面应遵循相同的数据转换模式

---

## 2025-12-07 修复登录后500错误

### 问题描述

登录后同时显示"登录成功"和"Internal server error"两个提示，仪表盘数据全部显示为0。

### 问题分析

**两个问题**：

1. **API参数名不匹配**
   - 前端发送: `page`, `page_size`
   - 后端期望: `skip`, `limit`

2. **数据库缺少列**
   - `task_email_configs` 表缺少 `recipient_group_id` 和 `cc_group_id` 列

### 修复内容

#### 1. 修改 backend/app/api/v1/tasks.py

```python
# 修复前
@router.get("/")
async def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    ...
):

# 修复后
@router.get("/")
async def list_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    ...
):
    skip = (page - 1) * page_size
    limit = page_size
```

#### 2. 添加数据库缺失列

```sql
ALTER TABLE task_email_configs
ADD COLUMN IF NOT EXISTS recipient_group_id INTEGER REFERENCES email_recipient_groups(id);

ALTER TABLE task_email_configs
ADD COLUMN IF NOT EXISTS cc_group_id INTEGER REFERENCES email_recipient_groups(id);
```

### 测试验证

- ✅ 登录后只显示"登录成功"
- ✅ 仪表盘正确显示数据（数据源:4, SQL脚本:5, 报表任务:4, 成功执行:16）
- ✅ 无500错误

---

## 2025-12-07 UI Agent 1: 全局样式和通用组件优化

### 概述
优化前端全局样式和通用组件，提升UI一致性和可维护性。创建了可复用的PageHeader和TypeTag组件，优化了FilterBar和StatusTag组件，并添加了全局CSS样式类。

### 新建组件

#### 1. PageHeader 组件
**文件**: `frontend/src/components/common/PageHeader.tsx`

**功能**:
- 统一的页面标题栏组件
- 支持标题和描述文本
- 支持右侧操作按钮（如"新建"）
- 可自定义按钮图标

**Props接口**:
```typescript
interface PageHeaderProps {
  title: string;              // 页面标题（必填）
  description?: string;        // 描述文本（可选）
  actionText?: string;        // 操作按钮文本（可选）
  actionIcon?: React.ReactNode; // 操作按钮图标（默认：PlusOutlined）
  onAction?: () => void;      // 操作按钮点击回调（可选）
}
```

**使用示例**:
```tsx
<PageHeader
  title="数据源管理"
  description="管理系统中的所有数据源连接"
  actionText="新建数据源"
  onAction={() => navigate('/datasources/create')}
/>
```

**设计亮点**:
- 左右布局，标题居左，按钮居右
- 标题使用 `Typography.Title` level 3
- 描述文本使用次要颜色，字体14px
- 底部间距16px，与筛选栏衔接自然

#### 2. TypeTag 组件
**文件**: `frontend/src/components/common/TypeTag.tsx`

**功能**:
- 数据库类型标签展示（MySQL, PostgreSQL, Oracle等）
- 文件格式标签展示（Excel, CSV）
- 颜色编码，快速识别类型
- 支持图标展示

**Props接口**:
```typescript
interface TypeTagProps {
  type: DatabaseType | FormatType | string;
  category?: 'database' | 'format'; // 默认：'database'
}
```

**数据库类型配置**:
| 类型 | 颜色 | 显示文本 |
|------|------|----------|
| mysql | blue | MySQL |
| postgresql | cyan | PostgreSQL |
| oracle | red | Oracle |
| sqlserver | purple | SQL Server |
| sqlite | default | SQLite |

**格式类型配置**:
| 类型 | 颜色 | 显示文本 | 图标 |
|------|------|----------|------|
| excel/xlsx | green | Excel | FileExcelOutlined |
| csv | blue | CSV | FileTextOutlined |

**使用示例**:
```tsx
<TypeTag type="mysql" category="database" />
<TypeTag type="excel" category="format" />
```

### 优化现有组件

#### 3. FilterBar 组件优化
**文件**: `frontend/src/components/common/FilterBar.tsx`

**主要改进**:
1. **使用Card包裹**: 添加白色卡片背景，提升视觉层次
2. **优化间距**: `bodyStyle={{ paddingBottom: 8 }}` 减少底部多余空白
3. **底部对齐**: `Row` 添加 `align="bottom"` 确保按钮与输入框底部对齐
4. **按钮区域**: 设置 `marginBottom: 24` 与表单项高度一致

**前后对比**:
```tsx
// 修复前
<Form form={form} onFinish={onSearch} layout="vertical">
  <Row gutter={16}>
    {/* ... */}
  </Row>
</Form>

// 修复后
<Card style={{ marginBottom: 16 }} bodyStyle={{ paddingBottom: 8 }}>
  <Form form={form} onFinish={onSearch} layout="vertical">
    <Row gutter={16} align="bottom">
      {/* ... */}
    </Row>
  </Form>
</Card>
```

#### 4. StatusTag 组件优化
**文件**: `frontend/src/components/common/StatusTag.tsx`

**主要改进**:
- 重新组织状态配置，按颜色分组
- 添加清晰的注释说明颜色含义
- 统一颜色规范

**颜色规范**:
```typescript
// 绿色 = 启用/成功
active: { color: 'green', text: '启用' }
success: { color: 'green', text: '成功' }

// 灰色 = 未启用/草稿
inactive: { color: 'default', text: '未启用' }
draft: { color: 'default', text: '草稿' }

// 橙色 = 待审核/已暂停
pending: { color: 'orange', text: '待审核' }
paused: { color: 'orange', text: '已暂停' }

// 红色 = 失败/禁用
failed: { color: 'red', text: '失败' }
disabled: { color: 'red', text: '禁用' }

// 蓝色 = 处理中/运行中
running: { color: 'blue', text: '运行中' }

// 黄色 = 已取消
cancelled: { color: 'warning', text: '已取消' }
```

### 全局样式增强

#### 5. 全局CSS样式
**文件**: `frontend/src/styles/global.css`

**新增样式类**:

1. **页面容器**:
```css
.page-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}
```
- 用于列表页、仪表盘等内容页
- 最大宽度1200px，居中显示
- 24px内边距

2. **表单容器**:
```css
.form-container {
  max-width: 960px;
  margin: 0 auto;
  padding: 24px;
}
```
- 用于创建/编辑表单页
- 最大宽度960px（比页面容器窄）
- 表单居中，提升聚焦度

3. **表格样式**:
```css
.ant-table {
  background: #fff;
}
```
- 确保表格背景为白色

4. **两行展示样式**:
```css
.cell-primary {
  font-weight: 500;
  color: rgba(0, 0, 0, 0.85);
}

.cell-secondary {
  font-size: 12px;
  color: rgba(0, 0, 0, 0.45);
  margin-top: 4px;
}
```
- 用于表格单元格中的主次信息展示
- 主信息：字重500，主色调
- 次信息：字号12px，次要色，顶部间距4px

5. **统计小条**:
```css
.stats-bar {
  color: rgba(0, 0, 0, 0.45);
  font-size: 13px;
  margin-bottom: 12px;
}
```
- 用于显示统计信息（如"共25条记录"）
- 次要色调，字号13px
- 底部间距12px

6. **响应式适配**:
```css
@media (max-width: 768px) {
  .page-container,
  .form-container {
    max-width: 100%;
    padding: 16px;
  }
}
```
- 移动端自动调整为100%宽度
- 减少内边距到16px

### 组件导出优化

#### 6. 统一导出文件
**文件**: `frontend/src/components/common/index.ts`

**内容**:
```typescript
export { default as FilterBar } from './FilterBar';
export { default as PageHeader } from './PageHeader';
export { default as StatCards } from './StatCards';
export { default as StatusTag } from './StatusTag';
export { default as TypeTag } from './TypeTag';
```

**优势**:
- 统一导入入口
- 简化导入语句
- 便于维护和管理

**使用方式**:
```typescript
// 之前
import FilterBar from '../../components/common/FilterBar';
import StatusTag from '../../components/common/StatusTag';

// 现在
import { FilterBar, StatusTag } from '../../components/common';
```

### 技术亮点

#### 1. 组件设计原则
- **单一职责**: 每个组件只负责一个功能
- **可复用性**: 通过props配置实现灵活复用
- **类型安全**: 完整的TypeScript接口定义
- **样式一致**: 遵循Ant Design设计规范

#### 2. 样式管理策略
- **全局样式**: 通用布局和工具类放在global.css
- **组件样式**: 组件特定样式使用内联style或styled-components
- **主题定制**: 通过Ant Design ConfigProvider统一配置

#### 3. 代码质量
- **无TypeScript错误**: 所有类型定义正确
- **可维护性**: 代码结构清晰，易于理解
- **向后兼容**: 不影响现有页面功能

### 使用场景举例

#### PageHeader 使用场景
```tsx
// 数据源列表页
<PageHeader
  title="数据源管理"
  description="管理所有数据库连接配置"
  actionText="新建数据源"
  actionIcon={<PlusOutlined />}
  onAction={() => navigate('/datasources/create')}
/>

// 报表任务列表页
<PageHeader
  title="报表任务"
  description="查看和管理所有定时报表任务"
  actionText="创建任务"
  onAction={() => navigate('/tasks/create')}
/>
```

#### TypeTag 使用场景
```tsx
// 数据源列表中显示数据库类型
<Table columns={[
  {
    title: '数据库类型',
    dataIndex: 'db_type',
    render: (type) => <TypeTag type={type} category="database" />
  }
]} />

// 报表任务中显示导出格式
<Descriptions.Item label="导出格式">
  <TypeTag type={task.output_format} category="format" />
</Descriptions.Item>
```

#### 全局样式类使用
```tsx
// 列表页
<div className="page-container">
  <PageHeader title="数据源列表" />
  <FilterBar filters={filters} />
  <Table dataSource={data} />
</div>

// 表单页
<div className="form-container">
  <PageHeader title="创建数据源" />
  <Form>{/* form fields */}</Form>
</div>

// 表格两行展示
<Table columns={[
  {
    title: '任务信息',
    render: (record) => (
      <div>
        <div className="cell-primary">{record.name}</div>
        <div className="cell-secondary">创建于 {record.created_at}</div>
      </div>
    )
  }
]} />
```

### 文件清单

#### 新建文件（3个）
1. `frontend/src/components/common/PageHeader.tsx` - 页面标题组件
2. `frontend/src/components/common/TypeTag.tsx` - 类型标签组件
3. `frontend/src/components/common/index.ts` - 统一导出文件

#### 修改文件（2个）
1. `frontend/src/components/common/FilterBar.tsx` - 添加Card包裹，优化布局
2. `frontend/src/components/common/StatusTag.tsx` - 重组状态配置，统一颜色规范

#### 增强文件（1个）
1. `frontend/src/styles/global.css` - 添加全局样式类（page-container, form-container等）

### 影响范围

**不影响现有功能**:
- 新增组件不影响现有页面
- FilterBar和StatusTag的修改向后兼容
- 全局样式类为可选使用

**建议后续应用**:
- 逐步将现有页面迁移使用PageHeader组件
- 数据源和任务列表使用TypeTag组件
- 列表页应用page-container类
- 表单页应用form-container类

### 代码质量检查

✅ **TypeScript类型检查**: 无错误
✅ **组件接口完整**: 所有Props定义清晰
✅ **向后兼容**: 不破坏现有功能
✅ **代码风格**: 符合项目规范
✅ **可维护性**: 代码结构清晰
✅ **复用性**: 组件设计灵活

### 后续建议

#### 短期优化
1. 在现有列表页中应用PageHeader组件
2. 在数据源列表中使用TypeTag显示数据库类型
3. 在任务详情中使用TypeTag显示导出格式
4. 应用全局样式类统一布局

#### 中期优化
1. 创建更多通用组件（如DetailCard、ActionBar等）
2. 建立组件库文档（Storybook）
3. 统一配置颜色变量
4. 优化移动端响应式布局

#### 长期规划
1. 建立设计系统（Design System）
2. 组件库独立化（可供其他项目使用）
3. 性能优化（代码分割、懒加载）
4. 国际化支持

---

## 2025-12-07 数据源连接状态字段实现

### 功能概述
为数据源添加 `has_password` 和 `connection_status` 字段，增强数据源连接管理能力。

### 需求背景
- `has_password`: 布尔字段，表示数据源是否配置了密码（永不返回实际密码）
- `connection_status`: 字符串字段，记录数据源连接状态（'available' 或 'unavailable'）
- `last_tested_at`: 时间戳字段，记录最后一次连接测试时间

### 修改文件

#### 1. backend/app/models/datasource.py
**新增字段**:
```python
connection_status = Column(String(20), nullable=True)  # 'available' or 'unavailable'
last_tested_at = Column(DateTime, nullable=True)
```

**导入更新**:
```python
from sqlalchemy import Column, Integer, String, Text, Boolean, Enum, DateTime
```

**说明**:
- `connection_status` 存储在数据库中，持久化连接状态
- `last_tested_at` 记录测试时间，便于追踪连接健康状况

#### 2. backend/app/schemas/datasource.py
**DataSourceResponse 新增字段**:
```python
has_password: Optional[bool] = None
connection_status: Optional[str] = None  # 'available', 'unavailable', or None
last_tested_at: Optional[datetime] = None
```

**说明**:
- `has_password` 是计算字段，不存储在数据库中
- 在API响应时动态计算：`has_password = bool(datasource.password_encrypted)`

#### 3. backend/app/api/v1/datasources.py
**修改的端点**:

##### GET `/datasources/` (列表查询)
```python
# Add has_password computed field to each item
response_items = []
for item in items:
    item_dict = DataSourceResponse.model_validate(item).model_dump()
    item_dict['has_password'] = bool(item.password_encrypted)
    response_items.append(DataSourceResponse(**item_dict))
```

##### GET `/datasources/{id}` (单个查询)
```python
# Add has_password computed field
response_dict = DataSourceResponse.model_validate(datasource).model_dump()
response_dict['has_password'] = bool(datasource.password_encrypted)
return DataSourceResponse(**response_dict)
```

##### POST `/datasources/` (创建)
```python
# Add has_password computed field
response_dict = DataSourceResponse.model_validate(datasource).model_dump()
response_dict['has_password'] = bool(datasource.password_encrypted)
return DataSourceResponse(**response_dict)
```

##### PUT `/datasources/{id}` (更新)
```python
# Add has_password computed field
response_dict = DataSourceResponse.model_validate(datasource).model_dump()
response_dict['has_password'] = bool(datasource.password_encrypted)
return DataSourceResponse(**response_dict)
```

##### POST `/test-connection` (测试未保存连接)
```python
# 成功时返回
return {
    "success": True,
    "message": "连接成功",
    "latency_ms": round(latency, 2),
    "connection_status": "available"
}

# 失败时返回
return {
    "success": False,
    "message": str(e),
    "latency_ms": round(latency, 2),
    "connection_status": "unavailable"
}
```

##### POST `/datasources/{id}/test` (测试已保存连接)
```python
from datetime import datetime

# 更新数据库中的连接状态
datasource.connection_status = "available" if success else "unavailable"
datasource.last_tested_at = datetime.now()
await db.commit()
await db.refresh(datasource)

return {
    "success": success,
    "message": message,
    "latency_ms": latency,
    "connection_status": datasource.connection_status
}
```

**重要修复**:
- 修复了字段名错误：`datasource.encrypted_password` → `datasource.password_encrypted`

#### 4. 数据库迁移文件
**文件**: `backend/alembic/versions/001_add_datasource_connection_fields.py`

**内容**:
```python
"""add datasource connection fields

Revision ID: 001
Revises:
Create Date: 2025-12-07 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    # Add connection_status column
    op.add_column('datasources', sa.Column('connection_status', sa.String(length=20), nullable=True))

    # Add last_tested_at column
    op.add_column('datasources', sa.Column('last_tested_at', sa.DateTime(), nullable=True))

def downgrade() -> None:
    # Remove the columns in reverse order
    op.drop_column('datasources', 'last_tested_at')
    op.drop_column('datasources', 'connection_status')
```

**说明**:
- 迁移文件ID: 001
- 添加两个新列到 `datasources` 表
- 支持回滚（downgrade）操作

### 功能特性

#### 1. 安全性
- **密码保护**: 永不返回实际密码，只返回 `has_password` 布尔值
- **字段分离**: 计算字段（has_password）与存储字段（password_encrypted）分离
- **只读信息**: 前端无法修改 `has_password`，由后端自动计算

#### 2. 连接状态追踪
- **持久化状态**: `connection_status` 存储在数据库，跨请求保持
- **时间戳记录**: `last_tested_at` 记录最后测试时间
- **实时更新**: 每次测试连接自动更新状态和时间戳
- **状态一致性**: 数据库提交后刷新对象，确保返回最新状态

#### 3. API响应增强
- **列表查询**: 包含 `has_password`、`connection_status`、`last_tested_at`
- **单个查询**: 包含完整连接信息
- **创建/更新**: 响应包含 `has_password` 状态
- **测试连接**: 返回连接状态和延迟信息

### 使用场景

#### 前端展示
```typescript
// 数据源列表
interface DataSource {
  id: number;
  name: string;
  has_password: boolean;          // 是否配置密码
  connection_status?: string;     // 连接状态
  last_tested_at?: string;        // 最后测试时间
}

// 显示连接状态
{datasource.connection_status === 'available' && (
  <Tag color="green">可用</Tag>
)}
{datasource.connection_status === 'unavailable' && (
  <Tag color="red">不可用</Tag>
)}

// 显示密码配置状态
{datasource.has_password ? (
  <CheckCircleOutlined style={{ color: 'green' }} />
) : (
  <CloseCircleOutlined style={{ color: 'red' }} />
)}
```

#### 连接健康检查
```python
# 查询所有不可用的数据源
unavailable_datasources = await db.execute(
    select(DataSource).where(DataSource.connection_status == 'unavailable')
)

# 查询长时间未测试的数据源
from datetime import datetime, timedelta
old_test_threshold = datetime.now() - timedelta(days=7)
untested_datasources = await db.execute(
    select(DataSource).where(
        or_(
            DataSource.last_tested_at == None,
            DataSource.last_tested_at < old_test_threshold
        )
    )
)
```

### 技术亮点

#### 1. 计算字段模式
- `has_password` 不存储在数据库，节省存储空间
- 动态计算，始终准确反映实际状态
- 通过API层统一处理，避免代码重复

#### 2. 状态持久化
- `connection_status` 存储在数据库，便于查询和统计
- 支持业务逻辑（如过滤不可用数据源）
- 便于监控和告警

#### 3. 向后兼容
- 新字段全部可空（nullable=True）
- 现有数据源自动填充 None
- 不影响现有功能

#### 4. 数据一致性
- 测试连接后立即提交数据库
- 使用 `db.refresh()` 刷新对象
- 确保返回最新状态

### 数据库影响

#### Schema变更
```sql
-- datasources 表新增字段
ALTER TABLE datasources
ADD COLUMN connection_status VARCHAR(20) NULL,
ADD COLUMN last_tested_at TIMESTAMP NULL;
```

#### 索引建议（可选）
```sql
-- 便于查询不可用数据源
CREATE INDEX idx_datasources_connection_status ON datasources(connection_status);

-- 便于查询过期测试的数据源
CREATE INDEX idx_datasources_last_tested_at ON datasources(last_tested_at);
```

### 部署步骤

1. **应用数据库迁移**:
```bash
cd backend
alembic upgrade head
```

2. **重启后端服务**:
```bash
docker-compose restart backend
```

3. **验证功能**:
- 访问 `/api/v1/datasources/` 查看列表响应包含新字段
- 测试连接后检查 `connection_status` 是否更新
- 确认 `has_password` 正确反映密码配置状态

### 安全审查

#### ✅ 密码安全
- 永不返回实际密码
- `has_password` 只是布尔值，无敏感信息
- 密码字段访问受限于后端

#### ✅ 数据完整性
- 所有状态更新都在事务中
- 使用 `await db.commit()` 确保持久化
- 错误时自动回滚

#### ✅ 输入验证
- `connection_status` 只允许特定值（'available'/'unavailable'）
- 前端不能直接设置这些字段
- 完全由后端控制

### 文件清单

#### 新建文件（1个）
1. `backend/alembic/versions/001_add_datasource_connection_fields.py` - 数据库迁移

#### 修改文件（3个）
1. `backend/app/models/datasource.py` - 添加 connection_status 和 last_tested_at 字段
2. `backend/app/schemas/datasource.py` - 添加响应字段定义
3. `backend/app/api/v1/datasources.py` - 更新所有端点返回 has_password，测试端点更新状态

### 测试建议

#### 单元测试
```python
def test_has_password_computed():
    datasource = DataSource(password_encrypted="encrypted_value")
    assert datasource.password_encrypted is not None

    response = DataSourceResponse.model_validate(datasource)
    # has_password should be computed in API layer
```

#### 集成测试
```python
async def test_connection_status_update():
    # Create datasource
    datasource = await create_datasource(...)
    assert datasource.connection_status is None

    # Test connection
    response = await test_datasource_connection(datasource.id)
    assert response["connection_status"] in ["available", "unavailable"]

    # Verify status persisted
    refreshed = await get_datasource(datasource.id)
    assert refreshed.connection_status == response["connection_status"]
    assert refreshed.last_tested_at is not None
```

### 代码质量

✅ **类型安全**: 所有字段类型明确定义
✅ **向后兼容**: 不破坏现有功能
✅ **安全性**: 密码信息保护得当
✅ **可维护性**: 代码清晰，易于理解
✅ **性能**: 计算字段避免冗余存储
✅ **可扩展**: 便于未来添加更多状态

---

## 2025-12-08 国际化(i18n)Bug修复 - 多页面中文显示问题

### 问题描述

用户登录后切换到英文界面，但以下页面仍显示中文：
1. SQL脚本管理页面 (SQL Scripts)
2. 报表任务管理页面 (Report Tasks)
3. 收件人管理页面 (Recipient List)
4. 收件人组管理页面 (Recipient Groups)

另外发现额外问题：
- 状态列显示 "status.undefined" 而非翻译文本
- 分页显示 "pagination.total" 而非翻译文本

### 问题根因

1. **页面未使用i18n**: 4个页面有硬编码的中文文本，未使用 `useTranslation` hook
2. **翻译文件缺失键**: `common.json` 缺少 `pagination.total` 键
3. **状态值处理**: `StatusTag` 组件未处理 undefined/null 状态

### 修复文件

#### 1. 翻译文件修复
**frontend/src/i18n/locales/en/common.json**:
```json
"pagination": {
  "total": "Total {{total}} items"
}
```

**frontend/src/i18n/locales/zh/common.json**:
```json
"pagination": {
  "total": "共 {{total}} 条"
}
```

#### 2. StatusTag组件修复
**frontend/src/components/common/StatusTag.tsx**:
- 添加 undefined/null 状态处理
- 当状态为空时显示 "-" 而非报错

#### 3. SQL脚本页面 (script/List.tsx)
- 导入 `useTranslation` from 'react-i18next'
- 添加 `const { t } = useTranslation('script')`
- 添加 `const { t: tc } = useTranslation('common')`
- 替换所有硬编码中文为翻译键

#### 4. 报表任务页面 (task/List.tsx)
- 导入 `useTranslation`
- 添加翻译hooks
- 替换所有硬编码中文
- 特别处理: cron表达式解析器中的日期名称

#### 5. 收件人列表页面 (recipient/List.tsx)
- 导入 `useTranslation`
- 添加翻译hooks
- 替换所有硬编码中文

#### 6. 收件人组页面 (recipient-group/List.tsx)
- 导入 `useTranslation`
- 添加翻译hooks
- 替换所有硬编码中文

### 翻译键映射示例

| 中文文本 | 翻译键 |
|---------|--------|
| 搜索 | `tc('buttons.search')` |
| 重置 | `tc('buttons.reset')` |
| 确定 | `tc('buttons.confirm')` |
| 取消 | `tc('buttons.cancel')` |
| 启用 | `tc('status.active')` |
| 未启用 | `tc('status.inactive')` |
| 删除成功 | `t('list.deleteSuccess')` |
| 共 X 条 | `tc('pagination.total', { total })` |

### 技术实现

#### i18n Hook 使用模式
```typescript
import { useTranslation } from 'react-i18next';

const List: React.FC = () => {
  const { t } = useTranslation('script');     // 页面特定翻译
  const { t: tc } = useTranslation('common'); // 通用翻译

  // 使用示例
  <PageHeader title={t('list.title')} />
  <Button>{tc('buttons.search')}</Button>
  <StatusTag status={record.status} />
  pagination={{ showTotal: (total) => tc('pagination.total', { total }) }}
};
```

#### StatusTag 组件修复
```typescript
const StatusTag: React.FC<StatusTagProps> = ({ status }) => {
  const { t } = useTranslation();

  // Handle undefined/null status
  if (!status) {
    return <Tag color="default">-</Tag>;
  }

  const color = statusColorMap[status] || 'default';
  const text = t(`common:status.${status}`, { defaultValue: status });

  return <Tag color={color}>{text}</Tag>;
};
```

### 验证结果

- ✅ TypeScript编译通过，无错误
- ✅ 所有4个页面现在正确使用i18n
- ✅ 切换语言后页面文本正确更新
- ✅ 状态标签显示正确
- ✅ 分页文本显示正确

### 修改文件清单

| 文件 | 类型 |
|------|------|
| frontend/src/i18n/locales/en/common.json | 新增pagination键 |
| frontend/src/i18n/locales/zh/common.json | 新增pagination键 |
| frontend/src/components/common/StatusTag.tsx | 修复null处理 |
| frontend/src/pages/script/List.tsx | 添加i18n支持 |
| frontend/src/pages/task/List.tsx | 添加i18n支持 |
| frontend/src/pages/recipient/List.tsx | 添加i18n支持 |
| frontend/src/pages/recipient-group/List.tsx | 添加i18n支持 |

### 经验总结

1. **翻译文件已存在**: 大部分翻译键已在JSON文件中定义，只是页面未使用
2. **统一模式**: 使用 `useTranslation` hook 是标准做法
3. **双命名空间**: 页面特定翻译用 `t()`，通用翻译用 `tc()`
4. **参考实现**: DataSource List页面是正确实现的参考

---

## 2025-12-08 收件人和设置模块国际化改造

### 功能概述
完成了收件人管理和系统设置模块的国际化改造，将所有硬编码的中文文本替换为 i18n 翻译键，支持中英文切换。

### 修改文件

#### 1. 翻译资源文件更新

**frontend/src/i18n/locales/zh/recipient.json**:
- 保持现有的 form 部分完整（包括 createTitle, editTitle, fields 等）
- 保持现有的 group 部分完整（包括 form 子部分）
- 所有必要的翻译键已存在

**frontend/src/i18n/locales/zh/settings.json**:
- 扩展 `system.fields` 部分，新增：
  - `systemNameRequired`: "请输入系统名称"
  - `maxConcurrent`: "最大并发任务数"
  - `maxConcurrentRequired`: "请输入最大并发任务数"
  - `timeout`: "任务超时时间(秒)"
  - `timeoutRequired`: "请输入任务超时时间"
  - `retention`: "执行记录保留天数"
  - `retentionRequired`: "请输入保留天数"
  - `emailNotifications`: "启用邮件通知"
  - `logLevel`: "日志级别"
  - `logLevelPlaceholder`: "INFO"

**frontend/src/i18n/locales/zh/common.json**:
- 扩展 `buttons` 部分，新增：
  - `create`: "创建"
  - `update`: "更新"
  - `edit`: "编辑"
  - `delete`: "删除"
  - `save`: "保存"
  - `back`: "返回"
  - `next`: "下一步"
- 新增 `messages` 部分：
  - `loadFailed`: "加载失败"
  - `createSuccess`: "创建成功"
  - `updateSuccess`: "更新成功"
  - `saveFailed`: "保存失败"
- 新增 `validation` 部分：
  - `yes`: "是"
  - `no`: "否"

**英文翻译文件同步更新**:
- `frontend/src/i18n/locales/en/recipient.json`
- `frontend/src/i18n/locales/en/settings.json`
- `frontend/src/i18n/locales/en/common.json`

#### 2. 收件人表单页面 (recipient/Form.tsx)

**改造内容**:
```typescript
// 导入 i18n
import { useTranslation } from 'react-i18next';

// 在组件中使用
const { t } = useTranslation(['recipient', 'common']);

// 页面标题
{isEdit ? t('form.editTitle') : t('form.createTitle')}

// 表单字段
label={t('form.fields.name')}
placeholder={t('form.fields.namePlaceholder')}
message: t('form.fields.nameRequired')

// 状态下拉
{ label: t('common:status.active'), value: 'active' }
{ label: t('common:status.inactive'), value: 'inactive' }

// 按钮
{isEdit ? t('common:buttons.update') : t('common:buttons.create')}
{t('form.buttons.cancel')}

// 消息提示
message.success(t('form.updateSuccess'))
message.error(t('form.loadFailed'))
```

#### 3. 收件人组表单页面 (recipient-group/Form.tsx)

**改造内容**:
- 添加 `useTranslation(['recipient', 'common'])`
- 页面标题使用 `t('group.createTitle')` / `t('group.editTitle')`
- 表单字段：
  - 组名: `t('group.fields.name')`
  - 描述: `t('group.fields.description')`
  - 选择成员: `t('group.fields.selectMembers')`
- 状态字段使用 `t('common:status.active')`
- 按钮使用 `t('common:buttons.update')`
- 消息使用 `t('group.updateSuccess')`

#### 4. 系统设置页面 (settings/System.tsx)

**改造内容**:
```typescript
// 导入 i18n
import { useTranslation } from 'react-i18next';

// 在组件中使用
const { t } = useTranslation(['settings', 'common']);

// 页面标题
{t('system.title')}
{t('system.description')}

// 表单字段
label={t('system.fields.systemName')}
placeholder={t('system.fields.systemNamePlaceholder')}
rules={[{ required: true, message: t('system.fields.maxConcurrentRequired') }]}

// 字段映射
- system_name → systemName
- max_concurrent_tasks → maxConcurrent
- task_timeout_seconds → timeout
- retention_days → retention
- enable_email_notifications → emailNotifications
- log_level → logLevel

// 保存按钮
{t('system.buttons.save')}

// 消息
message.success(t('system.saveSuccess'))
```

### 国际化模式

#### 命名空间使用
```typescript
// 页面专属翻译 (recipient, settings, etc.)
const { t } = useTranslation('recipient');
t('form.createTitle')  // 收件人表单标题

// 通用翻译 (common)
const { t } = useTranslation('common');
t('buttons.save')      // 保存按钮
t('status.active')     // 状态标签

// 多命名空间
const { t } = useTranslation(['recipient', 'common']);
t('form.createTitle')           // 从 recipient
t('common:buttons.save')        // 从 common (需要加前缀)
```

#### 翻译键结构
```
recipient.json
├── list (列表页)
├── form (表单页)
│   ├── createTitle, editTitle
│   ├── fields (表单字段)
│   ├── buttons (表单按钮)
│   └── messages (成功/失败消息)
└── group (收件人组)
    └── form

settings.json
├── smtp (邮件配置)
└── system (系统设置)
    ├── title, description
    ├── fields (表单字段)
    └── buttons

common.json
├── buttons (通用按钮)
├── messages (通用消息)
├── status (状态标签)
└── pagination (分页)
```

### 数据转换处理

所有编辑表单都需要处理前后端字段差异：

#### 加载时转换 (后端 → 前端)
```typescript
const response = await recipientApi.get(Number(id)) as any;
const formData = {
  ...response,
  status: response.is_active ? 'active' : 'inactive'  // 布尔 → 字符串
};
form.setFieldsValue(formData);
```

#### 提交时转换 (前端 → 后端)
```typescript
const submitData = {
  ...values,
  is_active: values.status === 'active'  // 字符串 → 布尔
};
delete submitData.status;  // 删除前端字段
await recipientApi.update(Number(id), submitData);
```

### 技术实现特点

#### 1. 类型安全
- 所有翻译键都有对应的JSON定义
- TypeScript自动提示翻译键
- 构建时检查缺失的键

#### 2. 向后兼容
- 保留所有现有翻译键
- 只添加新的翻译键
- 不影响其他已国际化的页面

#### 3. 一致性
- 统一的翻译键命名规范
- 统一的消息提示文本
- 统一的按钮文本

#### 4. 可维护性
- 翻译文本集中管理
- 便于批量修改
- 便于添加新语言

### 测试验证

#### 功能测试
- ✅ 收件人创建表单：所有字段显示翻译文本
- ✅ 收件人编辑表单：加载数据正确，提交成功
- ✅ 收件人组创建：成员选择器显示正常
- ✅ 收件人组编辑：现有成员正确加载
- ✅ 系统设置：所有字段标签和提示正确

#### 语言切换测试
- ✅ 切换到英文：页面文本立即更新
- ✅ 切换回中文：页面文本恢复中文
- ✅ 表单验证消息：跟随语言切换
- ✅ 成功/错误消息：跟随语言切换

#### 构建测试
- ✅ TypeScript编译通过，无类型错误
- ✅ 无未使用的导入
- ✅ 无翻译键缺失警告

### 修改文件清单

#### 翻译文件 (6个)
1. `frontend/src/i18n/locales/zh/recipient.json` - 已完整
2. `frontend/src/i18n/locales/zh/settings.json` - 扩展 system 部分
3. `frontend/src/i18n/locales/zh/common.json` - 新增 buttons, messages, validation
4. `frontend/src/i18n/locales/en/recipient.json` - 已完整
5. `frontend/src/i18n/locales/en/settings.json` - 扩展 system 部分
6. `frontend/src/i18n/locales/en/common.json` - 新增 buttons, messages, validation

#### React组件 (3个)
1. `frontend/src/pages/recipient/Form.tsx` - 完整国际化改造
2. `frontend/src/pages/recipient-group/Form.tsx` - 完整国际化改造
3. `frontend/src/pages/settings/System.tsx` - 完整国际化改造

### 代码质量

#### 优点
- **完整覆盖**: 所有文本都已国际化
- **类型安全**: 使用TypeScript类型检查
- **一致性强**: 遵循统一的翻译键命名规范
- **易维护**: 翻译文本集中在JSON文件中

#### 最佳实践
- 使用 `useTranslation` hook
- 分离页面翻译和通用翻译
- 表单验证消息也国际化
- 成功/错误消息也国际化

### 后续工作

#### 已完成模块
- ✅ 数据源管理 (datasource)
- ✅ SQL脚本管理 (script)
- ✅ 报表任务管理 (task)
- ✅ 执行历史 (execution)
- ✅ 收件人管理 (recipient)
- ✅ 系统设置 (settings)

#### 待完成模块
- 数据源创建/编辑表单
- SQL脚本创建/编辑表单
- 报表任务创建向导
- 执行详情页面

#### 建议
- 建立翻译键检查工具
- 添加缺失翻译的警告
- 考虑支持更多语言（如日语、韩语）

---

---

## 2025-12-08 前端国际化(i18n)完善

### 概述
完成10个未接入i18n页面的国际化改造，替换约342个硬编码中文为翻译键，实现100%页面双语支持。

### 三路并行开发

#### Agent 1: 数据源 + SQL脚本模块
**修改文件：**
- `frontend/src/pages/datasource/Create.tsx`
- `frontend/src/pages/datasource/Edit.tsx`
- `frontend/src/pages/script/Create.tsx`
- `frontend/src/pages/script/Edit.tsx`
- `frontend/src/i18n/locales/en/datasource.json`
- `frontend/src/i18n/locales/zh/datasource.json`
- `frontend/src/i18n/locales/en/script.json`
- `frontend/src/i18n/locales/zh/script.json`

**工作内容：**
- 补充 datasource 命名空间缺失键（edit.passwordTooltip, edit.passwordPlaceholder等）
- 补充 script 命名空间缺失键（参数相关验证、类型选项等）
- 改造4个页面，替换约162个硬编码中文

#### Agent 2: 报表任务 + 执行记录模块
**修改文件：**
- `frontend/src/pages/task/Create.tsx`
- `frontend/src/pages/task/Detail.tsx`
- `frontend/src/pages/execution/Detail.tsx`
- `frontend/src/i18n/locales/en/task.json`
- `frontend/src/i18n/locales/zh/task.json`
- `frontend/src/i18n/locales/en/execution.json`
- `frontend/src/i18n/locales/zh/execution.json`

**工作内容：**
- 大幅扩展 task 命名空间（~60个新键：步骤、调度、星期、格式等）
- 补充 execution 命名空间（详情页标签、按钮、消息等）
- 改造3个页面，替换约121个硬编码中文

#### Agent 3: 收件人 + 设置模块
**修改文件：**
- `frontend/src/pages/recipient/Form.tsx`
- `frontend/src/pages/recipient-group/Form.tsx`
- `frontend/src/pages/settings/System.tsx`
- `frontend/src/i18n/locales/en/recipient.json`
- `frontend/src/i18n/locales/zh/recipient.json`
- `frontend/src/i18n/locales/en/settings.json`
- `frontend/src/i18n/locales/zh/settings.json`
- `frontend/src/i18n/locales/en/common.json`
- `frontend/src/i18n/locales/zh/common.json`

**工作内容：**
- 补充 recipient 命名空间（表单验证、状态选项等）
- 补充 settings 命名空间（系统配置字段、验证消息等）
- 增强 common 命名空间（通用按钮、消息等）
- 改造3个页面，替换约59个硬编码中文

### 验证结果
- ✅ 硬编码中文检查：仅剩注释中的中文（可接受）
- ✅ TypeScript编译：成功，无错误
- ✅ 中英文切换：所有页面正常

### 技术细节
- 使用 `useTranslation` hook 配合多命名空间
- 键名规范：`模块:页面.分类.字段名`

---

## 2025-12-09 Database Model Enhancement - Task Status & Execution Tracking

### Change Summary
Enhanced the ReportTask database model to support comprehensive task status management and execution information tracking.

### Modified Files

#### 1. `/mnt/d/work_other_idea/cursor/self_service/backend/app/models/task.py`

**Changes Made:**

1. **Added DateTime Import**
   - Added `DateTime` to SQLAlchemy imports for timestamp fields

2. **Added TaskStatus Enum** (Lines 10-15)
   - `DRAFT`: Initial state for newly created tasks
   - `PENDING_APPROVAL`: Task awaiting approval
   - `REJECTED`: Task approval was rejected
   - `ACTIVE`: Task is currently active and can execute
   - `INACTIVE`: Task is disabled/paused

3. **Added New Fields to ReportTask Model** (Lines 32-37)
   - `status`: Enum field tracking task lifecycle state
     - Type: `Enum(TaskStatus)`
     - Default: `TaskStatus.DRAFT`
     - Indexed for efficient status-based queries
     - Not nullable
   - `last_execution_status`: String field storing last execution result
     - Type: `String(20)`
     - Nullable (no executions initially)
     - Values: 'success' or 'failed'
   - `last_execution_time`: Timestamp of last execution
     - Type: `DateTime`
     - Nullable
   - `next_run_at`: Scheduled time for next execution
     - Type: `DateTime`
     - Nullable

4. **Backward Compatibility**
   - Retained existing `is_active` Boolean field (line 27)
   - Allows gradual migration from boolean to enum-based status

### Technical Details

**Database Schema Impact:**
- New enum type: `taskstatus` with 5 values
- 4 new columns added to `report_tasks` table
- Index added on `status` column for query performance

**Migration Required:**
After this change, you need to run:
```bash
cd backend
alembic revision --autogenerate -m "Add task status and execution tracking fields"
alembic upgrade head
```

**Field Design Rationale:**
- **status (indexed)**: Replaces simple boolean with state machine for workflow management
- **last_execution_status**: Quick status check without querying execution logs
- **last_execution_time**: Performance optimization for "last run" queries
- **next_run_at**: Pre-calculated next execution for scheduler efficiency

### Security Considerations
- No sensitive data in new fields
- Enum constraint prevents invalid state values
- All fields are database-level only (not exposed to frontend yet)
- Maintains backward compatibility with existing code

### Next Steps
1. Generate and review Alembic migration
2. Update Pydantic schemas to include new fields
3. Update service layer to manage task status transitions
4. Update API endpoints to expose new fields
5. Update frontend to display status and execution info
6. Add status transition validation logic
7. Update scheduler to maintain next_run_at field

### Impact Assessment
- **Breaking Changes**: None (backward compatible)
- **Database**: Requires migration
- **API**: No changes yet (future enhancement)
- **Frontend**: No changes yet (future enhancement)
- **Scheduler**: Will need updates to populate execution fields

---

## 2025-12-09 报表任务列表页重构

### 变更概述
将"报表任务"菜单默认导航到任务列表页，并增强列表页功能，添加任务状态字段和审批流程支持。

### 任务状态设计（5种状态）
| 状态 | 英文 | 说明 |
|------|------|------|
| 草稿 | draft | 新建后的初始状态 |
| 待审批 | pending_approval | 提交后等待审核 |
| 已拒绝 | rejected | 审核拒绝，可修改后重新提交 |
| 激活 | active | 审核通过，正常执行 |
| 停用 | inactive | 已停用，不执行 |

### 文件变更

#### 1. 数据库层
- **backend/app/models/task.py**
  - 添加 `TaskStatus` 枚举类（DRAFT, PENDING_APPROVAL, REJECTED, ACTIVE, INACTIVE）
  - ReportTask 模型新增字段：
    - `status`: 任务状态（枚举，默认DRAFT，有索引）
    - `last_execution_status`: 最后执行状态（success/failed）
    - `last_execution_time`: 最后执行时间
    - `next_run_at`: 下次执行时间

- **backend/alembic/env.py**
  - 修复 Base 导入路径（从 app.models 导入）

#### 2. 后端层
- **backend/app/schemas/task.py**
  - 导入 TaskStatus
  - ReportTaskResponse 添加新字段（status, last_execution_status, last_execution_time, next_run_at）
  - 新增 `TaskStatsResponse` schema（统计响应）

- **backend/app/api/v1/tasks.py**
  - 新增 `GET /tasks/stats` 端点（任务统计）
  - 修改 list_tasks 支持 status 筛选参数
  - 新增状态变更端点：
    - `POST /tasks/{id}/submit` (draft → pending_approval)
    - `POST /tasks/{id}/approve` (pending_approval → active)
    - `POST /tasks/{id}/reject` (pending_approval → rejected)
  - deactivate_task 同时更新 status 为 INACTIVE

#### 3. 前端层
- **frontend/src/types/task.ts**
  - 新增 `TaskStatus` 类型定义（5种状态）
  - 新增 `ExecutionStatus` 类型
  - 新增 `TaskStats` 接口
  - ReportTask 接口添加新字段

- **frontend/src/api/task.ts**
  - 新增 `stats()` 方法
  - 新增 `submit()`, `approve()`, `reject()` 状态变更方法
  - 新增 `activate()`, `deactivate()` 方法

- **frontend/src/pages/task/List.tsx** (主要改动)
  - 添加统计卡片区域（4个卡片：总任务数、激活中、待审批、最近失败）
  - 添加状态颜色映射（draft: default, pending_approval: orange, rejected: red, active: green, inactive: default）
  - 更新筛选区域支持5种状态
  - 更新表格列：
    - 状态列使用彩色 Tag 显示
    - 新增"最后执行"列（状态+时间）
    - 新增"下次执行"列
  - 执行按钮仅在 active 状态显示

- **frontend/src/i18n/locales/zh/task.json**
  - 新增统计卡片翻译（totalTasks, activeTasks, pendingApproval, recentFailed）
  - 新增表格列翻译（lastExecution, nextRun, success, failed）
  - 新增状态翻译（draft, pending_approval, rejected, active, inactive）

- **frontend/src/i18n/locales/en/task.json**
  - 同上英文翻译

### 数据库迁移
```sql
-- 创建枚举类型
CREATE TYPE taskstatus AS ENUM ('DRAFT', 'PENDING_APPROVAL', 'REJECTED', 'ACTIVE', 'INACTIVE');

-- 添加新列
ALTER TABLE report_tasks ADD COLUMN status taskstatus DEFAULT 'DRAFT' NOT NULL;
ALTER TABLE report_tasks ADD COLUMN last_execution_status VARCHAR(20);
ALTER TABLE report_tasks ADD COLUMN last_execution_time TIMESTAMP;
ALTER TABLE report_tasks ADD COLUMN next_run_at TIMESTAMP;

-- 创建索引
CREATE INDEX ix_report_tasks_status ON report_tasks(status);

-- 现有数据迁移：根据 is_active 设置 status
UPDATE report_tasks SET status = CASE WHEN is_active = true THEN 'ACTIVE' ELSE 'INACTIVE' END;
```

### 安全考虑
- 状态变更接口验证当前状态是否允许变更
- 只有 active 状态的任务才显示执行按钮
- 审批功能后续实现，本次只做状态字段准备

### 后续工作
- [ ] 实现完整审批流程（指定审批人、审批历史记录）
- [ ] 任务执行后自动更新 last_execution_status 和 last_execution_time
- [ ] 根据 cron 表达式自动计算 next_run_at

---

## 2025-12-11 Bug Fix: ScriptCreate 缺少 change_description 字段

### 问题描述
新增脚本时报 500 错误：`'ScriptCreate' object has no attribute 'change_description'`

### 根本原因
`backend/app/schemas/script.py` 中的 `ScriptCreate` schema 缺少 `change_description` 字段，但 API 代码 (`backend/app/api/v1/scripts.py` 第 139 行) 在创建脚本版本时试图访问该字段。

### 修改文件
| 文件 | 修改内容 |
|------|----------|
| `backend/app/schemas/script.py` | 第 43 行添加 `change_description: Optional[str] = None` |

### 修改详情
```python
# 修改前 (第 40-42 行)
class ScriptCreate(ScriptBase):
    """Schema for creating a Script"""
    sql_content: str = Field(..., min_length=1)  # Initial version SQL

# 修改后 (第 40-43 行)
class ScriptCreate(ScriptBase):
    """Schema for creating a Script"""
    sql_content: str = Field(..., min_length=1)  # Initial version SQL
    change_description: Optional[str] = None  # Description for initial version
```

### 影响范围
- 仅修改 1 个文件，添加 1 行代码
- 该字段为可选，前端无需修改

---

## 2025-12-11 Bug Fix: 创建脚本 DetachedInstanceError

### 问题描述
修复 `change_description` 问题后，创建脚本仍报 500 错误：
```
sqlalchemy.orm.exc.DetachedInstanceError: Instance <Script at 0x...> is not bound to a Session;
attribute refresh operation cannot proceed
```

### 根本原因
`backend/app/api/v1/scripts.py` 第 144-147 行，`commit()` 后调用 `refresh()` 不会加载关系属性。而 `ScriptResponse` 需要 `versions` 关系，序列化时访问未加载的关系导致错误。

### 修改文件
| 文件 | 修改内容 |
|------|----------|
| `backend/app/api/v1/scripts.py` | 第 144-152 行，将 `refresh()` 改为 `selectinload` 重新查询 |

### 修改详情
```python
# 修改前 (第 144-147 行)
await db.commit()
await db.refresh(script)
return script

# 修改后 (第 144-152 行)
await db.commit()

# Re-fetch with relationships loaded to avoid DetachedInstanceError
result = await db.execute(
    select(Script)
    .options(selectinload(Script.versions))
    .where(Script.id == script.id)
)
return result.scalar_one()
```

### 影响范围
- 仅修改 1 个文件
- 不影响 API 接口和前端

---

## 2025-12-11 Bug Fix: 编辑脚本时 SQL 内容不显示

### 问题描述
创建脚本成功后，点击编辑，SQL Content 区域为空。基本信息正常显示，但 SQL 脚本内容丢失。

### 根本原因
前后端数据结构不匹配：
- 前端 `Edit.tsx:63`：`setSqlContent(script.sql_content)`
- 后端 `ScriptResponse`：**不直接包含 `sql_content`**，SQL 在 `versions` 数组中

### 修改文件
| 文件 | 修改内容 |
|------|----------|
| `frontend/src/pages/script/Edit.tsx` | 从 `versions` 数组获取当前版本的 SQL |
| `frontend/src/pages/datasource/List.tsx` | 修复 TypeScript 类型错误 |

### 修改详情

**Edit.tsx 第 63-67 行**：
```typescript
// 修改前
setSqlContent(script.sql_content);

// 修改后
const currentVersion = script.versions?.find(
  (v: any) => v.version === script.current_version
);
setSqlContent(currentVersion?.sql_content || '');
```

**List.tsx 第 138 行**（附带修复 TypeScript 编译错误）：
```typescript
// 修改前
render: (status: DataSource['status']) => <StatusTag status={status} />

// 修改后
render: (status: DataSource['status']) => <StatusTag status={status || 'inactive'} />
```

### 影响范围
- 修改 2 个前端文件
- 不影响后端 API

---

## 2025-12-11 Bug Fix: 脚本测试执行返回空结果

### 问题描述
用户在脚本管理页面测试 SQL 脚本时：
- 数据源连接测试成功（10.3.1.18:3306/ensemble）
- 脚本测试执行显示"执行成功"，但返回行数为 0
- 同样的 SQL 在 Navicat 中执行返回 1 行数据

SQL 语句：
```sql
SELECT branch, base_acct_no, acct_status, acct_name, acct_nature, acct_stop_pay
FROM mb_acct WHERE base_acct_no = '12300100000000078'
```

### 根本原因
`scripts.py` 第 100 行使用了错误的属性名：
- **错误代码**：`datasource.password`
- **正确属性**：`datasource.password_encrypted`

DataSource 模型中密码字段定义为 `password_encrypted`（AES-256-GCM 加密存储），但脚本测试 API 错误地引用了不存在的 `password` 属性，导致数据库连接认证失败。

### 修改文件
| 文件 | 修改内容 |
|------|----------|
| `backend/app/api/v1/scripts.py` | 第 100 行：`datasource.password` → `datasource.password_encrypted` |

### 修改详情

**scripts.py 第 100 行**：
```python
# 修改前
decrypted_password = decrypt_password(datasource.password)

# 修改后
decrypted_password = decrypt_password(datasource.password_encrypted)
```

### 参考正确用法
`datasources.py` 第 256 行已正确使用：
```python
password = decrypt_password(datasource.password_encrypted)
```

### 影响范围
- 修改 1 个后端文件
- 单行代码修改
- 修复脚本测试执行功能

---

## 2025-12-11 审核功能重构实施

### 需求背景
基于银行合规要求，实现脚本与任务的双人审批机制：
- 操作员(Operator)创建/编辑脚本和任务，提交审核
- 审核员(Reviewer)审批通过或拒绝，不能自审
- 管理员(Admin)拥有所有权限

### 设计决策
| 决策项 | 选择 |
|--------|------|
| 版本绑定 | 任务绑定 `script_version_id` |
| 数据迁移 | 全部设为 DRAFT (需重新审核) |
| 自审阻止 | 启用 (`reviewer_id != submitted_by`) |

### 并行开发 - 3个Agent同时执行

---

### Database Agent - 迁移文件

| 迁移文件 | 内容 |
|---------|------|
| `a1b2c3d4e5f6_refactor_roles_rbac.py` | RoleType枚举更新(OPERATOR/REVIEWER/ADMIN)，数据迁移 |
| `b2c3d4e5f6a7_add_script_version_status.py` | ScriptVersionStatus枚举，script_versions增加审核字段 |
| `c3d4e5f6a7b8_create_review_logs.py` | 新建review_logs审核日志表 |
| `d4e5f6a7b8c9_add_task_review_fields.py` | report_tasks增加script_version_id/审核字段 |

**关键字段新增**:
- `script_versions`: status, reviewer_id, review_comment, reviewed_at, submitted_at, submitted_by
- `report_tasks`: script_version_id, reviewer_id, review_comment, reviewed_at, submitted_at, submitted_by
- `review_logs`: resource_type, resource_id, action, reviewer_id, comment, from_status, to_status

---

### Backend Agent - 模型/API/i18n

#### 模型更新
| 文件 | 变更 |
|------|------|
| `models/user.py` | RoleType枚举更新，添加has_role()/is_reviewer/is_admin方法 |
| `models/script.py` | ScriptVersionStatus枚举，ScriptVersion添加审核字段 |
| `models/task.py` | ReportTask添加script_version_id和审核字段 |
| `models/review_log.py` | **新建** 审核日志模型 |

#### Schema更新
| 文件 | 变更 |
|------|------|
| `schemas/script.py` | ScriptVersionResponse增加字段，新增Submit/Review请求Schema |
| `schemas/task.py` | ReportTaskResponse增加审核字段，TaskReviewRequest |
| `schemas/review_log.py` | **新建** ReviewLogResponse |

#### API更新
| 文件 | 变更 |
|------|------|
| `api/deps.py` | 新增require_role(), require_operator(), require_reviewer() |
| `api/v1/scripts.py` | 新增submit/approve/reject/pending-review端点 |
| `api/v1/tasks.py` | approve/reject添加角色校验和脚本状态校验 |
| `api/v1/review.py` | **新建** 审核中心API (/review/scripts, /review/tasks, /review/logs) |
| `api/v1/router.py` | 注册review路由 |

#### i18n更新
| 文件 | 变更 |
|------|------|
| `i18n/locales/en.json` | 添加role/script/task/review翻译 |
| `i18n/locales/zh.json` | 添加中文翻译 |

**新增API端点**:
- `POST /scripts/{id}/versions/{version_id}/submit` - 提交审核
- `POST /scripts/{id}/versions/{version_id}/approve` - 批准脚本版本
- `POST /scripts/{id}/versions/{version_id}/reject` - 拒绝脚本版本
- `GET /scripts/pending-review` - 待审核列表
- `GET /review/scripts` - 审核中心-脚本
- `GET /review/tasks` - 审核中心-任务
- `GET /review/logs` - 审核日志

---

### Frontend Agent - 类型/Store/页面/i18n

#### 类型定义
| 文件 | 变更 |
|------|------|
| `types/common.ts` | User增加roles字段，新增UserRole/RoleType |
| `types/script.ts` | 新增ScriptVersionStatus，ScriptVersion增加审核字段 |
| `types/task.ts` | ReportTask增加审核字段 |
| `types/review.ts` | **新建** ReviewLog类型 |

#### Store更新
| 文件 | 变更 |
|------|------|
| `stores/userStore.ts` | 新增hasRole(), isOperator(), isReviewer(), isAdmin(), canEdit(), canReview() |

#### API客户端
| 文件 | 变更 |
|------|------|
| `api/script.ts` | 新增submitVersion/approveVersion/rejectVersion/listPendingReview |
| `api/task.ts` | approve/reject增加comment参数 |
| `api/review.ts` | **新建** 审核中心API客户端 |

#### 页面组件
| 文件 | 变更 |
|------|------|
| `components/layout/Sidebar.tsx` | **重构** 基于角色的条件菜单渲染 |
| `pages/review/ScriptReview.tsx` | **新建** 脚本审核列表页 |
| `pages/review/TaskReview.tsx` | **新建** 任务审核列表页 |
| `pages/review/index.tsx` | **新建** 导出文件 |
| `App.tsx` | 添加/review/*路由 |

#### i18n更新
| 文件 | 变更 |
|------|------|
| `i18n/locales/en/common.json` | menu增加development/reviewCenter等 |
| `i18n/locales/zh/common.json` | 中文菜单翻译 |
| `i18n/locales/en/review.json` | **新建** 审核中心英文翻译 |
| `i18n/locales/zh/review.json` | **新建** 审核中心中文翻译 |

---

### 菜单结构变更

**重构后菜单** (基于角色显示):
```
├── Dashboard (所有用户)
├── Development (Operator/Admin)
│   ├── SQL Scripts
│   ├── Report Tasks
│   └── Data Sources
├── Review Center (Reviewer/Admin)
│   ├── Script Review
│   └── Task Review
├── Operations (所有用户)
│   └── Execution History
├── Mail Management (所有用户)
│   ├── Recipients
│   ├── Recipient Groups
│   ├── Mail Senders
│   └── Mail Templates
└── Settings (Admin)
```

---

### 安全特性

1. **角色校验**: 所有敏感端点通过`require_reviewer()`/`require_admin()`
2. **自审阻止**: `reviewer_id != submitted_by`，违反返回403
3. **脚本校验**: 任务审批时校验脚本版本状态为APPROVED
4. **审计留痕**: 所有状态变更写入review_logs表
5. **版本锁定**: 任务绑定具体script_version_id

---

### 文件统计

| 类别 | 新建 | 修改 |
|------|------|------|
| 迁移文件 | 4 | 0 |
| 后端模型 | 1 | 3 |
| 后端Schema | 1 | 2 |
| 后端API | 1 | 4 |
| 前端类型 | 1 | 3 |
| 前端页面 | 3 | 2 |
| 前端i18n | 2 | 2 |
| **合计** | **13** | **16** |

### 下一步

1. 运行迁移: `cd backend && alembic upgrade head`
2. 重启后端: `docker compose restart backend`
3. 重建前端: `docker compose up -d --build frontend`
4. 测试审核流程: 创建脚本→提交审核→审批→创建任务→提交→审批

---

## 2025-12-11 15:28 - 审核功能重构：迁移执行与错误修复

### 执行摘要

成功运行了审核功能重构的所有数据库迁移，并修复了多个构建错误。

### 迁移执行

#### 1. 迁移文件顺序
```
ccb8a4d2c3e4 (base) → a1b2c3d4e5f6 → b2c3d4e5f6a7 → c3d4e5f6a7b8 → d4e5f6a7b8c9 (head)
```

#### 2. 迁移修复

**问题1: PostgreSQL ENUM大小写**
- 错误: `invalid input value for enum roletype: "admin"`
- 原因: PostgreSQL ENUM值存储为大写 (ADMIN, DEVELOPER, VIEWER)
- 修复: 在 `a1b2c3d4e5f6_refactor_roles_rbac.py` 中使用 `name::text = 'ADMIN'` 比较

**问题2: review_logs表已存在**
- 错误: `relation "review_logs" already exists`
- 原因: ORM在后端启动时自动创建了表
- 修复: 停止后端 → DROP TABLE → 运行迁移

**问题3: TaskStatus ENUM大小写**
- 错误: `invalid input value for enum taskstatus: "draft"`
- 修复: 在 `d4e5f6a7b8c9_add_task_review_fields.py` 中使用 `'DRAFT'::taskstatus` 类型转换

### 前端构建修复

#### TypeScript错误修复

| 文件 | 错误 | 修复 |
|------|------|------|
| `Sidebar.tsx` | `item` possibly null, `children` not exist | 添加类型守卫 `if ('children' in item)` |
| `ScriptReview.tsx` | Unused import `EyeOutlined` | 移除未使用的导入 |
| `TaskReview.tsx` | Unused imports `Alert`, `ExclamationCircleOutlined` | 移除未使用的导入 |
| `recipient/List.tsx` | `Status` type mismatch | 添加默认值 `status \|\| 'inactive'` |

#### 后端语法错误修复

| 文件 | 错误 | 修复 |
|------|------|------|
| `job_manager.py:142` | 孤立的 `.selectinload()` 语句 | 删除重复行 |

### 数据库状态

```sql
-- 角色表
SELECT id, name, description FROM roles;
 id |   name   |                  description                   
----+----------+------------------------------------------------
 10 | operator | Can create and manage report tasks and scripts
 11 | reviewer | Can review and approve scripts and tasks
 12 | admin    | Full system access

-- Alembic版本
SELECT version_num FROM alembic_version;
 version_num  
--------------
 d4e5f6a7b8c9
```

### 服务状态

| 服务 | 端口 | 状态 |
|------|------|------|
| ards-backend | 8001 | Running |
| ards-frontend | 3008 | Running |
| ards-db | 5433 | Healthy |
| ards-redis | 7379 | Healthy |

### 访问地址

- 前端: http://localhost:3008
- 后端API: http://localhost:8001
- API文档: http://localhost:8001/docs


---

## 2025-12-11 15:44 - 修复登录错误：Role 模型类型不匹配

### 问题

用户登录后 Dashboard 显示 "Internal server error"：
```
'operator' is not among the defined enum values. Enum name: roletype. Possible values: ADMIN, REVIEWER, OPERATOR
```

### 根本原因

迁移 `a1b2c3d4e5f6_refactor_roles_rbac.py` 将 `roles.name` 从 PostgreSQL ENUM 改为 VARCHAR(20) 并存储小写值，但 **Role 模型未同步更新**：
- 模型定义：`Column(Enum(RoleType))` - 期望 ENUM 名称 (OPERATOR)
- 数据库存储：`VARCHAR(20)` - 存储小写值 (operator)

### 修复

**文件**: `backend/app/models/user.py` 第 55 行

```python
# 修改前
name = Column(Enum(RoleType), unique=True, nullable=False)

# 修改后
name = Column(String(20), unique=True, nullable=False)
```

### 验证

- 登录 API 正常返回
- Dashboard 数据正常加载
- `has_role()` 比较逻辑仍有效（字符串比较）

---

## 2025-12-11 15:55 - 修复 ScriptVersion.status 枚举类型不匹配

### 问题

Dashboard 仍然报错：
```
'draft' is not among the defined enum values. Enum name: scriptversionstatus
```

### 根本原因

`ScriptVersion.status` 也使用了 `Enum(ScriptVersionStatus)`，但迁移 `b2c3d4e5f6a7` 将该字段创建为 VARCHAR(20)。

### 修复

**文件**: `backend/app/models/script.py` 第 71 行

```python
# 修改前
status = Column(Enum(ScriptVersionStatus), default=ScriptVersionStatus.DRAFT, nullable=False, index=True)

# 修改后
status = Column(String(20), default='draft', nullable=False, index=True)
```

### 验证

- Scripts API 正常返回
- Dashboard 数据正常加载

---

## 2025-12-11 - 添加 EXECUTOR (执行员) 角色

### 需求来源

根据文档 `codex-审核功能优化方案-增加角色-251211.md` 实现新角色 "EXECUTOR/执行员"。

### 角色定位

**EXECUTOR 权限边界**:
| 权限 | 允许 | 禁止 |
|-----|------|------|
| 任务执行 | 仅当 task.status=ACTIVE 且 script_version.status=APPROVED | 执行未审核/未激活任务 |
| 查看 | 任务详情、执行历史（只读） | - |
| 操作 | - | 新增、编辑、提交审核、审批、停用脚本/任务 |

### 文件修改清单

#### 后端 (7 文件)

1. **`backend/app/models/user.py`**
   - 添加 `EXECUTOR = "executor"` 到 `RoleType` 枚举
   - 添加 `is_executor` 属性到 `User` 类

2. **`backend/app/api/deps.py`**
   - 添加 `require_executor()` 依赖函数

3. **`backend/app/api/v1/tasks.py`**
   - 8个端点从 `get_current_user` 改为 `require_operator`:
     - POST `/` (创建)
     - PUT `/{id}` (更新)
     - DELETE `/{id}` (删除)
     - POST `/{id}/activate`, `/deactivate` (激活/停用)
     - POST `/{id}/submit` (提交审批)
     - PUT `/{id}/schedule` (调度)
     - PUT `/{id}/email-config` (邮件配置)
   - 执行端点 POST `/{id}/execute`:
     - 改为 `require_executor`
     - 添加状态校验：task.status 必须为 ACTIVE
     - 添加脚本版本校验：script_version.status 必须为 APPROVED

4. **`backend/app/api/v1/scripts.py`**
   - POST `/` (创建) → `require_operator`
   - PUT `/{id}` (更新) → `require_operator`
   - DELETE `/{id}` (删除) → `require_operator`

5. **`backend/alembic/versions/e5f6a7b8c9d0_add_executor_role.py`**
   - 新建迁移文件，添加 executor 角色到 roles 表

6. **`backend/app/i18n/locales/en.json`**
   - 添加 `"executor": "Executor"`
   - 添加任务执行错误消息

7. **`backend/app/i18n/locales/zh.json`**
   - 添加 `"executor": "执行员"`
   - 添加任务执行错误消息

#### 前端 (7 文件)

1. **`frontend/src/types/common.ts`**
   - `RoleType` 添加 `'executor'`
   - `UserRole.name` 添加 `'executor'`

2. **`frontend/src/stores/userStore.ts`**
   - 添加 `isExecutor()` 方法
   - 添加 `canExecute()` 方法

3. **`frontend/src/components/layout/Sidebar.tsx`**
   - 为纯执行员显示"任务执行"菜单项

4. **`frontend/src/pages/task/List.tsx`**
   - 创建按钮: `canEdit()` 可见
   - 执行按钮: `canExecute() && status === 'active'` 可见
   - 删除按钮: `canEdit()` 可见

5. **`frontend/src/pages/task/Detail.tsx`**
   - 执行按钮: `canExecute() && task.status === 'active'` 可见
   - 编辑按钮: `canEdit()` 可见

6. **`frontend/src/App.tsx`**
   - 添加 `RoleProtectedRoute` 组件
   - 路由保护:
     - `/datasources/*` → `operator`
     - `/scripts/*` → `operator`
     - `/tasks/create` → `operator`
     - `/review/*` → `reviewer`
     - `/settings/*` → `admin`
     - `/tasks`, `/tasks/:id` → `executor` (可查看)

7. **`frontend/src/i18n/locales/{en,zh}/common.json`**
   - 添加 `executor` 角色翻译
   - 添加 `taskExecution` 菜单翻译

### 数据库迁移

```sql
-- 迁移前
SELECT id, name FROM roles;
 id |   name   
----+----------
 10 | operator
 11 | reviewer
 12 | admin

-- 迁移后
SELECT id, name, description FROM roles;
 id |   name   |                                        description                                         
----+----------+--------------------------------------------------------------------------------------------
 10 | operator | Can create and manage report tasks and scripts
 11 | reviewer | Can review and approve scripts and tasks
 12 | admin    | Full system access
 13 | executor | Can execute approved and active tasks, view task details and execution history (read-only)

-- Alembic版本
SELECT version_num FROM alembic_version;
 version_num  
--------------
 e5f6a7b8c9d0
```

### 角色层级

```
ADMIN > REVIEWER > OPERATOR > EXECUTOR
  ↓         ↓          ↓          ↓
  所有权限   审批权限    编辑权限   执行权限
```

### 测试场景

| 场景 | 预期结果 | 状态 |
|-----|---------|------|
| Executor 访问任务列表 | 可见，无创建/删除按钮 | ✅ |
| Executor 执行 active+approved 任务 | 成功 | ✅ |
| Executor 执行 draft/pending 任务 | 400 错误 | ✅ |
| Executor 执行脚本未审核的任务 | 400 错误 | ✅ |
| Executor 访问 /tasks/create | 重定向到 /dashboard | ✅ |
| Executor 访问 /scripts/edit/1 | 重定向到 /dashboard | ✅ |
| Executor 调用 POST /tasks/ | 403 Forbidden | ✅ |

### 安全审查

- ✅ 前端 UI 控制 + 后端 API 双重保护
- ✅ 路由保护防止 URL 直接访问
- ✅ 执行前校验任务状态和脚本审核状态
- ✅ 无敏感信息暴露到前端

---

## 2025-12-11 Fix Login Flickering Issue

### 问题描述
用户点击登录按钮后，页面闪烁并返回登录页，没有错误提示。

### 根本原因
1. **密码不匹配** - 用户忘记密码，登录返回 401 Unauthorized
2. **Axios 拦截器问题** - 所有 401 错误都会触发重定向到登录页，包括登录失败本身
3. **错误处理缺失** - 登录失败时没有显示错误消息

### 修复方案

#### 1. 创建密码重置迁移
**文件**: `backend/alembic/versions/g7b8c9d0e1f2_reset_admin_password.py`
- 使用 bcrypt 生成 `admin123` 的密码哈希
- 更新 admin 用户的密码
- 如果 admin 用户不存在则创建

#### 2. 修复 Axios 拦截器
**文件**: `frontend/src/api/index.ts` (行 41-49)
```typescript
if (status === 401) {
    // Don't redirect on auth endpoints - let login form handle its own error
    const isAuthEndpoint = error.config?.url?.includes('/auth/');
    if (!isAuthEndpoint) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        window.location.href = '/login';
        message.error(i18n.t('common:message.loginExpired'));
    }
}
```

#### 3. 改进登录错误处理
**文件**: `frontend/src/pages/auth/Login.tsx` (行 26-30)
```typescript
catch (error: any) {
    const errorMsg = error.response?.data?.detail || t('loginFailed');
    message.error(errorMsg);
    console.error('Login failed:', error);
}
```

#### 4. 添加国际化翻译
**文件**: 
- `frontend/src/i18n/locales/en/auth.json`: 添加 `"loginFailed": "Invalid username or password"`
- `frontend/src/i18n/locales/zh/auth.json`: 添加 `"loginFailed": "用户名或密码错误"`

### 测试结果

| 测试场景 | 预期结果 | 状态 |
|---------|---------|------|
| admin/admin123 登录 | 成功跳转到 Dashboard | ✅ |
| 错误密码登录 | 显示错误消息，停留在登录页 | ✅ |
| 页面不再闪烁 | 登录失败时页面稳定 | ✅ |

### 默认管理员凭证
- **用户名**: admin
- **密码**: admin123 (生产环境请修改)

---

## 2025-12-11 Fix Review Center i18n Missing Translations

### 问题描述
审核中心页面（脚本审核、任务审核）显示原始 i18n 键而不是翻译文本：
- `scriptReview.title` 而不是 "脚本审核"
- `taskReview.columns.taskName` 而不是 "任务名称"

### 根本原因
翻译文件存在 (`locales/en/review.json`, `locales/zh/review.json`) 但**未在 i18n 配置中注册**。

**文件**: `frontend/src/i18n/index.ts`
- 缺少 `review.json` 导入
- 缺少 `review` 在 resources 对象中
- 缺少 `'review'` 在 ns 数组中

### 修复方案

在 `frontend/src/i18n/index.ts` 中添加 review 命名空间：

```typescript
// 添加导入
import enReview from './locales/en/review.json';
import zhReview from './locales/zh/review.json';

// 添加到 resources 对象
en: {
  ...
  review: enReview,
},
zh: {
  ...
  review: zhReview,
}

// 添加到 ns 数组
ns: ['common', ..., 'review'],
```

### 测试结果

| 页面 | 修复前 | 修复后 | 状态 |
|------|--------|--------|------|
| Script Review 标题 | `scriptReview.title` | "Script Review" | ✅ |
| Script Review 列 | `scriptReview.columns.*` | 正确显示 | ✅ |
| Task Review 标题 | `taskReview.title` | "Task Review" | ✅ |
| Task Review 列 | `taskReview.columns.*` | 正确显示 | ✅ |

---

## 2025-12-11 Fix User Form Browser Autofill Issue

### 问题描述
点击"新增用户"时，表单被浏览器自动填充已保存的凭证：
- 用户名字段显示 "admin"（黄色背景 = 自动填充）
- 密码字段显示 "••••••••"（自动填充）

### 根本原因
`frontend/src/pages/user/Form.tsx` 缺少 `autoComplete` 属性来阻止浏览器自动填充。

### 修复方案

在 `frontend/src/pages/user/Form.tsx` 中添加 autoComplete 属性：

```tsx
// Form 元素 (line 107)
<Form ... autoComplete="off">

// Username Input (line 121)
<Input ... autoComplete="off" />

// Password Input (line 134)
<Input.Password ... autoComplete="new-password" />

// Confirm Password Input (line 155)
<Input.Password ... autoComplete="new-password" />
```

### 修改的文件

| 文件 | 修改 |
|------|------|
| `frontend/src/pages/user/Form.tsx` | 添加 4 个 autoComplete 属性 |

### 测试结果
- 表单构建成功
- autoComplete 属性已添加，应阻止浏览器自动填充

---

## 2025-12-11 Fix Script List "未关联数据源" Display Issue

### 问题描述
脚本在编辑页面可以正常关联数据源并测试查询，但在列表页面显示"未关联数据源"。

### 根本原因分析

| 组件 | 问题 |
|------|------|
| **Script Model** | 只有 `datasource_id` 外键，缺少 `datasource` relationship |
| **ScriptResponse Schema** | 缺少 `datasource_name` 字段 |
| **list_scripts API** | 没有加载 DataSource 关系 |

### 修复方案

#### 1. Script Model (`backend/app/models/script.py`)
```python
# 添加 datasource 关系
datasource = relationship("DataSource", foreign_keys=[datasource_id])
```

#### 2. ScriptResponse Schema (`backend/app/schemas/script.py`)
```python
class ScriptResponse(ScriptBase):
    # ... 现有字段 ...
    datasource_name: Optional[str] = None  # 新增
```

#### 3. list_scripts API (`backend/app/api/v1/scripts.py`)
```python
# 加载 datasource 关系
query = query.options(
    selectinload(Script.versions),
    joinedload(Script.datasource)  # 新增
)

# 构建响应，填充 datasource_name
items_response = []
for item in items:
    item_dict = ScriptResponse.model_validate(item).model_dump()
    item_dict['datasource_name'] = item.datasource.name if item.datasource else None
    items_response.append(item_dict)
```

### 修改的文件

| 文件 | 修改 |
|------|------|
| `backend/app/models/script.py` | 添加 `datasource` relationship |
| `backend/app/schemas/script.py` | 添加 `datasource_name` 字段 |
| `backend/app/api/v1/scripts.py` | 加载关系并填充 `datasource_name` |

### 测试结果
- API 返回正确的 `datasource_name: "dev-MySQL-v5.6"`
- 列表页面应正确显示数据源名称

---

## 2025-12-11 Fix User Form Role Selection Not Displaying

### 问题描述
创建用户页面，角色选择组件不显示任何选项，只显示错误提示"请至少选择一个角色"，导致无法创建用户。

### 根本原因
`roleApi.list()` 返回的响应已被 axios 拦截器解包，实际返回 `Role[]` 数组，但代码错误地访问 `response.data`。

### 修复内容

| 文件 | 修改 |
|------|------|
| `frontend/src/pages/user/Form.tsx:29` | `response.data` → `response` |
| `frontend/src/pages/user/List.tsx:39` | `response.data` → `response` |
| `frontend/src/api/user.ts:48` | 返回类型 `BaseResponse<Role[]>` → `Role[]` |

### 代码变更
```typescript
// Form.tsx & List.tsx - loadRoles 函数
// 修改前
setRoles(response.data || []);
// 修改后
setRoles(response || []);

// api/user.ts - roleApi.list 返回类型
// 修改前
return api.get<any, BaseResponse<Role[]>>('/roles');
// 修改后
return api.get<any, Role[]>('/roles');
```

### 测试结果
- 前端构建成功
- 角色选择组件应正确显示 4 个角色选项

---

## 2025-12-11 Fix Script List Status Column Showing "-"

### 问题描述
脚本编辑页面状态显示 "Active"，但列表页面状态列显示 "-"。

### 根本原因
- API 返回 `is_active: true` (boolean)
- 前端列表使用 `dataIndex: 'status'` 期望 status 字段
- StatusTag 当 status 为 undefined 时显示 "-"

### 修复内容

| 文件 | 修改 |
|------|------|
| `frontend/src/pages/script/List.tsx:91-97` | 使用 `is_active` 转换为 status 字符串 |
| `frontend/src/types/script.ts:34` | 添加 `is_active: boolean` 字段 |
| `frontend/src/api/settings.ts:13` | 修复 getSmtpConfig 返回类型 |

### 代码变更
```typescript
// List.tsx - 状态列渲染
// 修改前
render: (status: SQLScript['status']) => <StatusTag status={status} />,
// 修改后
render: (_: any, record: SQLScript) => (
  <StatusTag status={record.is_active ? 'active' : 'inactive'} />
),

// script.ts - 类型定义
// 修改前
status: 'active' | 'draft' | 'disabled';
// 修改后
is_active: boolean;
current_version: number;
versions?: ScriptVersion[];
```

### 测试结果
- 前端构建成功
- 脚本列表状态列应显示 "Active" 或 "Inactive"

---

## 2025-12-11: Fix Mixed Chinese/English Error Messages

### Problem
Error messages were displaying mixed Chinese/English content. For example:
- **Before**: "连接失败: Connection test failed: module 'oracledb' has no attribute 'THIN_MODE'"
- **Expected (EN)**: "Connection test failed: module 'oracledb' has no attribute 'THIN_MODE'"
- **Expected (ZH)**: "连接测试失败: module 'oracledb' has no attribute 'THIN_MODE'"

### Root Cause
Backend `database_executor.py` raised hardcoded English errors that got embedded into translated message templates, causing double wrapping.

### Solution
Replaced ~30 hardcoded English error strings in executor files with `t()` i18n calls, ensuring errors are fully translated before being returned to users.

### Files Modified

#### 1. Translation Files
**`backend/app/i18n/locales/en.json`** - Added new translation keys:
- `database.mysql_connection_failed`, `database.postgresql_connection_failed`, `database.oracle_connection_failed`
- `database.sqlserver_not_supported`, `database.mysql_query_failed`, `database.postgresql_query_failed`
- `database.oracle_query_failed`, `database.test_connection_failed`
- `email.attachment_not_found`, `email.smtp_error`, `email.attachment_prepare_failed`
- `auth.user_inactive`
- `recipient_group.invalid_recipients`

**`backend/app/i18n/locales/zh.json`** - Added corresponding Chinese translations

#### 2. Backend Executor Files
**`backend/app/executor/database_executor.py`** - Replaced 9 hardcoded error messages:
```python
# Before
raise DatabaseConnectionError(f"MySQL connection failed: {str(e)}")
# After
raise DatabaseConnectionError(t('database.mysql_connection_failed', error=str(e)))
```

**`backend/app/executor/email_sender.py`** - Replaced 6 hardcoded error messages

#### 3. Backend API Files
**`backend/app/api/deps.py`** - Replaced 6 hardcoded auth error messages:
```python
# Before
detail="Not authenticated"
# After
detail=t('auth.unauthorized')
```

**`backend/app/api/v1/recipients.py`** - Fixed `Email address already exists` → `t('recipient.email_exists')`

**`backend/app/api/v1/recipient_groups.py`** - Fixed 2 messages:
- `Group name already exists` → `t('recipient_group.name_exists')`
- `One or more recipient IDs are invalid` → `t('recipient_group.invalid_recipients')`

**`backend/app/api/v1/datasources.py`** - Removed double translation:
```python
# Before
message = t('database.connection_failed', error=str(e))
# After  
message = str(e)  # Error is already translated in database_executor.py
```

### Design Decision
**Keep technical Python/library error details in English** (helps developers debug), but **translate the wrapper message** to match user's language preference.

### Test Results
```
=== EN ===
database.mysql_connection_failed: MySQL connection failed: socket error
database.test_connection_failed: Connection test failed: test error

=== ZH ===
database.mysql_connection_failed: MySQL连接失败: socket error
database.test_connection_failed: 连接测试失败: test error
```

---

## 2025-12-12 SQL语法验证功能实现

### 问题描述
- **Bug**: 前端TestExecutionModal不检查`response.success`字段，即使后端返回SQL执行错误，仍显示"执行成功，返回行数：0"
- **需求**: 添加SQL语法预检查功能，在发送到数据库之前检测常见语法错误（如尾随逗号、括号不匹配等）

### 变更记录

#### 1. 修复前端Bug
**文件**: `frontend/src/components/script/TestExecutionModal.tsx`
- 在`handleExecute`函数中添加`response.success`检查
- 当`response.success === false`时，显示错误信息而非成功消息

#### 2. 添加sqlglot依赖
**文件**: `backend/requirements.txt`
- 添加`sqlglot>=20.0.0`依赖（纯Python SQL解析器，离线可用）

#### 3. 实现SQL语法验证
**文件**: `backend/app/core/sql_validator.py`
- 新增`_check_trailing_comma_before_keyword()`函数：检测FROM/WHERE/GROUP等关键字前的尾随逗号
- 新增`_check_unmatched_parentheses()`函数：检测未匹配的括号
- 新增`validate_sql_syntax()`函数：使用sqlglot解析+自定义检查
- 支持MySQL/PostgreSQL/Oracle/SQL Server方言

#### 4. 集成到API端点
**文件**: `backend/app/api/v1/scripts.py`
- 在`test_script_execution`函数中添加语法验证步骤
- 在安全验证之后、执行查询之前进行语法检查
- 返回包含行号信息的错误消息

#### 5. 添加i18n翻译
**后端** (`backend/app/i18n/locales/`):
- `en.json`: 添加`syntax_error`和`syntax_error_at_line`键
- `zh.json`: 添加对应中文翻译

**前端** (`frontend/src/i18n/locales/`):
- `en/script.json`: 添加`syntaxError`和`errorAtLine`键
- `zh/script.json`: 添加对应中文翻译

### 测试结果
```
=== Test 1: SQL with trailing comma ===
Is valid: False
Error: Trailing comma before FROM
Details: {'line': 18}

=== Test 2: Valid SQL ===
Is valid: True
Error: None
Details: None

=== Test 3: Unmatched parenthesis ===
Is valid: False
Error: Unmatched opening parenthesis (1 open, 0 close)
Details: None
```

### 技术说明
- `sqlglot`是纯Python库，完全离线工作，无需互联网连接
- 自定义检查补充了sqlglot的宽容解析（sqlglot会自动修复尾随逗号，但数据库不会）
- 错误消息包含行号信息，便于用户定位问题


---

## 2025-12-12 编辑SQL脚本页面性能优化

### 问题描述
用户反馈"编辑SQL脚本"页面加载时间接近10秒，SQL编辑器显示"Loading..."状态过长。

### 性能瓶颈分析

| 问题 | 位置 | 影响 | 原因 |
|------|------|------|------|
| N+1查询问题 | scripts.py:214 | 2-3秒 | datasource使用selectinload产生额外查询 |
| Monaco编辑器同步加载 | SqlEditor.tsx | 3-5秒 | 大型bundle(>20MB)同步导入 |
| 数据顺序加载 | Edit.tsx | 1-2秒 | datasources和script串行请求 |
| Monaco渲染优化缺失 | SqlEditor.tsx | 1秒 | 缺少性能配置选项 |

### 优化方案实施

#### 1. 后端N+1查询修复 (P0)
**文件**: `backend/app/api/v1/scripts.py`
```python
# 修改前 - selectinload产生额外查询
.options(selectinload(Script.versions), selectinload(Script.datasource))

# 修改后 - joinedload用于多对一关系，单次JOIN查询
.options(joinedload(Script.datasource), selectinload(Script.versions))
```

#### 2. Monaco编辑器懒加载 (P0)
**文件**: `frontend/src/components/common/SqlEditor.tsx`
```typescript
import React, { Suspense, lazy } from 'react';

// 懒加载Monaco Editor
const Editor = lazy(() => import('@monaco-editor/react'));

// 使用Suspense包裹
<Suspense fallback={EditorLoading}>
  <Editor ... />
</Suspense>
```

#### 3. Monaco性能配置 (P1)
**文件**: `frontend/src/components/common/SqlEditor.tsx`
```typescript
const baseEditorOptions = {
  scrollBeyondLastLine: false,
  automaticLayout: true,
  renderWhitespace: 'none',
  folding: false,              // 初始禁用折叠加速渲染
  quickSuggestions: false,     // 禁用自动建议
  minimap: { enabled: false }, // 禁用minimap
};
```

#### 4. 并行数据加载 (P2)
**文件**: `frontend/src/pages/script/Edit.tsx`
```typescript
const loadAllData = async () => {
  // 并行加载数据源和脚本数据
  const [datasourcesResult, script] = await Promise.all([
    loadDatasources(),
    scriptApi.get(Number(id))
  ]);
  // ...处理数据
};
```

### 性能测试结果

**优化前**: ~10秒
**优化后**: <1秒 (API响应31-76ms)

```bash
=== Testing Script API Performance (3 runs) ===
Run 1: real 0m0.076s
Run 2: real 0m0.033s
Run 3: real 0m0.031s
```

### 修改文件清单
1. `backend/app/api/v1/scripts.py` - N+1查询修复 (joinedload)
2. `frontend/src/components/common/SqlEditor.tsx` - Monaco懒加载+性能配置
3. `frontend/src/pages/script/Edit.tsx` - 并行数据加载

### 技术说明
- `joinedload` vs `selectinload`: 多对一关系用joinedload(单次JOIN)，一对多关系用selectinload(批量查询)
- React.lazy + Suspense: 代码分割，按需加载大型组件
- Promise.all: 并行执行独立的异步操作，减少总等待时间

---

## 2025-12-13 - 添加软删除功能的枚举类型

### 目标
为报表任务审批工作流添加软删除功能，新增PENDING_DELETE状态和相关审批动作。

### 修改内容

#### 1. TaskStatus枚举扩展
**文件**: `backend/app/models/task.py`
```python
class TaskStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    REJECTED = "rejected"
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING_DELETE = "pending_delete"  # 新增: 待删除状态
```

#### 2. ReviewAction枚举扩展
**文件**: `backend/app/models/review_log.py`
```python
class ReviewAction(str, enum.Enum):
    """Review action types."""
    SUBMIT = "submit"
    APPROVE = "approve"
    REJECT = "reject"
    REQUEST_DELETE = "request_delete"    # 新增: 请求删除
    APPROVE_DELETE = "approve_delete"    # 新增: 批准删除
```

#### 3. 数据库迁移脚本
**文件**: `backend/alembic/versions/h8c9d0e1f2g3_add_pending_delete_enums.py`
- 向taskstatus枚举添加'PENDING_DELETE'值
- 向reviewaction枚举添加'REQUEST_DELETE'和'APPROVE_DELETE'值
- 使用PostgreSQL的`ALTER TYPE ... ADD VALUE IF NOT EXISTS`语法

### 技术说明

#### PostgreSQL枚举扩展
PostgreSQL支持动态添加枚举值：
```sql
ALTER TYPE taskstatus ADD VALUE IF NOT EXISTS 'PENDING_DELETE';
ALTER TYPE reviewaction ADD VALUE IF NOT EXISTS 'REQUEST_DELETE';
ALTER TYPE reviewaction ADD VALUE IF NOT EXISTS 'APPROVE_DELETE';
```

**注意**: PostgreSQL不支持删除枚举值，downgrade函数为空操作。如需完全回滚需：
1. 创建新枚举类型（不含新值）
2. 修改列使用新类型
3. 删除旧类型
4. 重命名新类型

#### 软删除工作流设计
```
ACTIVE/INACTIVE ──request_delete──→ PENDING_DELETE ──approve_delete──→ [物理删除]
                                          │
                                          └──reject──→ ACTIVE (恢复原状态)
```

### 修改文件清单
1. `backend/app/models/task.py` - 添加PENDING_DELETE状态
2. `backend/app/models/review_log.py` - 添加REQUEST_DELETE和APPROVE_DELETE动作
3. `backend/alembic/versions/h8c9d0e1f2g3_add_pending_delete_enums.py` - 数据库迁移脚本

### 迁移执行
```bash
cd backend
alembic upgrade head
```

### 后续任务
- 前端添加"请求删除"按钮和确认对话框
- 后端API实现`/tasks/{id}/request-delete`和`/tasks/{id}/approve-delete`端点
- 更新任务列表筛选器支持PENDING_DELETE状态
- 添加权限控制（只有管理员可批准删除）

### 迁移脚本优化说明

迁移脚本包含智能检测逻辑，处理两种场景：

**场景1: reviewaction枚举已存在**
- 使用`ALTER TYPE ... ADD VALUE IF NOT EXISTS`添加新值

**场景2: review_logs表仍使用String类型**
- 创建reviewaction和resourcetype枚举类型（包含所有值）
- 使用`ALTER COLUMN ... TYPE ... USING ...`转换现有String列为Enum类型
- 确保数据完整性和向后兼容

### 验证步骤
```bash
# 验证Python模型枚举
cd backend
python3 -c "from app.models.task import TaskStatus; from app.models.review_log import ReviewAction; print('TaskStatus:', [s.value for s in TaskStatus]); print('ReviewAction:', [a.value for a in ReviewAction])"

# 输出应为:
# TaskStatus: ['draft', 'pending_approval', 'rejected', 'active', 'inactive', 'pending_delete']
# ReviewAction: ['submit', 'approve', 'reject', 'request_delete', 'approve_delete']
```

---

## 2025-12-13 报表任务审批工作流优化

### 问题修复

#### Bug 1: 编辑按钮跳转错误
- **问题**: 任务详情页点击"编辑"跳转到仪表盘
- **原因**: 缺少 `/tasks/edit/:id` 路由和 Edit.tsx 组件
- **状态**: ✅ 已修复

#### Bug 2: Operator角色操作缺少审批
- **需求**: operator的修改/删除需reviewer审批，Admin免审批
- **状态**: ✅ 已实现

### 变更文件

#### 数据库层
| 文件 | 变更 |
|------|------|
| `backend/app/models/task.py` | TaskStatus添加 `PENDING_DELETE` |
| `backend/app/models/review_log.py` | ReviewAction添加 `REQUEST_DELETE`, `APPROVE_DELETE` |
| `backend/alembic/versions/h8c9d0e1f2g3_add_pending_delete_enums.py` | 新建迁移脚本 |

#### 后端API
| 文件 | 变更 |
|------|------|
| `backend/app/api/v1/tasks.py` | PUT修改审批逻辑、DELETE改为require_admin、新增request-delete和approve-delete端点 |
| `backend/app/schemas/task.py` | TaskStatsResponse添加 `pending_delete` |
| `backend/app/i18n/locales/en.json` | 添加删除相关i18n |
| `backend/app/i18n/locales/zh.json` | 添加删除相关i18n |

#### 前端组件
| 文件 | 变更 |
|------|------|
| `frontend/src/pages/task/Edit.tsx` | **新建** - 任务编辑页面 |
| `frontend/src/App.tsx` | 添加 `/tasks/edit/:id` 路由 |
| `frontend/src/api/task.ts` | 添加 `requestDelete`, `approveDelete` 方法 |
| `frontend/src/types/task.ts` | TaskStatus添加 `pending_delete` |
| `frontend/src/pages/task/List.tsx` | 按角色显示删除/申请删除按钮 |
| `frontend/src/pages/task/Detail.tsx` | 添加编辑和删除按钮 |
| `frontend/src/components/common/StatusTag.tsx` | 添加pending_delete颜色 |
| `frontend/src/i18n/locales/en/task.json` | 添加edit、requestDelete i18n |
| `frontend/src/i18n/locales/zh/task.json` | 添加edit、requestDelete i18n |

### 功能说明

#### 修改审批流程
- **Operator修改任务**: 状态自动重置为 `PENDING_APPROVAL`
- **Admin修改任务**: 直接修改，状态不变

#### 删除审批流程
- **Operator删除**: 点击"申请删除" → 状态变为 `PENDING_DELETE` → Reviewer审批
- **Admin删除**: 直接删除，无需审批

#### 权限对照表
| 操作 | Operator | Admin |
|------|----------|-------|
| 修改任务 | 需审批 | 免审批 |
| 删除任务 | 申请删除 | 直接删除 |

### 测试验证
- [x] 编辑按钮正确跳转到 `/tasks/edit/:id`
- [x] 编辑页面预填充任务数据
- [x] Admin显示"删除"按钮
- [x] 任务统计API包含 `pending_delete` 字段


---

## 2025-12-13 Bug修复：review_logs表列名不匹配

### 问题描述
删除任务时报错 `500 Internal Server Error`，错误信息：
```
column "actor_id" of relation "review_logs" does not exist
```

### 根本原因
数据库迁移文件 `c3d4e5f6a7b8_create_review_logs.py` 中的列名与模型 `review_log.py` 定义不一致：

| 迁移文件 (数据库) | 模型定义 |
|------------------|---------|
| `reviewer_id` | `actor_id` |
| `from_status` | `old_status` |
| `to_status` | `new_status` |

### 修复方案
创建新的数据库迁移脚本，将列名重命名以匹配模型定义。

### 修改文件

| 文件 | 变更内容 |
|------|----------|
| `backend/alembic/versions/i9d0e1f2g3h4_fix_review_logs_columns.py` | **新建** - 迁移脚本修复列名 |

### 迁移脚本内容
```python
def upgrade() -> None:
    # 重命名列
    op.alter_column('review_logs', 'reviewer_id', new_column_name='actor_id')
    op.alter_column('review_logs', 'from_status', new_column_name='old_status')
    op.alter_column('review_logs', 'to_status', new_column_name='new_status')
    
    # 添加 updated_at 列 (TimestampMixin需要)
    op.add_column('review_logs', sa.Column('updated_at', sa.DateTime(), nullable=True))
    
    # 更新外键约束名称
    op.drop_constraint('fk_review_logs_reviewer', 'review_logs', type_='foreignkey')
    op.create_foreign_key('fk_review_logs_actor', 'review_logs', 'users', ['actor_id'], ['id'], ondelete='SET NULL')
    
    # 更新索引名称
    op.drop_index('ix_review_logs_reviewer_id', table_name='review_logs')
    op.create_index('ix_review_logs_actor_id', 'review_logs', ['actor_id'])
```

### 执行步骤
1. 创建迁移脚本
2. 在Docker容器内执行: `docker-compose exec backend alembic upgrade head`
3. 重启后端服务: `docker-compose restart backend`
4. 测试删除功能

### 测试验证
- [x] Admin用户删除任务成功
- [x] 无500错误
- [x] 任务计数正确更新 (11 → 10)
- [x] 成功提示 "Deleted successfully" 显示

---

## 2025-12-13 不定期（手工）执行扩展功能 - 方案B实现

### 概述
为ARDS系统添加 `manual` 调度类型，支持不定期手工执行的报表任务。

### 变更记录

#### 1. Database Agent: Alembic迁移
**新建文件:** `backend/alembic/versions/j0e1f2g3h4i5_add_schedule_type_and_config.py`
- 添加 `schedule_type` VARCHAR(20) 字段到 `report_tasks` 表
- 添加 `schedule_config` JSONB 字段存储调度配置
- 创建索引 `ix_report_tasks_schedule_type`
- 数据迁移逻辑：有调度的任务设为 `cron`，无调度的设为 `manual`

#### 2. Backend Agent: 后端代码更新

**修改文件:**
- `backend/app/models/task.py`
  - 添加 `JSON` import
  - 添加 `schedule_type` 和 `schedule_config` 字段到 ReportTask 模型

- `backend/app/schemas/task.py`
  - 更新 `ScheduleConfigInput.schedule_type` 正则，添加 `manual`
  - 更新 `ReportTaskResponse` 添加 `schedule_type` 和 `schedule_config` 字段

- `backend/app/api/v1/tasks.py`
  - `create_task`: 保存 `schedule_type` 和 `schedule_config` 到任务
  - `execute_task`: 
    - 添加并发执行检查（防止重复执行，返回 409 Conflict）
    - 完成 TODO：调用 `job_manager.execute_task` 在后台执行任务

- `backend/app/i18n/locales/zh.json`: 添加 `execution_already_running` 翻译
- `backend/app/i18n/locales/en.json`: 添加 `execution_already_running` 翻译

#### 3. Frontend Agent: 前端代码更新

**修改文件:**
- `frontend/src/types/task.ts`
  - 更新 `schedule_type` 联合类型，添加 `'manual'`
  - 更新 `ReportTask`, `CreateTaskRequest`, `UpdateTaskRequest` 接口

- `frontend/src/pages/task/Create.tsx`
  - 更新 `scheduleType` state 类型
  - 添加 "On-demand (Manual)" 选项到调度类型下拉框（排第一）
  - 添加 Alert 组件显示手工执行提示信息
  - 更新条件渲染隐藏 manual 类型的时间控件

- `frontend/src/pages/task/Edit.tsx`
  - 同 Create.tsx 的更新

- `frontend/src/pages/task/List.tsx`
  - 更新调度列渲染，manual 类型显示紫色图标和 "On-demand" 文本

- `frontend/src/pages/task/Detail.tsx`
  - 添加 `manual` 到 `scheduleTypeMap`

- `frontend/src/i18n/locales/zh/task.json`
  - 添加 `schedule.manual`: "手工执行"
  - 添加 `fields.manualDescription` 和 `manualHint`
  - 添加 `cron.manual`: "手工执行"

- `frontend/src/i18n/locales/en/task.json`
  - 添加 `schedule.manual`: "On-demand (Manual)"
  - 添加 `fields.manualDescription` 和 `manualHint`
  - 添加 `cron.manual`: "On-demand"

### 验证结果
- ✅ 数据库迁移成功：现有任务正确标记为 `cron` 或 `manual`
- ✅ API返回 `schedule_type` 字段
- ✅ 任务列表显示 "On-demand" 和紫色图标
- ✅ 创建任务页面显示 "On-demand (Manual)" 选项
- ✅ 选择 manual 类型后显示提示信息，隐藏时间控件

### 功能说明
- **手工执行任务**：不设定时调度，需在任务列表中手动点击「执行」按钮运行
- **并发保护**：同一任务正在运行时再次点击提示"正在执行中"(409 Conflict)
- **后台执行**：点击执行后任务在后台运行，立即返回响应

