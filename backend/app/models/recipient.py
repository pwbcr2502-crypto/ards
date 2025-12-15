"""Email recipient and group models."""
from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, Table, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base, TimestampMixin

# Many-to-many association table for recipients and groups
recipient_group_members = Table(
    "recipient_group_members",
    Base.metadata,
    Column("recipient_id", Integer, ForeignKey("email_recipients.id", ondelete="CASCADE"), primary_key=True),
    Column("group_id", Integer, ForeignKey("email_recipient_groups.id", ondelete="CASCADE"), primary_key=True),
    Column("created_at", DateTime, server_default=func.now())
)


class EmailRecipientGroup(Base, TimestampMixin):
    """Email recipient group model for organizing recipients."""
    __tablename__ = "email_recipient_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    default_usage = Column(String(10), nullable=False, default="to")  # to | cc | both
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    # Relationships
    recipients = relationship(
        "EmailRecipient",
        secondary=recipient_group_members,
        back_populates="groups"
    )

    def __repr__(self):
        return f"<EmailRecipientGroup(id={self.id}, name='{self.name}')>"


class EmailRecipient(Base, TimestampMixin):
    """Email recipient model for storing individual recipients."""
    __tablename__ = "email_recipients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    department = Column(String(100), nullable=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_by = Column(Integer, nullable=True)
    updated_by = Column(Integer, nullable=True)

    # Relationships
    groups = relationship(
        "EmailRecipientGroup",
        secondary=recipient_group_members,
        back_populates="recipients"
    )

    def __repr__(self):
        return f"<EmailRecipient(id={self.id}, name='{self.name}', email='{self.email}')>"
