"""Pydantic schemas for User and Role Management."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator


# ============== Role Schemas ==============

class RoleBase(BaseModel):
    """Base role schema."""
    name: str = Field(..., min_length=1, max_length=20, description="Role name (e.g., admin, reviewer)")
    description: Optional[str] = Field(None, max_length=255, description="Role description")


class RoleResponse(BaseModel):
    """Role response schema with menu permissions."""
    id: int
    name: str
    description: Optional[str]
    menus: List[str] = Field(default_factory=list, description="List of menu codes this role has access to")
    user_count: Optional[int] = Field(None, description="Number of users with this role")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RoleUpdate(BaseModel):
    """Schema for updating role description."""
    description: Optional[str] = Field(None, max_length=255)


class RoleMenuUpdate(BaseModel):
    """Schema for updating role menu permissions."""
    menu_codes: List[str] = Field(..., description="List of menu codes to grant access to")

    @field_validator('menu_codes')
    @classmethod
    def validate_menu_codes(cls, v: List[str]) -> List[str]:
        """Validate menu codes are not empty and contain valid codes."""
        if not v:
            return []
        # Remove duplicates
        return list(set(v))


# ============== User Schemas ==============

class UserBase(BaseModel):
    """Base user schema."""
    username: str = Field(..., min_length=3, max_length=50, description="Unique username")
    email: EmailStr = Field(..., description="User email address")
    full_name: Optional[str] = Field(None, max_length=100, description="Full name of the user")
    is_active: bool = Field(True, description="Whether the user is active")


class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str = Field(..., min_length=6, max_length=50, description="User password")
    role_ids: List[int] = Field(default_factory=list, description="List of role IDs to assign")


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None
    role_ids: Optional[List[int]] = Field(None, description="List of role IDs to assign")


class UserResponse(BaseModel):
    """User response schema."""
    id: int
    username: str
    email: Optional[str]
    full_name: Optional[str]
    is_active: bool
    is_superuser: bool
    roles: List[dict] = Field(default_factory=list, description="List of roles assigned to user")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Paginated user list response."""
    total: int = Field(..., description="Total number of users")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Number of items per page")
    items: List[UserResponse] = Field(..., description="List of users")


class PasswordReset(BaseModel):
    """Schema for resetting user password."""
    new_password: str = Field(..., min_length=6, max_length=50, description="New password")


# ============== Menu Schemas ==============

class MenuItem(BaseModel):
    """Menu item schema."""
    code: str = Field(..., description="Menu code (e.g., 'dashboard', 'datasources')")
    name_en: str = Field(..., description="Menu name in English")
    name_zh: str = Field(..., description="Menu name in Chinese")
    path: str = Field(..., description="Frontend route path")
    icon: Optional[str] = Field(None, description="Icon name")
    parent_code: Optional[str] = Field(None, description="Parent menu code for nested menus")


class MenuTreeResponse(BaseModel):
    """Response schema for menu tree structure."""
    menus: List[MenuItem] = Field(..., description="List of all available menu items")
