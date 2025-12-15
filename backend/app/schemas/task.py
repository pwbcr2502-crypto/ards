from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.task import OutputFormat, TaskStatus
from app.models.execution import ExecutionStatus


class TaskScheduleBase(BaseModel):
    """Base schema for TaskSchedule"""
    cron_expression: str = Field(..., min_length=1, max_length=100)
    timezone: str = Field(default="UTC", max_length=50)
    is_enabled: bool = True


class TaskScheduleCreate(TaskScheduleBase):
    """Schema for creating TaskSchedule"""
    pass


class TaskScheduleUpdate(BaseModel):
    """Schema for updating TaskSchedule"""
    cron_expression: Optional[str] = Field(None, min_length=1, max_length=100)
    timezone: Optional[str] = Field(None, max_length=50)
    is_enabled: Optional[bool] = None


class TaskScheduleResponse(TaskScheduleBase):
    """Schema for TaskSchedule response"""
    id: int
    task_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskEmailConfigBase(BaseModel):
    """Base schema for TaskEmailConfig"""
    recipients: str = Field("", min_length=0)  # Comma-separated emails; may be empty if using groups
    cc_recipients: Optional[str] = None
    subject_template: str = Field(..., min_length=1, max_length=255)
    body_template: Optional[str] = None
    send_on_success: bool = True
    send_on_failure: bool = True
    is_enabled: bool = True
    recipient_group_id: Optional[int] = None
    cc_group_id: Optional[int] = None
    mail_template_id: Optional[int] = Field(default=None, gt=0)
    compress_override: Optional[bool] = None
    encrypt_override: Optional[bool] = None
    encrypt_password_override: Optional[str] = Field(default=None, max_length=255)
    to_group_ids: List[int] = Field(default_factory=list)
    cc_group_ids: List[int] = Field(default_factory=list)
    mail_sender_id: Optional[int] = Field(default=None, gt=0)

    @validator('recipients', 'cc_recipients')
    def validate_emails(cls, v):
        if v:
            # Basic email validation
            emails = [e.strip() for e in v.split(',')]
            for email in emails:
                if '@' not in email:
                    raise ValueError(f"Invalid email format: {email}")
        return v


class TaskEmailConfigCreate(TaskEmailConfigBase):
    """Schema for creating TaskEmailConfig"""
    pass


class TaskEmailConfigUpdate(BaseModel):
    """Schema for updating TaskEmailConfig"""
    recipients: Optional[str] = Field(None, min_length=0)
    cc_recipients: Optional[str] = None
    subject_template: Optional[str] = Field(None, min_length=1, max_length=255)
    body_template: Optional[str] = None
    send_on_success: Optional[bool] = None
    send_on_failure: Optional[bool] = None
    is_enabled: Optional[bool] = None
    recipient_group_id: Optional[int] = None
    cc_group_id: Optional[int] = None
    mail_template_id: Optional[int] = Field(default=None, gt=0)
    compress_override: Optional[bool] = None
    encrypt_override: Optional[bool] = None
    encrypt_password_override: Optional[str] = Field(default=None, max_length=255)
    to_group_ids: Optional[List[int]] = None
    cc_group_ids: Optional[List[int]] = None
    mail_sender_id: Optional[int] = Field(default=None, gt=0)


class TaskEmailConfigResponse(TaskEmailConfigBase):
    """Schema for TaskEmailConfig response"""
    id: int
    task_id: int
    created_at: datetime
    updated_at: datetime
    encrypt_password_override: Optional[str] = Field(default=None, exclude=True)
    to_group_names: List[str] = Field(default_factory=list)
    cc_group_names: List[str] = Field(default_factory=list)
    mail_sender_name: Optional[str] = None
    mail_sender_email: Optional[str] = None

    class Config:
        from_attributes = True


