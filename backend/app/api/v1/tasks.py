"""Report Task API endpoints."""
from typing import Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import IntegrityError

from app.api.deps import get_db, get_current_user, require_reviewer, require_operator, require_executor, require_admin
from app.core.security import encrypt_password
from app.models.user import User, RoleType
from app.models.task import ReportTask, TaskStatus
from app.models.schedule import TaskSchedule
from app.models.email_config import TaskEmailConfig, TaskEmailGroupLink
from app.models.execution import ExecutionLog, ExecutionStatus
from app.models.recipient import EmailRecipientGroup
from app.models.mail_sender import MailSender
from app.models.script import Script, ScriptVersion, ScriptVersionStatus, ReportPeriod, TargetDepartment
from app.models.review_log import ReviewLog, ReviewAction, ResourceType
from app.schemas.task import (
    ReportTaskCreate, ReportTaskUpdate, ReportTaskResponse,
    TaskScheduleCreate, TaskScheduleUpdate, TaskScheduleResponse,
    TaskEmailConfigCreate, TaskEmailConfigUpdate, TaskEmailConfigResponse,
    TaskStatsResponse, TaskReviewRequest,
    ScheduleConfigInput, SchedulePreviewResponse
)
from app.core.cron_utils import validate_cron_expression, generate_cron_expression, get_next_run_times
from app.i18n import t

router = APIRouter(prefix="/tasks", tags=["Report Tasks"])

_TASK_RESPONSE_OPTIONS = (
    selectinload(ReportTask.schedule),
    selectinload(ReportTask.script),
    selectinload(ReportTask.script_version),
    selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.mail_template),
    selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.mail_sender),
    selectinload(ReportTask.email_config)
    .selectinload(TaskEmailConfig.group_links)
    .selectinload(TaskEmailGroupLink.group),
)


async def _get_task_for_response(db: AsyncSession, task_id: int) -> Optional[ReportTask]:
    """Load a task with relationships required by ReportTaskResponse.

    This prevents MissingGreenlet errors when Pydantic accesses lazy relationships.
    """
    result = await db.execute(
        select(ReportTask).options(*_TASK_RESPONSE_OPTIONS).where(ReportTask.id == task_id)
    )
    return result.scalar_one_or_none()


def _is_task_name_unique_violation(exc: IntegrityError) -> bool:
    """Return True if IntegrityError is due to report_tasks.name uniqueness."""
    original = getattr(exc, "orig", None)
    text = str(original or exc).lower()
    return (
        "key (name)=" in text
        and ("ix_report_tasks_name" in text or "report_tasks_name_key" in text)
    )


@router.post("/schedule/preview", response_model=SchedulePreviewResponse)
async def preview_schedule(
    config: ScheduleConfigInput,
    current_user: User = Depends(get_current_user)
):
    """Preview cron expression and next run times from schedule config."""
    try:
        # If cron expression is provided directly, use it
        if config.cron_expression:
            cron = config.cron_expression
        # If once type, return empty
        elif config.schedule_type == 'once':
            return SchedulePreviewResponse(
                cron_expression="",
                next_runs=[],
                is_valid=True
            )
        # Generate cron from config
        else:
            cron = generate_cron_expression(
                config.schedule_type,
                config.times or [],
                config.days_of_week,
                config.days_of_month
            )

        # Validate the cron expression
        is_valid, error = validate_cron_expression(cron)
        if not is_valid:
            return SchedulePreviewResponse(
                cron_expression=cron,
                next_runs=[],
                is_valid=False,
                error=error
            )

        # Get next run times
        next_runs = get_next_run_times(cron, 5)

        return SchedulePreviewResponse(
            cron_expression=cron,
            next_runs=[dt.isoformat() for dt in next_runs],
            is_valid=True
        )
    except ValueError as e:
        return SchedulePreviewResponse(
            cron_expression="",
            next_runs=[],
            is_valid=False,
            error=str(e)
        )


def _encrypt_optional_secret(secret: Optional[str]) -> Optional[str]:
    """Encrypt non-empty secrets with marker to avoid double-encryption."""
    if secret is None:
        return None
    if secret == "":
        return None
    if secret.startswith("enc:"):
        return secret
    return f"enc:{encrypt_password(secret)}"


