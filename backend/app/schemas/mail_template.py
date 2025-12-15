"""Mail template schemas."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class MailTemplateBase(BaseModel):
    """Base fields shared by mail templates."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    subject_template: str = Field(..., min_length=1, max_length=255)
    body_template: str = Field(..., min_length=1)
    is_active: bool = True
    compress_enabled: bool = False
    compress_format: str = Field(default="zip", pattern="^(zip)$")
    encrypt_enabled: bool = False
    encrypt_password: Optional[str] = Field(default=None, max_length=255)
    encrypt_hint: Optional[str] = Field(default=None, max_length=255)


class MailTemplateCreate(MailTemplateBase):
    """Payload for creating a mail template."""
    pass


class MailTemplateUpdate(BaseModel):
    """Payload for updating a mail template."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    subject_template: Optional[str] = Field(None, min_length=1, max_length=255)
    body_template: Optional[str] = None
    is_active: Optional[bool] = None
    compress_enabled: Optional[bool] = None
    compress_format: Optional[str] = Field(default=None, pattern="^(zip)$")
    encrypt_enabled: Optional[bool] = None
    encrypt_password: Optional[str] = Field(default=None, max_length=255)
    encrypt_hint: Optional[str] = Field(default=None, max_length=255)


class MailTemplateResponse(MailTemplateBase):
    """Mail template response model."""
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    updated_by: Optional[int] = None
    encrypt_password: Optional[str] = Field(default=None, exclude=True)

    class Config:
        from_attributes = True


class MailTemplateListResponse(BaseModel):
    """Paginated mail template list."""
    items: List[MailTemplateResponse]
    total: int
    page: int
    page_size: int
    pages: int
