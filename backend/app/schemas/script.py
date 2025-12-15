from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.script import ReportPeriod, TargetDepartment, ScriptVersionStatus


class ScriptVersionBase(BaseModel):
    """Base schema for ScriptVersion"""
    sql_content: str = Field(..., min_length=1)
    change_description: Optional[str] = None


class ScriptVersionCreate(ScriptVersionBase):
    """Schema for creating a ScriptVersion"""
    pass


class ScriptVersionResponse(ScriptVersionBase):
    """Schema for ScriptVersion response"""
    id: int
    script_id: int
    version: int
    created_at: datetime
    created_by: Optional[int] = None
    status: ScriptVersionStatus = ScriptVersionStatus.DRAFT
    reviewer_id: Optional[int] = None
    review_comment: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    submitted_by: Optional[int] = None

    class Config:
        from_attributes = True


class ScriptBase(BaseModel):
    """Base schema for Script"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    datasource_id: int = Field(..., gt=0)
    report_period: Optional[ReportPeriod] = None
    target_department: Optional[TargetDepartment] = None
    is_active: bool = True


class ScriptCreate(ScriptBase):
    """Schema for creating a Script"""
    sql_content: str = Field(..., min_length=1)  # Initial version SQL
    change_description: Optional[str] = None  # Description for initial version


class ScriptUpdate(BaseModel):
    """Schema for updating a Script"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    datasource_id: Optional[int] = Field(None, gt=0)
    report_period: Optional[ReportPeriod] = None
    target_department: Optional[TargetDepartment] = None
    is_active: Optional[bool] = None
    sql_content: Optional[str] = Field(None, min_length=1)  # New version SQL
    change_description: Optional[str] = None  # Description for new version


class ScriptResponse(ScriptBase):
    """Schema for Script response"""
    id: int
    current_version: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    updated_by: Optional[int] = None
    versions: Optional[List[ScriptVersionResponse]] = None
    datasource_name: Optional[str] = None
    task_count: Optional[int] = None  # Number of tasks using this script

    class Config:
        from_attributes = True


class ScriptWithCurrentSQL(ScriptResponse):
    """Schema for Script with current SQL content"""
    current_sql: Optional[str] = None


class ScriptTestRequest(BaseModel):
    """Schema for testing SQL script execution"""
    sql_content: str = Field(..., min_length=1)
    datasource_id: int = Field(..., gt=0)
    parameters: Optional[Dict[str, Any]] = None


class ScriptTestResponse(BaseModel):
    """Schema for SQL script test execution response"""
    success: bool
    columns: List[str] = []
    rows: List[Dict[str, Any]] = []
    row_count: int = 0
    execution_time_ms: float = 0
    error: Optional[str] = None
    warning: Optional[str] = None


class ScriptVersionSubmitRequest(BaseModel):
    """Schema for submitting a script version for review"""
    pass  # Empty body


class ScriptVersionReviewRequest(BaseModel):
    """Schema for reviewing a script version"""
    comment: Optional[str] = Field(None, max_length=1000)

    @validator('comment')
    def comment_required_for_reject(cls, v, values):
        # This will be validated in the API endpoint
        return v


class ScriptVersionStatusResponse(BaseModel):
    """Schema for script version status response"""
    id: int
    version: int
    status: ScriptVersionStatus
    reviewer_id: Optional[int] = None
    review_comment: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    submitted_by: Optional[int] = None

    class Config:
        from_attributes = True