@router.get("/stats", response_model=TaskStatsResponse)
async def get_task_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get task statistics by status."""
    # Count tasks by status
    total = await db.scalar(select(func.count(ReportTask.id))) or 0
    active = await db.scalar(
        select(func.count(ReportTask.id)).where(ReportTask.status == TaskStatus.ACTIVE)
    ) or 0
    pending_approval = await db.scalar(
        select(func.count(ReportTask.id)).where(ReportTask.status == TaskStatus.PENDING_APPROVAL)
    ) or 0
    draft = await db.scalar(
        select(func.count(ReportTask.id)).where(ReportTask.status == TaskStatus.DRAFT)
    ) or 0
    rejected = await db.scalar(
        select(func.count(ReportTask.id)).where(ReportTask.status == TaskStatus.REJECTED)
    ) or 0
    inactive = await db.scalar(
        select(func.count(ReportTask.id)).where(ReportTask.status == TaskStatus.INACTIVE)
    ) or 0
    pending_delete = await db.scalar(
        select(func.count(ReportTask.id)).where(ReportTask.status == TaskStatus.PENDING_DELETE)
    ) or 0

    # Count tasks that failed in last 24 hours
    yesterday = datetime.utcnow() - timedelta(hours=24)
    recent_failed = await db.scalar(
        select(func.count(ReportTask.id)).where(
            and_(
                ReportTask.last_execution_status == 'failed',
                ReportTask.last_execution_time >= yesterday
            )
        )
    ) or 0

    return TaskStatsResponse(
        total=total,
        active=active,
        pending_approval=pending_approval,
        draft=draft,
        rejected=rejected,
        inactive=inactive,
        pending_delete=pending_delete,
        recent_failed=recent_failed
    )


@router.get("/")
async def list_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[TaskStatus] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    report_period: Optional[ReportPeriod] = None,
    target_department: Optional[TargetDepartment] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all report tasks."""
    # Convert page/page_size to skip/limit for database query
    skip = (page - 1) * page_size
    limit = page_size

    query = select(ReportTask)

    # Add JOIN if filtering by script properties
    if report_period or target_department:
        query = query.join(Script, ReportTask.script_id == Script.id)
        if report_period:
            query = query.where(Script.report_period == report_period)
        if target_department:
            query = query.where(Script.target_department == target_department)

    if status is not None:
        query = query.where(ReportTask.status == status)
    elif is_active is not None:
        query = query.where(ReportTask.is_active == is_active)

    if search:
        query = query.where(ReportTask.name.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    query = query.options(
        selectinload(ReportTask.script),
        selectinload(ReportTask.schedule),
        selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.mail_template),
        selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.mail_sender),
        selectinload(ReportTask.email_config)
        .selectinload(TaskEmailConfig.group_links)
        .selectinload(TaskEmailGroupLink.group)
    ).offset(skip).limit(limit).order_by(ReportTask.created_at.desc())
    result = await db.execute(query)
    items = result.scalars().all()

    # Collect all unique creator IDs to batch-query users
    creator_ids = {item.created_by for item in items if item.created_by}
    creator_map = {}
    if creator_ids:
        user_result = await db.execute(select(User).where(User.id.in_(creator_ids)))
        creator_map = {u.id: u.username for u in user_result.scalars().all()}

    # Build response items with script information and creator name
    response_items = []
    for item in items:
        task_dict = ReportTaskResponse.model_validate(item).model_dump()
        # Add script information
        if item.script:
            task_dict["script_name"] = item.script.name
            task_dict["script_report_period"] = item.script.report_period.value if item.script.report_period else None
            task_dict["script_target_department"] = item.script.target_department.value if item.script.target_department else None
        # Add creator name
        if item.created_by and item.created_by in creator_map:
            task_dict["creator_name"] = creator_map[item.created_by]
        response_items.append(task_dict)

    return {
        "items": response_items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size
    }


