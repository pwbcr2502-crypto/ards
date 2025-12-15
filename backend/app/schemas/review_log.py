from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.review_log import ReviewAction, ResourceType
class ReviewActorResponse(BaseModel):
    id: int
    username: str

    class Config:
        from_attributes = True


class ReviewLogResponse(BaseModel):
    """Schema for ReviewLog response"""
    id: int
    resource_type: str
    resource_id: int
    action: str
    actor_id: Optional[int] = None
    actor: Optional[ReviewActorResponse] = None
    comment: Optional[str] = None
    old_status: Optional[str] = None
    new_status: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
