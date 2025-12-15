"""Mail sender model for configurable From addresses."""
from sqlalchemy import Column, Integer, String, Boolean, Text
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class MailSender(Base, TimestampMixin):
    """Represents a configured sender for outbound emails."""
    __tablename__ = "mail_senders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    display_name = Column(String(255), nullable=True)
    reply_to = Column(String(255), nullable=True)
    smtp_host = Column(String(255), nullable=True)
    smtp_port = Column(Integer, nullable=True)
    smtp_username = Column(String(255), nullable=True)
    smtp_password_encrypted = Column(String(512), nullable=True)
    use_tls = Column(Boolean, default=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)
    remark = Column(Text, nullable=True)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    email_configs = relationship("TaskEmailConfig", back_populates="mail_sender")

    def __repr__(self):
        return f"<MailSender(id={self.id}, name='{self.name}', email='{self.email}')>"