@router.get("/{id}", response_model=ReportTaskResponse)
async def get_task(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get task by ID with schedule and email config."""
    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    task_data = ReportTaskResponse.model_validate(task).model_dump(by_alias=True)

    if not task_data.get("last_execution_time") or not task_data.get("last_execution_status"):
        latest_execution = await db.scalar(
            select(ExecutionLog)
            .where(ExecutionLog.task_id == id)
            .order_by(ExecutionLog.created_at.desc())
            .limit(1)
        )
        if latest_execution is not None:
            task_data["last_execution_time"] = (
                latest_execution.end_time
                or latest_execution.start_time
                or latest_execution.created_at
            )
            task_data["last_execution_status"] = (
                latest_execution.status.value
                if hasattr(latest_execution.status, "value")
                else str(latest_execution.status)
            )

    if not task_data.get("next_run_at"):
        schedule = getattr(task, "schedule", None)
        cron_expression = getattr(schedule, "cron_expression", None) if schedule else None
        is_enabled = getattr(schedule, "is_enabled", False) if schedule else False
        if is_enabled and cron_expression:
            next_runs = get_next_run_times(cron_expression, 1)
            if next_runs:
                task_data["next_run_at"] = next_runs[0]

    return task_data


@router.post("/", response_model=ReportTaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    data: ReportTaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Create a new report task. OPERATOR/ADMIN only.

    New tasks are automatically submitted for approval (status=PENDING_APPROVAL).
    """
    # Check name uniqueness early for a friendly error (still race-safe via IntegrityError handling).
    existing = await db.scalar(select(ReportTask.id).where(ReportTask.name == data.name))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=t('task.name_exists'))

    task = ReportTask(
        name=data.name,
        description=data.description,
        script_id=data.script_id,
        output_format=data.output_format,
        max_rows=data.max_rows,
        query_timeout=data.query_timeout,
        is_active=data.is_active,
        created_by=current_user.id,
        updated_by=current_user.id,
        schedule_type=data.schedule_type,
        schedule_config=data.schedule_config,
        # Auto-submit for approval
        status=TaskStatus.PENDING_APPROVAL,
        submitted_at=datetime.utcnow(),
        submitted_by=current_user.id
    )
    db.add(task)
    try:
        await db.flush()  # Get task.id without committing
    except IntegrityError as exc:
        await db.rollback()
        if _is_task_name_unique_violation(exc):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=t('task.name_exists')) from exc
        raise

    # If schedule_config provided, create TaskSchedule
    if data.schedule_type and data.schedule_config:
        try:
            if data.schedule_type == 'cron':
                cron_expr = data.schedule_config.get('cron_expression', '')
            elif data.schedule_type == 'once':
                cron_expr = ''  # One-time tasks don't have cron
            else:
                cron_expr = generate_cron_expression(
                    data.schedule_type,
                    data.schedule_config.get('times', []),
                    data.schedule_config.get('day_of_week'),
                    data.schedule_config.get('day_of_month')
                )

            if cron_expr:
                schedule = TaskSchedule(
                    task_id=task.id,
                    cron_expression=cron_expr,
                    timezone=data.schedule_config.get('timezone', 'UTC'),
                    is_enabled=True
                )
                db.add(schedule)
        except Exception as e:
            # Log but don't fail task creation if schedule creation fails
            import logging
            logging.warning(f"Failed to create schedule for task {task.id}: {e}")

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if _is_task_name_unique_violation(exc):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=t('task.name_exists')) from exc
        raise

    # Re-fetch with relationships loaded to avoid lazy-load in async context
    result = await db.execute(
        select(ReportTask)
        .options(
            selectinload(ReportTask.schedule),
            selectinload(ReportTask.email_config),
            selectinload(ReportTask.script)
        )
        .where(ReportTask.id == task.id)
    )
    task = result.scalar_one()

    return task


