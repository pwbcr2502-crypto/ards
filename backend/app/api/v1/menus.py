"""Menu Management API endpoints."""
from fastapi import APIRouter, Depends
from typing import List

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.user_management import MenuItem, MenuTreeResponse

router = APIRouter(prefix="/menus", tags=["Menu Management"])


# Menu tree structure definition
MENU_TREE: List[dict] = [
    {
        "code": "dashboard",
        "name_en": "Dashboard",
        "name_zh": "仪表板",
        "path": "/dashboard",
        "icon": "DashboardOutlined",
        "parent_code": None
    },
    {
        "code": "datasources",
        "name_en": "Data Sources",
        "name_zh": "数据源管理",
        "path": "/datasources",
        "icon": "DatabaseOutlined",
        "parent_code": None
    },
    {
        "code": "datasources.list",
        "name_en": "Data Source List",
        "name_zh": "数据源列表",
        "path": "/datasources",
        "icon": None,
        "parent_code": "datasources"
    },
    {
        "code": "datasources.create",
        "name_en": "Create Data Source",
        "name_zh": "创建数据源",
        "path": "/datasources/create",
        "icon": None,
        "parent_code": "datasources"
    },
    {
        "code": "datasources.edit",
        "name_en": "Edit Data Source",
        "name_zh": "编辑数据源",
        "path": "/datasources/edit/:id",
        "icon": None,
        "parent_code": "datasources"
    },
    {
        "code": "scripts",
        "name_en": "SQL Scripts",
        "name_zh": "SQL脚本管理",
        "path": "/scripts",
        "icon": "CodeOutlined",
        "parent_code": None
    },
    {
        "code": "scripts.list",
        "name_en": "Script List",
        "name_zh": "脚本列表",
        "path": "/scripts",
        "icon": None,
        "parent_code": "scripts"
    },
    {
        "code": "scripts.create",
        "name_en": "Create Script",
        "name_zh": "创建脚本",
        "path": "/scripts/create",
        "icon": None,
        "parent_code": "scripts"
    },
    {
        "code": "scripts.edit",
        "name_en": "Edit Script",
        "name_zh": "编辑脚本",
        "path": "/scripts/edit/:id",
        "icon": None,
        "parent_code": "scripts"
    },
    {
        "code": "tasks",
        "name_en": "Report Tasks",
        "name_zh": "报表任务",
        "path": "/tasks",
        "icon": "ScheduleOutlined",
        "parent_code": None
    },
    {
        "code": "tasks.list",
        "name_en": "Task List",
        "name_zh": "任务列表",
        "path": "/tasks",
        "icon": None,
        "parent_code": "tasks"
    },
    {
        "code": "tasks.create",
        "name_en": "Create Task",
        "name_zh": "创建任务",
        "path": "/tasks/create",
        "icon": None,
        "parent_code": "tasks"
    },
    {
        "code": "tasks.detail",
        "name_en": "Task Detail",
        "name_zh": "任务详情",
        "path": "/tasks/:id",
        "icon": None,
        "parent_code": "tasks"
    },
    {
        "code": "executions",
        "name_en": "Execution History",
        "name_zh": "执行历史",
        "path": "/executions",
        "icon": "HistoryOutlined",
        "parent_code": None
    },
    {
        "code": "executions.list",
        "name_en": "Execution List",
        "name_zh": "执行列表",
        "path": "/executions",
        "icon": None,
        "parent_code": "executions"
    },
    {
        "code": "executions.detail",
        "name_en": "Execution Detail",
        "name_zh": "执行详情",
        "path": "/executions/:id",
        "icon": None,
        "parent_code": "executions"
    },
    {
        "code": "recipients",
        "name_en": "Recipients",
        "name_zh": "收件人管理",
        "path": "/recipients",
        "icon": "UserOutlined",
        "parent_code": None
    },
    {
        "code": "recipients.list",
        "name_en": "Recipient List",
        "name_zh": "收件人列表",
        "path": "/recipients",
        "icon": None,
        "parent_code": "recipients"
    },
    {
        "code": "recipients.create",
        "name_en": "Create Recipient",
        "name_zh": "创建收件人",
        "path": "/recipients/create",
        "icon": None,
        "parent_code": "recipients"
    },
    {
        "code": "recipients.edit",
        "name_en": "Edit Recipient",
        "name_zh": "编辑收件人",
        "path": "/recipients/edit/:id",
        "icon": None,
        "parent_code": "recipients"
    },
    {
        "code": "recipient_groups",
        "name_en": "Recipient Groups",
        "name_zh": "收件人组",
        "path": "/recipient-groups",
        "icon": "TeamOutlined",
        "parent_code": None
    },
    {
        "code": "recipient_groups.list",
        "name_en": "Group List",
        "name_zh": "组列表",
        "path": "/recipient-groups",
        "icon": None,
        "parent_code": "recipient_groups"
    },
    {
        "code": "recipient_groups.create",
        "name_en": "Create Group",
        "name_zh": "创建组",
        "path": "/recipient-groups/create",
        "icon": None,
        "parent_code": "recipient_groups"
    },
    {
        "code": "recipient_groups.edit",
        "name_en": "Edit Group",
        "name_zh": "编辑组",
        "path": "/recipient-groups/edit/:id",
        "icon": None,
        "parent_code": "recipient_groups"
    },
    {
        "code": "mail_templates",
        "name_en": "Mail Templates",
        "name_zh": "邮件模板",
        "path": "/mail-templates",
        "icon": "MailOutlined",
        "parent_code": None
    },
    {
        "code": "mail_templates.list",
        "name_en": "Template List",
        "name_zh": "模板列表",
        "path": "/mail-templates",
        "icon": None,
        "parent_code": "mail_templates"
    },
    {
        "code": "mail_templates.create",
        "name_en": "Create Template",
        "name_zh": "创建模板",
        "path": "/mail-templates/create",
        "icon": None,
        "parent_code": "mail_templates"
    },
    {
        "code": "mail_templates.edit",
        "name_en": "Edit Template",
        "name_zh": "编辑模板",
        "path": "/mail-templates/edit/:id",
        "icon": None,
        "parent_code": "mail_templates"
    },
    {
        "code": "review",
        "name_en": "Review Center",
        "name_zh": "审核中心",
        "path": "/review",
        "icon": "AuditOutlined",
        "parent_code": None
    },
    {
        "code": "review.scripts",
        "name_en": "Script Review",
        "name_zh": "脚本审核",
        "path": "/review/scripts",
        "icon": None,
        "parent_code": "review"
    },
    {
        "code": "review.tasks",
        "name_en": "Task Review",
        "name_zh": "任务审核",
        "path": "/review/tasks",
        "icon": None,
        "parent_code": "review"
    },
    {
        "code": "review.history",
        "name_en": "Audit History",
        "name_zh": "审核历史",
        "path": "/review/history",
        "icon": None,
        "parent_code": "review"
    },
    {
        "code": "settings",
        "name_en": "Settings",
        "name_zh": "系统设置",
        "path": "/settings",
        "icon": "SettingOutlined",
        "parent_code": None
    },
    {
        "code": "settings.smtp",
        "name_en": "SMTP Settings",
        "name_zh": "SMTP设置",
        "path": "/settings/smtp",
        "icon": None,
        "parent_code": "settings"
    },
    {
        "code": "settings.system",
        "name_en": "System Settings",
        "name_zh": "系统设置",
        "path": "/settings/system",
        "icon": None,
        "parent_code": "settings"
    },
    {
        "code": "users",
        "name_en": "User Management",
        "name_zh": "用户管理",
        "path": "/users",
        "icon": "UserOutlined",
        "parent_code": None
    },
    {
        "code": "users.list",
        "name_en": "User List",
        "name_zh": "用户列表",
        "path": "/users",
        "icon": None,
        "parent_code": "users"
    },
    {
        "code": "users.create",
        "name_en": "Create User",
        "name_zh": "创建用户",
        "path": "/users/create",
        "icon": None,
        "parent_code": "users"
    },
    {
        "code": "users.edit",
        "name_en": "Edit User",
        "name_zh": "编辑用户",
        "path": "/users/edit/:id",
        "icon": None,
        "parent_code": "users"
    },
    {
        "code": "roles",
        "name_en": "Role Management",
        "name_zh": "角色管理",
        "path": "/roles",
        "icon": "SafetyOutlined",
        "parent_code": None
    },
    {
        "code": "roles.list",
        "name_en": "Role List",
        "name_zh": "角色列表",
        "path": "/roles",
        "icon": None,
        "parent_code": "roles"
    },
    {
        "code": "roles.edit",
        "name_en": "Edit Role",
        "name_zh": "编辑角色",
        "path": "/roles/edit/:id",
        "icon": None,
        "parent_code": "roles"
    }
]


@router.get("", response_model=MenuTreeResponse)
async def get_menu_tree(
    current_user: User = Depends(get_current_user)
):
    """Get the complete menu tree structure.

    This endpoint returns all available menu items in the system.
    The frontend can filter menus based on user permissions.
    """
    menu_items = [MenuItem(**menu) for menu in MENU_TREE]
    return MenuTreeResponse(menus=menu_items)
