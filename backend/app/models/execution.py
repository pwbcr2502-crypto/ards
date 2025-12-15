from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin
import enum
from datetime import datetime

class ExecutionStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ExecutionLog(Base, TimestampMixin):
    __tablename__ = "execution_logs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("report_tasks.id"), nullable=False, index=True)
    status = Column(Enum(ExecutionStatus), default=ExecutionStatus.PENDING, nullable=False)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    rows_processed = Column(Integer, default=0, nullable=False)
    file_path = Column(String(500), nullable=True)
    file_size = Column(Integer, nullable=True)  # bytes
    error_message = Column(Text, nullable=True)
    triggered_by = Column(String(50), nullable=True)  # 'schedule', 'manual', 'api'
    triggered_by_user = Column(Integer, nullable=True)

    # Relationships
    task = relationship("ReportTask", back_populates="executions")

    def __repr__(self):
        return f"<ExecutionLog(id={self.id}, task_id={self.task_id}, status='{self.status}')>"