@router.put("/{id}", response_model=ReportTaskResponse)
async def update_task(
    id: int,
    data: ReportTaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Update a report task. OPERATOR/ADMIN only.

    For Operator: Task status is reset to PENDING_APPROVAL after update.
    For Admin: Task can be updated without requiring approval.
    """
    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    # Check if user is admin
    is_admin = current_user.has_role(RoleType.ADMIN)

    # Save old status for review log
    old_status = task.status

    update_data = data.model_dump(exclude_unset=True)
    new_name = update_data.get("name")
    if new_name is not None and new_name != task.name:
        existing = await db.scalar(
            select(ReportTask.id).where(and_(ReportTask.name == new_name, ReportTask.id != id))
        )
        if existing is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=t('task.name_exists'))

    for field, value in update_data.items():
        setattr(task, field, value)

    task.updated_by = current_user.id

    # If not admin, reset to PENDING_APPROVAL
    if not is_admin:
        task.status = TaskStatus.PENDING_APPROVAL
        task.submitted_at = datetime.utcnow()
        task.submitted_by = current_user.id

        # Create review log
        review_log = ReviewLog(
            resource_type=ResourceType.TASK,
            resource_id=task.id,
            action=ReviewAction.SUBMIT,
            actor_id=current_user.id,
            old_status=old_status.value if old_status else None,
            new_status=TaskStatus.PENDING_APPROVAL.value
        )
        db.add(review_log)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        if _is_task_name_unique_violation(exc):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=t('task.name_exists')) from exc
        raise
    return task


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete a report task. ADMIN only.

    This endpoint directly deletes the task without approval workflow.
    Operators should use the request-delete endpoint instead.
    """
    result = await db.execute(select(ReportTask).where(ReportTask.id == id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    await db.delete(task)
    await db.commit()


@router.post("/{id}/activate", response_model=ReportTaskResponse)
async def activate_task(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Activate a task. OPERATOR/ADMIN only."""
    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    task.is_active = True
    task.updated_by = current_user.id
    await db.commit()
    return task


@router.post("/{id}/deactivate", response_model=ReportTaskResponse)
async def deactivate_task(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Deactivate a task. OPERATOR/ADMIN only."""
    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    task.is_active = False
    task.status = TaskStatus.INACTIVE
    task.updated_by = current_user.id
    await db.commit()
    return task


@router.post("/{id}/submit", response_model=ReportTaskResponse)
async def submit_task(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Submit a task for approval (draft -> pending_approval). OPERATOR/ADMIN only."""
    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    if task.status != TaskStatus.DRAFT and task.status != TaskStatus.REJECTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('task.invalid_status_transition')
        )

    # Update status
    old_status = task.status
    task.status = TaskStatus.PENDING_APPROVAL
    task.submitted_at = datetime.utcnow()
    task.submitted_by = current_user.id
    task.updated_by = current_user.id

    # Create review log
    review_log = ReviewLog(
        resource_type=ResourceType.TASK,
        resource_id=task.id,
        action=ReviewAction.SUBMIT,
        actor_id=current_user.id,
        old_status=old_status.value,
        new_status=TaskStatus.PENDING_APPROVAL.value
    )
    db.add(review_log)

    await db.commit()
    return task


@router.post("/{id}/approve", response_model=ReportTaskResponse)
async def approve_task(
    id: int,
    data: TaskReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Approve a task (pending_approval -> active). REVIEWER only."""
    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    if task.status != TaskStatus.PENDING_APPROVAL:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('task.invalid_status_transition')
        )

    # Self-review check
    if task.submitted_by == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('review.self_review_not_allowed')
        )

    # Script validation: Check task's script_version has status=APPROVED
    if task.script_version_id:
        if not task.script_version or task.script_version.status != ScriptVersionStatus.APPROVED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('task.script_not_approved')
            )

    # Update status
    old_status = task.status
    task.status = TaskStatus.ACTIVE
    task.is_active = True
    task.reviewer_id = current_user.id
    task.review_comment = data.comment
    task.reviewed_at = datetime.utcnow()
    task.updated_by = current_user.id

    # Create review log
    review_log = ReviewLog(
        resource_type=ResourceType.TASK,
        resource_id=task.id,
        action=ReviewAction.APPROVE,
        actor_id=current_user.id,
        comment=data.comment,
        old_status=old_status.value,
        new_status=TaskStatus.ACTIVE.value
    )
    db.add(review_log)

    await db.commit()
    return task


@router.post("/{id}/reject", response_model=ReportTaskResponse)
async def reject_task(
    id: int,
    data: TaskReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Reject a task (pending_approval -> rejected). REVIEWER only."""
    # Require comment for rejection
    if not data.comment or not data.comment.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('review.comment_required_for_reject')
        )

    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    if task.status != TaskStatus.PENDING_APPROVAL:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('task.invalid_status_transition')
        )

    # Self-review check
    if task.submitted_by == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('review.self_review_not_allowed')
        )

    # Update status
    old_status = task.status
    task.status = TaskStatus.REJECTED
    task.is_active = False
    task.reviewer_id = current_user.id
    task.review_comment = data.comment
    task.reviewed_at = datetime.utcnow()
    task.updated_by = current_user.id

    # Create review log
    review_log = ReviewLog(
        resource_type=ResourceType.TASK,
        resource_id=task.id,
        action=ReviewAction.REJECT,
        actor_id=current_user.id,
        comment=data.comment,
        old_status=old_status.value,
        new_status=TaskStatus.REJECTED.value
    )
    db.add(review_log)

    await db.commit()
    return task


@router.post("/{id}/request-delete", response_model=ReportTaskResponse)
async def request_delete_task(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Request task deletion (Operator -> PENDING_DELETE status).

    Operators must request deletion approval. Admin users should use the direct DELETE endpoint.
    """
    task = await _get_task_for_response(db, id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    # Admin should use direct delete
    if current_user.has_role(RoleType.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('task.admin_use_direct_delete')
        )

    # Update status to PENDING_DELETE
    old_status = task.status
    task.status = TaskStatus.PENDING_DELETE
    task.submitted_at = datetime.utcnow()
    task.submitted_by = current_user.id
    task.updated_by = current_user.id

    # Create review log
    review_log = ReviewLog(
        resource_type=ResourceType.TASK,
        resource_id=task.id,
        action=ReviewAction.REQUEST_DELETE,
        actor_id=current_user.id,
        old_status=old_status.value if old_status else None,
        new_status=TaskStatus.PENDING_DELETE.value
    )
    db.add(review_log)

    await db.commit()
    return task


@router.post("/{id}/approve-delete", status_code=status.HTTP_204_NO_CONTENT)
async def approve_delete_task(
    id: int,
    data: TaskReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Approve task deletion. REVIEWER/ADMIN only.

    Permanently deletes the task after approval.
    """
    result = await db.execute(select(ReportTask).where(ReportTask.id == id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    if task.status != TaskStatus.PENDING_DELETE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('task.not_pending_delete')
        )

    # Self-review check
    if task.submitted_by == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('review.self_review_not_allowed')
        )

    # Create review log before deletion
    review_log = ReviewLog(
        resource_type=ResourceType.TASK,
        resource_id=task.id,
        action=ReviewAction.APPROVE_DELETE,
        actor_id=current_user.id,
        comment=data.comment if data else None,
        old_status=TaskStatus.PENDING_DELETE.value,
        new_status="deleted"
    )
    db.add(review_log)

    await db.delete(task)
    await db.commit()


@router.post("/{id}/execute")
async def execute_task(
    id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_executor)
):
    """Manually execute a task.

    Requirements:
    - User must have EXECUTOR, OPERATOR, REVIEWER, or ADMIN role
    - Task must be in ACTIVE status
    - Associated script version must be APPROVED (if linked)
    """
    result = await db.execute(
        select(ReportTask)
        .options(
            selectinload(ReportTask.script),
            selectinload(ReportTask.script_version)
        )
        .where(ReportTask.id == id)
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('task.not_found')
        )

    # Validate task status is ACTIVE
    if task.status != TaskStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('task.not_active_for_execution')
        )

    # Validate script version is APPROVED (if linked)
    if task.script_version_id:
        if not task.script_version or task.script_version.status != ScriptVersionStatus.APPROVED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('task.script_not_approved_for_execution')
            )

    # Check for concurrent execution BEFORE creating execution log
    existing_execution = await db.scalar(
        select(ExecutionLog)
        .where(ExecutionLog.task_id == id)
        .where(ExecutionLog.status.in_([ExecutionStatus.PENDING, ExecutionStatus.RUNNING]))
    )
    if existing_execution:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=t('task.execution_already_running')
        )

    # Execute task via job_manager (it will create ExecutionLog internally)
    from app.scheduler.job_manager import job_manager
    background_tasks.add_task(
        job_manager.execute_task,
        task_id=task.id,
        trigger_type="MANUAL",
        user_id=current_user.id
    )

    return {
        "message": t('task.executed'),
        "task_id": task.id
    }


# Schedule endpoints
@router.get("/{id}/schedule", response_model=TaskScheduleResponse)
async def get_task_schedule(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get task schedule configuration."""
    result = await db.execute(
        select(TaskSchedule).where(TaskSchedule.task_id == id)
    )
    schedule = result.scalar_one_or_none()

    if not schedule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('common.not_found')
        )

    return schedule


@router.put("/{id}/schedule", response_model=TaskScheduleResponse)
async def update_task_schedule(
    id: int,
    data: TaskScheduleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Create or update task schedule. OPERATOR/ADMIN only."""
    result = await db.execute(
        select(TaskSchedule).where(TaskSchedule.task_id == id)
    )
    schedule = result.scalar_one_or_none()

    if schedule:
        for field, value in data.model_dump().items():
            setattr(schedule, field, value)
    else:
        schedule = TaskSchedule(task_id=id, **data.model_dump())
        db.add(schedule)

    await db.commit()
    await db.refresh(schedule)

    return schedule


# Email config endpoints
@router.get("/{id}/email-config", response_model=TaskEmailConfigResponse)
async def get_task_email_config(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get task email configuration."""
    result = await db.execute(
        select(TaskEmailConfig)
        .options(
            selectinload(TaskEmailConfig.mail_template),
            selectinload(TaskEmailConfig.mail_sender),
            selectinload(TaskEmailConfig.group_links).selectinload(TaskEmailGroupLink.group),
            selectinload(TaskEmailConfig.recipient_group),
            selectinload(TaskEmailConfig.cc_group),
        )
        .where(TaskEmailConfig.task_id == id)
    )
    config = result.scalar_one_or_none()

    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('common.not_found')
        )

    return config


@router.put("/{id}/email-config", response_model=TaskEmailConfigResponse)
async def update_task_email_config(
    id: int,
    data: TaskEmailConfigCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Create or update task email configuration. OPERATOR/ADMIN only."""
    payload = data.model_dump()
    to_group_ids = payload.pop("to_group_ids", []) or []
    cc_group_ids = payload.pop("cc_group_ids", []) or []
    mail_sender_id = payload.get("mail_sender_id")
    password_override = payload.pop("encrypt_password_override", None)
    if password_override is not None:
        payload["encrypt_password_override"] = _encrypt_optional_secret(password_override)

    # Validate recipient groups
    all_group_ids = set(to_group_ids + cc_group_ids)
    if all_group_ids:
        result = await db.execute(
            select(EmailRecipientGroup).where(EmailRecipientGroup.id.in_(all_group_ids))
        )
        groups = {g.id: g for g in result.scalars().all()}
        missing = all_group_ids - set(groups.keys())
        if missing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("recipient_group.not_found"),
            )
        inactive = [g.name for g in groups.values() if not g.is_active]
        if inactive:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("recipient_group.not_found"),
            )

    # Validate mail sender
    if mail_sender_id:
        sender = await db.scalar(select(MailSender).where(MailSender.id == mail_sender_id))
        if not sender:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=t("mail_sender.not_found")
            )
        if not sender.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("mail_sender.inactive")
            )

    result = await db.execute(
        select(TaskEmailConfig).where(TaskEmailConfig.task_id == id)
    )
    config = result.scalar_one_or_none()

    payload["recipients"] = payload.get("recipients") or ""
    if config:
        for field, value in payload.items():
            setattr(config, field, value)
        config.group_links.clear()
    else:
        config = TaskEmailConfig(task_id=id, **payload)
        db.add(config)
        await db.flush()

    for gid in to_group_ids:
        config.group_links.append(TaskEmailGroupLink(group_id=gid, usage="to"))
    for gid in cc_group_ids:
        config.group_links.append(TaskEmailGroupLink(group_id=gid, usage="cc"))

    await db.commit()
    await db.refresh(config)

    return config
