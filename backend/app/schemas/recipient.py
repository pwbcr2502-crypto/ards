"""Email recipient and group schemas."""
from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional, List, Literal
from datetime import datetime


# ============= Email Recipient Schemas =============

class EmailRecipientBase(BaseModel):
    """Base schema for EmailRecipient."""
    name: str = Field(..., min_length=1, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    email: EmailStr = Field(..., max_length=255)
    is_active: bool = True


class EmailRecipientCreate(EmailRecipientBase):
    """Schema for creating EmailRecipient."""
    pass


class EmailRecipientUpdate(BaseModel):
    """Schema for updating EmailRecipient."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    email: Optional[EmailStr] = Field(None, max_length=255)
    is_active: Optional[bool] = None


class EmailRecipientResponse(EmailRecipientBase):
    """Schema for EmailRecipient response."""
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    updated_by: Optional[int] = None

    class Config:
        from_attributes = True


class EmailRecipientListResponse(BaseModel):
    """Schema for paginated EmailRecipient list."""
    items: List[EmailRecipientResponse]
    total: int
    skip: int
    limit: int


# ============= Email Recipient Group Schemas =============

class EmailRecipientGroupBase(BaseModel):
    """Base schema for EmailRecipientGroup."""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    is_active: bool = True
    default_usage: Literal["to", "cc", "both"] = "to"


class EmailRecipientGroupCreate(EmailRecipientGroupBase):
    """Schema for creating EmailRecipientGroup."""
    recipient_ids: Optional[List[int]] = Field(default_factory=list)


class EmailRecipientGroupUpdate(BaseModel):
    """Schema for updating EmailRecipientGroup."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    is_active: Optional[bool] = None
    default_usage: Optional[Literal["to", "cc", "both"]] = None


class EmailRecipientGroupResponse(EmailRecipientGroupBase):
    """Schema for EmailRecipientGroup response."""
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    updated_by: Optional[int] = None
    recipients: List[EmailRecipientResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True


class EmailRecipientGroupListResponse(BaseModel):
    """Schema for paginated EmailRecipientGroup list."""
    items: List[EmailRecipientGroupResponse]
    total: int
    skip: int
    limit: int


# ============= Group Member Management Schemas =============

class GroupMemberAdd(BaseModel):
    """Schema for adding members to a group."""
    recipient_ids: List[int] = Field(..., min_items=1)

    @field_validator('recipient_ids')
    @classmethod
    def validate_unique_ids(cls, v):
        """Ensure recipient IDs are unique."""
        if len(v) != len(set(v)):
            raise ValueError("Recipient IDs must be unique")
        return v


class GroupMemberRemove(BaseModel):
    """Schema for removing members from a group."""
    recipient_ids: List[int] = Field(..., min_items=1)

    @field_validator('recipient_ids')
    @classmethod
    def validate_unique_ids(cls, v):
        """Ensure recipient IDs are unique."""
        if len(v) != len(set(v)):
            raise ValueError("Recipient IDs must be unique")
        return v


class GroupMemberResponse(BaseModel):
    """Schema for group member operation response."""
    group_id: int
    added_count: Optional[int] = None
    removed_count: Optional[int] = None
    current_member_count: int
    message: str
