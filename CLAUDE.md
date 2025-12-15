# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**ARDS (Automated Reporting & Distribution System)** - 企业级自助报表服务系统，用于银行IT部门的报表自动化导出和邮件分发。

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18 + TypeScript + Vite + Ant Design 5 |
| Backend | Python FastAPI (async) |
| Database | PostgreSQL 15 (asyncpg) |
| Task Scheduler | APScheduler |
| Excel Generation | xlsxwriter (constant_memory mode) |
| Email | aiosmtplib + Jinja2 templates |
| i18n | i18next (frontend), middleware (backend) |

## Common Commands

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Database migrations
alembic upgrade head
alembic revision --autogenerate -m "description"

# Frontend
cd frontend
npm install
npm run dev

# Docker (full stack)
docker-compose up -d
docker-compose logs -f backend
```

## Project Structure

```
self_service/
├── backend/
│   ├── app/
│   │   ├── api/v1/                    # REST API endpoints
│   │   │   ├── auth.py                # 认证 (login/logout/me/register)
│   │   │   ├── datasources.py         # 数据源 CRUD + 连接测试
│   │   │   ├── scripts.py             # SQL脚本 CRUD + 版本 + 验证
│   │   │   ├── tasks.py               # 报表任务 + 审批工作流 + 调度
│   │   │   ├── executions.py          # 执行历史 + 下载 + 重试
│   │   │   ├── recipients.py          # 收件人 CRUD
│   │   │   ├── recipient_groups.py    # 收件人组 CRUD
│   │   │   ├── mail_templates.py      # 邮件模板 CRUD ⭐新增
│   │   │   ├── settings.py            # SMTP/系统配置
│   │   │   ├── router.py              # 路由聚合
│   │   │   └── deps.py                # 依赖注入 (get_db, get_current_user)
│   │   ├── core/
│   │   │   ├── security.py            # AES-256加密 + JWT + Bcrypt
│   │   │   ├── sql_validator.py       # SQL黑名单验证 + LIMIT注入
│   │   │   ├── parameter_resolver.py  # 日期参数解析 (${today}等)
│   │   │   ├── exceptions.py          # 自定义异常
│   │   │   └── middleware.py          # I18n中间件 ⭐新增
│   │   ├── executor/
│   │   │   ├── database_executor.py   # 多数据库流式查询
│   │   │   ├── excel_generator.py     # 流式Excel生成
│   │   │   ├── csv_generator.py       # 流式CSV生成
│   │   │   └── email_sender.py        # 邮件发送 + 附件加密
│   │   ├── models/                    # SQLAlchemy models
│   │   │   ├── user.py, datasource.py, script.py, task.py
│   │   │   ├── schedule.py, email_config.py, execution.py
│   │   │   ├── recipient.py, mail_template.py ⭐新增
│   │   │   └── audit.py
│   │   ├── schemas/                   # Pydantic schemas
│   │   └── scheduler/
│   │       └── job_manager.py         # APScheduler任务管理
│   └── alembic/                       # DB migrations
├── frontend/
│   └── src/
│       ├── api/                       # Axios API client
│       ├── components/
│       │   ├── layout/                # MainLayout, Header, Sidebar
│       │   └── common/                # PageHeader, FilterBar, StatusTag, TypeTag
│       ├── pages/                     # 功能页面
│       │   ├── auth/, dashboard/, datasource/, script/
│       │   ├── task/, execution/, recipient/, recipient-group/
│       │   ├── mail-template/ ⭐新增
│       │   └── settings/
│       ├── stores/                    # Zustand (userStore)
│       ├── types/                     # TypeScript类型
│       └── i18n/                      # 国际化 ⭐新增
│           └── locales/{en,zh}/
└── docker-compose.yml
```

## Core Functionality

| 功能模块 | 说明 |
|---------|------|
| 数据源管理 | MySQL/PostgreSQL/Oracle/SQL Server，加密凭证，连接测试 |
| SQL脚本管理 | Monaco编辑器，版本控制，参数化查询，报告周期/部门分类 |
| 报表任务 | Cron调度，Excel/CSV输出，**审批工作流** ⭐ |
| 邮件分发 | 收件人组，**邮件模板**，Jinja2变量，**ZIP压缩/密码加密** ⭐ |
| 执行监控 | 执行历史，文件下载，失败重试 |
| 国际化 | 中英文双语 (i18next) ⭐ |

## Data Model Quick Reference

### Key Tables & Relationships
```
User ──┬── DataSource ──── Script ──── ScriptVersion
       │                      │
       │                      └── ReportTask ──┬── TaskSchedule
       │                                       ├── TaskEmailConfig ── MailTemplate
       │                                       └── ExecutionLog
       │
       └── EmailRecipient ←──M:N──→ EmailRecipientGroup
