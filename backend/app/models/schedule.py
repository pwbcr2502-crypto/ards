from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, TimestampMixin

class TaskSchedule(Base, TimestampMixin):
    __tablename__ = "task_schedules"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("report_tasks.id"), unique=True, nullable=False)
    cron_expression = Column(String(100), nullable=False)  # e.g., "0 9 * * *"
    timezone = Column(String(50), default="UTC", nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    # Relationships
    task = relationship("ReportTask", back_populates="schedule")

    def __repr__(self):
        return f"<TaskSchedule(id={self.id}, task_id={self.task_id}, cron='{self.cron_expression}')>"
