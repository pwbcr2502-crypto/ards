"""Review Center API endpoints."""
from typing import Optional
from datetime import datetime, time
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_db, require_reviewer
from app.models.user import User
from app.models.script import ScriptVersion, ScriptVersionStatus
from app.models.task import ReportTask, TaskStatus
from app.models.review_log import ReviewLog, ResourceType, ReviewAction
from app.schemas.script import ScriptVersionResponse
from app.schemas.task import ReportTaskResponse
from app.schemas.review_log import ReviewLogResponse, ReviewActorResponse
from app.i18n import t

router = APIRouter(prefix="/review", tags=["Review Center"])

def _coerce_datetime_bounds(value: Optional[datetime], is_end: bool) -> Optional[datetime]:
    if value is None:
        return None
    if value.time() != time(0, 0, 0):
        return value
    return datetime.combine(value.date(), time(23, 59, 59, 999999) if is_end else time(0, 0, 0))


@router.get("/scripts")
async def list_pending_script_reviews(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """List script versions pending review (REVIEWER only)."""
    query = select(ScriptVersion).where(
        ScriptVersion.status == ScriptVersionStatus.PENDING_REVIEW
    )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    skip = (page - 1) * page_size
    query = query.options(
        selectinload(ScriptVersion.script)
    ).offset(skip).limit(page_size).order_by(ScriptVersion.submitted_at.desc())

    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "items": [ScriptVersionResponse.model_validate(item) for item in items],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/tasks")
async def list_pending_task_reviews(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """List tasks pending review (REVIEWER only)."""
    query = select(ReportTask).where(
        ReportTask.status == TaskStatus.PENDING_APPROVAL
    )

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    skip = (page - 1) * page_size
    query = query.options(
        selectinload(ReportTask.schedule),
        selectinload(ReportTask.script),
        selectinload(ReportTask.email_config),
        selectinload(ReportTask.script_version)
    ).offset(skip).limit(page_size).order_by(ReportTask.submitted_at.desc())

    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "items": [ReportTaskResponse.model_validate(item) for item in items],
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/actors")
async def list_review_actors(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """List distinct actors appearing in review logs (REVIEWER/ADMIN only)."""
    result = await db.execute(
        select(User.id, User.username)
        .join(ReviewLog, ReviewLog.actor_id == User.id)
        .distinct()
        .order_by(User.username.asc())
    )
    items = [{"id": user_id, "username": username} for (user_id, username) in result.all()]
    return {"items": [ReviewActorResponse.model_validate(item) for item in items]}


@router.get("/logs")
async def list_review_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    resource_type: Optional[ResourceType] = None,
    action: Optional[ReviewAction] = None,
    actor_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """List review logs with pagination and optional filtering."""
    query = select(ReviewLog)

    if resource_type is not None:
        query = query.where(ReviewLog.resource_type == resource_type)
    
    if action is not None:
        query = query.where(ReviewLog.action == action)
        
    if actor_id is not None:
        query = query.where(ReviewLog.actor_id == actor_id)

    if start_date:
        query = query.where(ReviewLog.created_at >= _coerce_datetime_bounds(start_date, is_end=False))
        
    if end_date:
        query = query.where(ReviewLog.created_at <= _coerce_datetime_bounds(end_date, is_end=True))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0
    pages = int((total + page_size - 1) / page_size) if page_size else 0

    skip = (page - 1) * page_size
    query = query.options(
        selectinload(ReviewLog.actor)
    ).offset(skip).limit(page_size).order_by(ReviewLog.created_at.desc())

    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "items": [ReviewLogResponse.model_validate(item) for item in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }
