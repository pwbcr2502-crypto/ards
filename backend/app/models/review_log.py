from sqlalchemy import Column, Integer, String, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin
import enum


class ReviewAction(str, enum.Enum):
    """Review action types."""
    SUBMIT = "submit"
    APPROVE = "approve"
    REJECT = "reject"
    REQUEST_DELETE = "request_delete"
    APPROVE_DELETE = "approve_delete"


class ResourceType(str, enum.Enum):
    """Resource types for review."""
    SCRIPT_VERSION = "script_version"
    TASK = "task"


class ReviewLog(Base, TimestampMixin):
    """Audit log for all review actions."""
    __tablename__ = "review_logs"

    id = Column(Integer, primary_key=True, index=True)
    # Use String for compatibility with existing DB (historical values may exist)
    resource_type = Column(String(50), nullable=False, index=True)
    resource_id = Column(Integer, nullable=False, index=True)
    action = Column(String(20), nullable=False, index=True)
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    comment = Column(Text, nullable=True)
    old_status = Column(String(50), nullable=True)
    new_status = Column(String(50), nullable=True)

    # Relationships
    actor = relationship("User", foreign_keys=[actor_id])

    def __repr__(self):
        return f"<ReviewLog(id={self.id}, resource_type={self.resource_type}, action={self.action}, actor_id={self.actor_id})>"
