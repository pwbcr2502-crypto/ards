"""Mail template model for reusable email subjects and bodies."""
from sqlalchemy import Column, Integer, String, Text, Boolean
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class MailTemplate(Base, TimestampMixin):
    """Reusable email template."""
    __tablename__ = "mail_templates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    subject_template = Column(String(255), nullable=False)
    body_template = Column(Text, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    compress_enabled = Column(Boolean, default=False, nullable=False)
    compress_format = Column(String(10), default="zip", nullable=False)
    encrypt_enabled = Column(Boolean, default=False, nullable=False)
    encrypt_password = Column(String(255), nullable=True)
    encrypt_hint = Column(String(255), nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    # Relationships
    email_configs = relationship("TaskEmailConfig", back_populates="mail_template")

    def __repr__(self) -> str:
        return f"<MailTemplate(id={self.id}, name='{self.name}')>"
