from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, Enum, DateTime, JSON
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin
import enum
from typing import Optional

class OutputFormat(str, enum.Enum):
    EXCEL = "excel"
    CSV = "csv"

class TaskStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_APPROVAL = "pending_approval"
    REJECTED = "rejected"
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING_DELETE = "pending_delete"

class ReportTask(Base, TimestampMixin):
    __tablename__ = "report_tasks"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    script_id = Column(Integer, ForeignKey("scripts.id"), nullable=False)
    output_format = Column(Enum(OutputFormat), default=OutputFormat.EXCEL, nullable=False)
    max_rows = Column(Integer, default=50000, nullable=False)
    query_timeout = Column(Integer, default=300, nullable=False)  # seconds
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    # Task status (replaces is_active functionality, but is_active kept for backward compatibility)
    status = Column(Enum(TaskStatus), default=TaskStatus.DRAFT, nullable=False, index=True)

    # Execution information fields
    last_execution_status = Column(String(20), nullable=True)  # 'success' or 'failed'
    last_execution_time = Column(DateTime, nullable=True)
    next_run_at = Column(DateTime, nullable=True)
    schedule_type = Column(String(20), nullable=True, index=True)  # manual, once, daily, weekly, monthly, cron
    schedule_config = Column(JSON, nullable=True)  # stores times, day_of_week, cron_expression, timezone

    # Approval workflow fields
    script_version_id = Column(Integer, ForeignKey("script_versions.id"), nullable=True)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    review_comment = Column(Text, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    submitted_at = Column(DateTime, nullable=True)
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    schedule = relationship("TaskSchedule", back_populates="task", uselist=False, cascade="all, delete-orphan")
    email_config = relationship("TaskEmailConfig", back_populates="task", uselist=False, cascade="all, delete-orphan")
    executions = relationship("ExecutionLog", back_populates="task", cascade="all, delete-orphan")
    script_version = relationship("ScriptVersion", foreign_keys=[script_version_id])
    script = relationship("Script", foreign_keys=[script_id])

    @property
    def script_name(self) -> Optional[str]:
        script = self.__dict__.get("script")
        return script.name if script else None

    @property
    def script_report_period(self) -> Optional[str]:
        script = self.__dict__.get("script")
        report_period = getattr(script, "report_period", None) if script else None
        return report_period.value if report_period else None

    @property
    def script_target_department(self) -> Optional[str]:
        script = self.__dict__.get("script")
        target_department = getattr(script, "target_department", None) if script else None
        return target_department.value if target_department else None

    def __repr__(self):
        # Use __dict__ to avoid lazy-loading on detached instances
        id_val = self.__dict__.get('id', 'N/A')
        name_val = self.__dict__.get('name', 'N/A')
        return f"<ReportTask(id={id_val}, name='{name_val}')>"
