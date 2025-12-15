from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base, TimestampMixin


class TaskEmailConfig(Base, TimestampMixin):
    __tablename__ = "task_email_configs"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("report_tasks.id"), unique=True, nullable=False)
    recipients = Column(Text, nullable=False)  # Comma-separated emails
    cc_recipients = Column(Text, nullable=True)  # Comma-separated emails
    subject_template = Column(String(255), nullable=False)
    body_template = Column(Text, nullable=True)
    send_on_success = Column(Boolean, default=True, nullable=False)
    send_on_failure = Column(Boolean, default=True, nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    # Foreign keys for recipient groups
    recipient_group_id = Column(Integer, ForeignKey("email_recipient_groups.id"), nullable=True)
    cc_group_id = Column(Integer, ForeignKey("email_recipient_groups.id"), nullable=True)
    mail_template_id = Column(Integer, ForeignKey("mail_templates.id"), nullable=True)
    compress_override = Column(Boolean, nullable=True)  # None = inherit template
    encrypt_override = Column(Boolean, nullable=True)   # None = inherit template
    encrypt_password_override = Column(String(255), nullable=True)
    mail_sender_id = Column(Integer, ForeignKey("mail_senders.id"), nullable=True)

    # Relationships
    task = relationship("ReportTask", back_populates="email_config")
    recipient_group = relationship("EmailRecipientGroup", foreign_keys=[recipient_group_id])
    cc_group = relationship("EmailRecipientGroup", foreign_keys=[cc_group_id])
    mail_template = relationship("MailTemplate", back_populates="email_configs")
    mail_sender = relationship("MailSender", back_populates="email_configs")
    group_links = relationship(
        "TaskEmailGroupLink",
        back_populates="email_config",
        cascade="all, delete-orphan"
    )

    @property
    def to_group_ids(self):
        """Return IDs of To recipient groups linked to this config."""
        return [link.group_id for link in self.group_links if link.usage == "to"]

    @property
    def cc_group_ids(self):
        """Return IDs of Cc recipient groups linked to this config."""
        return [link.group_id for link in self.group_links if link.usage == "cc"]

    @property
    def to_group_names(self):
        """Return names of To recipient groups."""
        return [
            link.group.name
            for link in self.group_links
            if link.usage == "to" and link.group
        ]

    @property
    def cc_group_names(self):
        """Return names of Cc recipient groups."""
        return [
            link.group.name
            for link in self.group_links
            if link.usage == "cc" and link.group
        ]

    @property
    def mail_sender_name(self):
        """Display name for the configured sender."""
        if self.mail_sender:
            return self.mail_sender.display_name or self.mail_sender.name or self.mail_sender.email
        return None

    @property
    def mail_sender_email(self):
        """Sender email address if configured."""
        return self.mail_sender.email if self.mail_sender else None

    def __repr__(self):
        return f"<TaskEmailConfig(id={self.id}, task_id={self.task_id})>"


class TaskEmailGroupLink(Base):
    """Association between email configs and recipient groups with usage type."""
    __tablename__ = "task_email_config_groups"

    id = Column(Integer, primary_key=True, index=True)
    email_config_id = Column(Integer, ForeignKey("task_email_configs.id", ondelete="CASCADE"), nullable=False)
    group_id = Column(Integer, ForeignKey("email_recipient_groups.id", ondelete="CASCADE"), nullable=False)
    usage = Column(String(10), nullable=False, default="to")  # to | cc
    created_at = Column(DateTime, server_default=func.now())

    email_config = relationship("TaskEmailConfig", back_populates="group_links")
    group = relationship("EmailRecipientGroup")

    def __repr__(self):
        return f"<TaskEmailGroupLink(email_config_id={self.email_config_id}, group_id={self.group_id}, usage='{self.usage}')>"
