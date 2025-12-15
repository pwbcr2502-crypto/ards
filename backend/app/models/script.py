from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship, Mapped
from typing import Optional
from datetime import datetime
from app.models.base import Base, TimestampMixin
import enum


class ScriptVersionStatus(str, enum.Enum):
    """Script version approval status."""
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    DISABLED = "disabled"


class ReportPeriod(str, enum.Enum):
    """Report period categorization for scripts."""
    DAILY = "daily"
    WEEKLY = "weekly"
    SEMI_MONTHLY = "semi_monthly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    ANNUAL = "annual"
    OTHER = "other"


class TargetDepartment(str, enum.Enum):
    """Target department categorization for scripts."""
    BUSINESS = "business"
    FINANCE = "finance"
    COMPLIANCE = "compliance"
    RISK = "risk"
    INTERNAL_AUDIT = "internal_audit"
    OTHER = "other"


class Script(Base, TimestampMixin):
    __tablename__ = "scripts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    datasource_id = Column(Integer, ForeignKey("datasources.id"), nullable=False)
    current_version = Column(Integer, default=1, nullable=False)
    report_period = Column(Enum(ReportPeriod), nullable=True, index=True)
    target_department = Column(Enum(TargetDepartment), nullable=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    # Relationships
    versions = relationship("ScriptVersion", back_populates="script", cascade="all, delete-orphan")
    datasource = relationship("DataSource", foreign_keys=[datasource_id])

    @property
    def datasource_name(self) -> Optional[str]:
        """Get the datasource name for response serialization."""
        return self.datasource.name if self.datasource else None

    def __repr__(self):
        return f"<Script(id={self.id}, name='{self.name}', version={self.current_version})>"


class ScriptVersion(Base, TimestampMixin):
    __tablename__ = "script_versions"

    id = Column(Integer, primary_key=True, index=True)
    script_id = Column(Integer, ForeignKey("scripts.id"), nullable=False)
    version = Column(Integer, nullable=False)
    sql_content = Column(Text, nullable=False)
    change_description = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)

    # Approval workflow fields
    status = Column(String(20), default='draft', nullable=False, index=True)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    review_comment = Column(Text, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    submitted_at = Column(DateTime, nullable=True)
    submitted_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    script = relationship("Script", back_populates="versions")

    def __repr__(self):
        return f"<ScriptVersion(id={self.id}, script_id={self.script_id}, version={self.version}, status={self.status})>"
