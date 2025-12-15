from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.datasource import DatabaseType


class DataSourceBase(BaseModel):
    """Base schema for DataSource"""
    name: str = Field(..., min_length=1, max_length=100)
    type: DatabaseType
    host: str = Field(..., min_length=1, max_length=255)
    port: int = Field(..., gt=0, lt=65536)
    database: str = Field(..., min_length=1, max_length=100)
    username: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    is_active: bool = True


class DataSourceCreate(DataSourceBase):
    """Schema for creating a DataSource"""
    password: str = Field(..., min_length=1)  # Plain text password, will be encrypted


class DataSourceUpdate(BaseModel):
    """Schema for updating a DataSource"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    type: Optional[DatabaseType] = None
    host: Optional[str] = Field(None, min_length=1, max_length=255)
    port: Optional[int] = Field(None, gt=0, lt=65536)
    database: Optional[str] = Field(None, min_length=1, max_length=100)
    username: Optional[str] = Field(None, min_length=1, max_length=100)
    password: Optional[str] = Field(None, min_length=1)  # Plain text password
    description: Optional[str] = None
    is_active: Optional[bool] = None


class DataSourceResponse(DataSourceBase):
    """Schema for DataSource response"""
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    updated_by: Optional[int] = None
    has_password: Optional[bool] = None
    connection_status: Optional[str] = None  # 'available', 'unavailable', or None
    last_tested_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DataSourceTestRequest(BaseModel):
    """Schema for testing DataSource connection"""
    type: DatabaseType
    host: str
    port: int
    database: str
    username: str
    password: str


class DataSourceTestByIdRequest(BaseModel):
    """Schema for testing saved DataSource connection with optional new password"""
    password: Optional[str] = None


class DataSourceTestResponse(BaseModel):
    """Schema for DataSource connection test response"""
    success: bool
    message: str
    connection_time: Optional[float] = None  # seconds


class DataSourceList(BaseModel):
    """Schema for paginated DataSource list"""
    items: list[DataSourceResponse]
    total: int
    page: int
    page_size: int