```

### Key Enums
| Enum | Values |
|------|--------|
| **TaskStatus** | DRAFT → PENDING_APPROVAL → ACTIVE/REJECTED → INACTIVE |
| **ExecutionStatus** | PENDING, RUNNING, SUCCESS, FAILED, CANCELLED |
| **DatabaseType** | MYSQL, POSTGRESQL, ORACLE, SQLSERVER |
| **OutputFormat** | EXCEL, CSV |
| **ReportPeriod** | DAILY, WEEKLY, SEMI_MONTHLY, MONTHLY, QUARTERLY, ANNUAL, OTHER |
| **TargetDepartment** | BUSINESS, FINANCE, COMPLIANCE, RISK, INTERNAL_AUDIT, OTHER |

## API Endpoints Quick Reference

### Authentication `/api/v1/auth`
| Method | Path | Description |
|--------|------|-------------|
| POST | `/login` | 登录，返回JWT |
| POST | `/logout` | 登出 |
| GET | `/me` | 当前用户信息 |

### Data Sources `/api/v1/datasources`
| Method | Path | Description |
|--------|------|-------------|
| GET/POST | `/` | 列表/创建 |
| GET/PUT/DELETE | `/{id}` | 详情/更新/删除 |
| POST | `/test-connection` | 测试未保存连接 |
| POST | `/{id}/test` | 测试已保存连接 |

### Tasks `/api/v1/tasks` ⭐审批工作流
| Method | Path | Description |
|--------|------|-------------|
| GET | `/stats` | 任务统计 |
| GET/POST | `/` | 列表/创建 |
| GET/PUT/DELETE | `/{id}` | 详情/更新/删除 |
| POST | `/{id}/execute` | 手动执行 |
| POST | `/{id}/submit` | **提交审批** |
| POST | `/{id}/approve` | **批准** |
| POST | `/{id}/reject` | **拒绝** |
| POST | `/{id}/activate` | 激活 |
| POST | `/{id}/deactivate` | 停用 |

### Mail Templates `/api/v1/mail-templates` ⭐新增
| Method | Path | Description |
|--------|------|-------------|
| GET/POST | `/` | 列表/创建 |
| GET/PUT/DELETE | `/{id}` | 详情/更新/删除 |

### Executions `/api/v1/executions`
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | 列表 |
| GET | `/{id}` | 详情 |
| GET | `/{id}/download` | 下载文件 |
| POST | `/{id}/retry` | 重试 |

## Business Rules

### Task Approval Workflow ⭐
```
DRAFT ──submit──→ PENDING_APPROVAL ──approve──→ ACTIVE ←──→ INACTIVE
                         │                         ↑
                         └──reject──→ REJECTED ────┘ (修改后可重新提交)