class ReportTaskBase(BaseModel):
    """Base schema for ReportTask"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    script_id: int = Field(..., gt=0)
    output_format: OutputFormat = Field(default=OutputFormat.EXCEL, alias="export_format")
    max_rows: int = Field(default=50000, gt=0)
    query_timeout: int = Field(default=300, gt=0)
    is_active: bool = True

    class Config:
        populate_by_name = True  # Accept both field name and alias


class ReportTaskCreate(ReportTaskBase):
    """Schema for creating ReportTask"""
    schedule: Optional[TaskScheduleCreate] = None
    email_config: Optional[TaskEmailConfigCreate] = None
    # Accept frontend fields (will be processed in API)
    schedule_type: Optional[str] = None
    schedule_config: Optional[dict] = None
    parameters: Optional[dict] = None
    email_recipients: Optional[list] = None
    recipient_group_ids: Optional[list] = None


class ReportTaskUpdate(BaseModel):
    """Schema for updating ReportTask"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    script_id: Optional[int] = Field(None, gt=0)
    output_format: Optional[OutputFormat] = None
    max_rows: Optional[int] = Field(None, gt=0)
    query_timeout: Optional[int] = Field(None, gt=0)
    is_active: Optional[bool] = None


class ReportTaskResponse(ReportTaskBase):
    """Schema for ReportTask response"""
    id: int
    status: TaskStatus = TaskStatus.DRAFT
    last_execution_status: Optional[str] = None
    last_execution_time: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    schedule_type: Optional[str] = None
    schedule_config: Optional[dict] = None
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    updated_by: Optional[int] = None
    creator_name: Optional[str] = None  # Enriched from User table
    schedule: Optional[TaskScheduleResponse] = None
    email_config: Optional[TaskEmailConfigResponse] = None
    script_version_id: Optional[int] = None
    reviewer_id: Optional[int] = None
    review_comment: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    submitted_by: Optional[int] = None

    # Script properties (from relationship)
    script_name: Optional[str] = None
    script_report_period: Optional[str] = None
    script_target_department: Optional[str] = None

    class Config:
        from_attributes = True


class TaskStatsResponse(BaseModel):
    """Schema for task statistics"""
    total: int
    active: int
    pending_approval: int
    draft: int
    rejected: int
    inactive: int
    pending_delete: int = 0
    recent_failed: int  # Tasks that failed in last 24 hours


class ExecutionLogResponse(BaseModel):
    """Schema for ExecutionLog response"""
    id: int
    task_id: int
    status: ExecutionStatus
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    rows_processed: int
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    error_message: Optional[str] = None
    triggered_by: Optional[str] = None
    triggered_by_user: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskExecuteRequest(BaseModel):
    """Schema for manual task execution request"""
    task_id: int = Field(..., gt=0)
    custom_params: Optional[dict] = None  # Custom parameters for SQL


class TaskReviewRequest(BaseModel):
    """Schema for reviewing a task"""
    comment: Optional[str] = Field(None, max_length=1000)


class ScheduleConfigInput(BaseModel):
    """Input schema for schedule configuration from frontend."""
    schedule_type: str = Field(..., pattern=r"^(once|daily|weekly|monthly|cron|manual)$")
    times: Optional[List[str]] = Field(default=None)
    days_of_week: Optional[List[int]] = Field(default=None)
    days_of_month: Optional[List[int]] = Field(default=None)
    cron_expression: Optional[str] = Field(default=None)
    timezone: str = Field(default="UTC")

    @validator('times', each_item=True, pre=True)
    def validate_time_format(cls, v):
        import re
        if v and not re.match(r'^([01]?\d|2[0-3]):([0-5]\d)$', str(v)):
            raise ValueError('Time must be in HH:mm format')
        return v

    @validator('days_of_week', each_item=True, pre=True)
    def validate_day_of_week(cls, v):
        if v is not None and (int(v) < 0 or int(v) > 6):
            raise ValueError('Day of week must be 0-6')
        return v

    @validator('days_of_month', each_item=True, pre=True)
    def validate_day_of_month(cls, v):
        if v is not None and (int(v) < 1 or int(v) > 31):
            raise ValueError('Day of month must be 1-31')
        return v


class SchedulePreviewResponse(BaseModel):
    """Response schema for schedule preview."""
    cron_expression: str
    next_runs: List[str]
    is_valid: bool
    error: Optional[str] = None
