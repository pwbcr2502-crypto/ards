"""Schemas for mail sender management."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, validator


class MailSenderBase(BaseModel):
    """Shared fields for mail sender."""
    name: str = Field(..., max_length=100)
    email: EmailStr = Field(..., max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    reply_to: Optional[EmailStr] = Field(None, max_length=255)
    smtp_host: Optional[str] = Field(None, max_length=255)
    smtp_port: Optional[int] = Field(None, gt=0)
    smtp_username: Optional[str] = Field(None, max_length=255)
    smtp_password: Optional[str] = Field(default=None, exclude=True)
    use_tls: bool = True
    is_active: bool = True
    is_default: bool = False
    remark: Optional[str] = None

    @validator("name")
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Name cannot be empty")
        return value.strip()


class MailSenderCreate(MailSenderBase):
    """Create payload for mail sender."""
    pass


class MailSenderUpdate(BaseModel):
    """Update payload for mail sender."""
    name: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = Field(None, max_length=255)
    display_name: Optional[str] = Field(None, max_length=255)
    reply_to: Optional[EmailStr] = Field(None, max_length=255)
    smtp_host: Optional[str] = Field(None, max_length=255)
    smtp_port: Optional[int] = Field(None, gt=0)
    smtp_username: Optional[str] = Field(None, max_length=255)
    smtp_password: Optional[str] = Field(default=None)  # No exclude=True here, allow password updates
    use_tls: Optional[bool] = None
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None
    remark: Optional[str] = None


class MailSenderResponse(MailSenderBase):
    """Response model for mail sender."""
    id: int
    has_password: bool = False  # Indicates if SMTP password is configured
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MailSenderListResponse(BaseModel):
    """Paginated list response for mail sender."""
    items: List[MailSenderResponse]
    total: int
    page: int
    page_size: int
    pages: int


class MailSenderTestRequest(BaseModel):
    """Payload for testing sender delivery."""
    to_email: EmailStr = Field(..., max_length=255)