```

### SQL Parameter Resolver
支持的日期变量 (在 `app/core/parameter_resolver.py`):
| 变量 | 说明 | 示例 |
|------|------|------|
| `${today}` | 当前日期 | 2025-12-09 |
| `${yesterday}` | 前一天 | 2025-12-08 |
| `${month_begin}` | 本月开始 | 2025-12-01 |
| `${month_end}` | 本月结束 | 2025-12-31 |
| `${last_month_begin}` | 上月开始 | 2025-11-01 |
| `${last_month_end}` | 上月结束 | 2025-11-30 |
| `${week_begin}` | 本周开始 | 2025-12-09 |
| `${quarter_begin}` | 本季开始 | 2025-10-01 |
| `${year_begin}` | 本年开始 | 2025-01-01 |

### SQL Validation Rules (Banking Compliance)
**黑名单关键词** (禁止):
```
DROP, TRUNCATE, ALTER, UPDATE, DELETE, INSERT, CREATE,
EXEC, EXECUTE, GRANT, REVOKE, SHUTDOWN, DECLARE, CURSOR
```
**白名单规则**:
- 必须以 `SELECT` 或 `WITH` (CTE) 开头
- 禁止多语句执行 (分号分隔)
- 自动移除SQL注释
- 自动注入 LIMIT/TOP 限制

### Mail Template Variables (Jinja2)
```jinja2
{{ task_name }}       - 任务名称
{{ execution_time }}  - 执行时间
{{ row_count }}       - 数据行数
{{ status }}          - 执行状态
{{ error_message }}   - 错误信息 (失败时)
```

## Security Requirements

| 安全措施 | 实现 |
|---------|------|
| 用户密码 | Bcrypt 哈希 |
| 数据库凭证 | AES-256-GCM 加密 |
| API认证 | JWT (HS256, 60分钟过期) |
| SQL防护 | 黑名单 + 白名单验证 |
| 报表文件 | ZIP压缩 + 密码加密 ⭐ |
| 审计日志 | 完整操作记录 |

## Frontend Routes

```
/login                 - 登录
/dashboard             - 仪表板
/datasources[/create|/edit/:id]  - 数据源
/scripts[/create|/edit/:id]      - SQL脚本
/tasks[/create|/:id]             - 报表任务
/executions[/:id]                - 执行历史
/recipients[/create|/edit/:id]   - 收件人
/recipient-groups[/create|/edit/:id] - 收件人组
/mail-templates[/create|/edit/:id]   - 邮件模板 ⭐
/settings/smtp|system            - 系统设置
```

## Standard Workflow

1. First think through the problem, read the codebase for relevant files
2. Write a plan to `tasks/todo.md` with todo items
3. Check in with user for plan verification before beginning
4. Work on todo items, marking complete as you go
5. Provide high-level explanations of changes at each step
6. Keep changes simple and minimal - avoid complex refactoring
7. Add review section to `tasks/todo.md` with summary
8. Review code for security - no sensitive info in frontend
9. Explain functionality and code changes in detail
10. Record modifications in `log.md` after every change

## Parallel Development Mode (并行开发模式)

对于预计超过5分钟的中大型任务，应启用并行Agent开发模式以提高效率：

### 启用条件
- 任务涉及前后端同时修改
- 任务涉及多个独立模块
- 预计开发时间 > 5分钟

### Agent分配策略

| Agent | 负责范围 | 典型文件 |
|-------|---------|---------|
| **Backend Agent** | API端点、Schema、后端i18n | `backend/app/api/`, `backend/app/schemas/`, `backend/app/i18n/` |
| **Frontend Agent** | 组件、页面、前端i18n | `frontend/src/components/`, `frontend/src/pages/`, `frontend/src/i18n/` |
| **Database Agent** | 数据库迁移 (如需要) | `backend/alembic/versions/`, `backend/app/models/` |

### 执行流程
```
1. 分析任务 → 判断是否需要并行开发
2. 制定计划 → 明确各Agent负责的文件和任务
3. 启动Agents → 使用 Task tool 并行启动多个 general-purpose agents
4. 监控进度 → 使用 AgentOutputTool 检查各Agent状态
5. 整合验证 → 确认前后端接口契约一致
```

### 接口契约
并行开发时，前后端需遵循统一的API契约：
- 请求/响应格式在计划阶段确定
- 前端API client (`frontend/src/api/`) 通常已预定义
- 后端Schema (`backend/app/schemas/`) 需与前端类型匹配

### 示例命令
```
用户: "添加脚本测试执行功能"
Claude: 启动2个Agent并行开发
  - Agent 1 (后端): Schema + API + i18n
  - Agent 2 (前端): Modal组件 + 页面修改 + i18n
```
