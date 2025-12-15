"""SQL Script API endpoints."""
import time
from typing import Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload, joinedload

from app.api.deps import get_db, get_current_user, require_operator, require_reviewer
from app.models.user import User
from app.models.script import Script, ScriptVersion, ReportPeriod, TargetDepartment, ScriptVersionStatus
from app.models.datasource import DataSource
from app.models.task import ReportTask
from app.models.review_log import ReviewLog, ReviewAction, ResourceType
from app.schemas.script import (
    ScriptCreate, ScriptUpdate, ScriptResponse, ScriptVersionResponse,
    ScriptTestRequest, ScriptTestResponse,
    ScriptVersionSubmitRequest, ScriptVersionReviewRequest, ScriptVersionStatusResponse
)
from app.core.sql_validator import validate_sql, inject_limit, validate_sql_syntax
from app.core.security import decrypt_password
from app.core.parameter_resolver import resolve_parameters
from app.core.exceptions import DatabaseConnectionError, QueryExecutionError
from app.executor.database_executor import DatabaseExecutor
from app.i18n import t

router = APIRouter(prefix="/scripts", tags=["SQL Scripts"])


@router.get("/")
async def list_scripts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    report_period: Optional[ReportPeriod] = None,
    target_department: Optional[TargetDepartment] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all scripts with pagination and filtering."""
    query = select(Script)

    if is_active is not None:
        query = query.where(Script.is_active == is_active)

    if search:
        query = query.where(Script.name.ilike(f"%{search}%"))

    if report_period is not None:
        query = query.where(Script.report_period == report_period)

    if target_department is not None:
        query = query.where(Script.target_department == target_department)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    skip = (page - 1) * page_size
    query = query.options(
        selectinload(Script.versions),
        joinedload(Script.datasource)
    ).offset(skip).limit(page_size).order_by(Script.created_at.desc())
    result = await db.execute(query)
    items = result.unique().scalars().all()

    # Query task counts for all scripts in one query
    script_ids = [item.id for item in items]
    task_count_query = (
        select(ReportTask.script_id, func.count(ReportTask.id).label('count'))
        .where(ReportTask.script_id.in_(script_ids))
        .group_by(ReportTask.script_id)
    )
    task_count_result = await db.execute(task_count_query)
    task_counts = {row.script_id: row.count for row in task_count_result}

    # Build response with datasource_name and task_count
    items_response = []
    for item in items:
        item_dict = ScriptResponse.model_validate(item).model_dump()
        item_dict['datasource_name'] = item.datasource.name if item.datasource else None
        item_dict['task_count'] = task_counts.get(item.id, 0)
        items_response.append(item_dict)

    return {
        "items": items_response,
        "total": total or 0,
        "page": page,
        "page_size": page_size
    }


@router.post("/test", response_model=ScriptTestResponse)
async def test_script_execution(
    data: ScriptTestRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Test SQL script execution and return preview results (max 100 rows)."""
    start_time = time.time()

    try:
        # 1. Validate SQL security
        is_valid, error = validate_sql(data.sql_content)
        if not is_valid:
            return ScriptTestResponse(
                success=False,
                error=f"{t('script.invalid_sql')}: {error}"
            )

        # 2. Fetch datasource
        result = await db.execute(
            select(DataSource).where(DataSource.id == data.datasource_id)
        )
        datasource = result.scalar_one_or_none()

        if not datasource:
            return ScriptTestResponse(
                success=False,
                error=t('datasource.not_found')
            )

        # 3. Validate SQL syntax using sqlglot (offline, dialect-aware)
        db_type = datasource.type.value.lower()
        syntax_valid, syntax_error, error_details = validate_sql_syntax(data.sql_content, db_type)
        if not syntax_valid:
            error_msg = t('script.syntax_error', error=syntax_error)
            if error_details and error_details.get('line'):
                error_msg = t('script.syntax_error_at_line', line=error_details['line'], error=syntax_error)
            return ScriptTestResponse(
                success=False,
                error=error_msg
            )

        # 4. Decrypt password
        decrypted_password = decrypt_password(datasource.password_encrypted)

        # 4. Resolve parameters (${today}, ${yesterday}, etc.)
        resolved_sql = resolve_parameters(data.sql_content, data.parameters or {})

        # 5. Inject LIMIT 100
        db_type = datasource.type.value.lower()
        limited_sql = inject_limit(resolved_sql, max_rows=100, db_type=db_type)

        # 6. Execute query using DatabaseExecutor
        executor = DatabaseExecutor(
            db_type=datasource.type,
            host=datasource.host,
            port=datasource.port,
            database=datasource.database,
            username=datasource.username,
            password=decrypted_password,
            timeout=60  # 60 seconds timeout
        )

        # Collect results
        all_rows = []
        columns = []
        total_rows = 0

        async for chunk in executor.execute_query_stream(limited_sql, chunk_size=100):
            if not columns and chunk:
                # Get column names from first chunk
                columns = list(chunk[0].keys())

            all_rows.extend(chunk)
            total_rows += len(chunk)

            # Safety check: limit to 100 rows max
            if total_rows >= 100:
                all_rows = all_rows[:100]
                break

        # 7. Calculate execution time
        execution_time_ms = (time.time() - start_time) * 1000

        # 8. Prepare warning if results were limited
        warning = None
        if total_rows >= 100:
            warning = t('script.test_results_limited', limit=100)

        return ScriptTestResponse(
            success=True,
            columns=columns,
            rows=all_rows,
            row_count=len(all_rows),
            execution_time_ms=round(execution_time_ms, 2),
            warning=warning
        )

    except DatabaseConnectionError as e:
        execution_time_ms = (time.time() - start_time) * 1000
        return ScriptTestResponse(
            success=False,
            execution_time_ms=round(execution_time_ms, 2),
            error=t('database.connection_failed', error=str(e))
        )

    except QueryExecutionError as e:
        execution_time_ms = (time.time() - start_time) * 1000
        return ScriptTestResponse(
            success=False,
            execution_time_ms=round(execution_time_ms, 2),
            error=t('script.test_failed', error=str(e))
        )

    except Exception as e:
        execution_time_ms = (time.time() - start_time) * 1000
        return ScriptTestResponse(
            success=False,
            execution_time_ms=round(execution_time_ms, 2),
            error=t('script.test_failed', error=str(e))
        )


@router.get("/{id}", response_model=ScriptResponse)
async def get_script(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get script by ID with current version."""
    result = await db.execute(
        select(Script)
        .options(joinedload(Script.datasource), selectinload(Script.versions))
        .where(Script.id == id)
    )
    script = result.scalar_one_or_none()

    if not script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('script.not_found')
        )

    return script


@router.get("/{id}/versions")
async def list_script_versions(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all versions of a script."""
    result = await db.execute(
        select(ScriptVersion)
        .where(ScriptVersion.script_id == id)
        .order_by(ScriptVersion.version.desc())
    )
    versions = result.scalars().all()

    return {
        "items": [ScriptVersionResponse.model_validate(v) for v in versions]
    }


@router.post("/", response_model=ScriptResponse, status_code=status.HTTP_201_CREATED)
async def create_script(
    data: ScriptCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Create a new script. OPERATOR/ADMIN only."""
    # Validate SQL
    is_valid, error = validate_sql(data.sql_content)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('script.invalid_sql')
        )

    # Create script
    script = Script(
        name=data.name,
        description=data.description,
        datasource_id=data.datasource_id,
        report_period=data.report_period,
        target_department=data.target_department,
        current_version=1,
        is_active=True,
        created_by=current_user.id,
        updated_by=current_user.id
    )
    db.add(script)
    await db.flush()

    # Create first version
    version = ScriptVersion(
        script_id=script.id,
        version=1,
        sql_content=data.sql_content,
        change_description=data.change_description or "Initial version",
        created_by=current_user.id
    )
    db.add(version)

    await db.commit()

    # Re-fetch with relationships loaded to avoid DetachedInstanceError
    result = await db.execute(
        select(Script)
        .options(selectinload(Script.versions), selectinload(Script.datasource))
        .where(Script.id == script.id)
    )
    return result.scalar_one()


@router.put("/{id}", response_model=ScriptResponse)
async def update_script(
    id: int,
    data: ScriptUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Update script (creates new version if SQL changed). OPERATOR/ADMIN only."""
    result = await db.execute(
        select(Script)
        .options(selectinload(Script.versions), selectinload(Script.datasource))
        .where(Script.id == id)
    )
    script = result.scalar_one_or_none()

    if not script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('script.not_found')
        )

    # Update basic fields
    if data.name is not None:
        script.name = data.name
    if data.description is not None:
        script.description = data.description
    if data.datasource_id is not None:
        script.datasource_id = data.datasource_id
    if data.report_period is not None:
        script.report_period = data.report_period
    if data.target_department is not None:
        script.target_department = data.target_department
    if data.is_active is not None:
        script.is_active = data.is_active

    try:
        # Create new version if SQL changed
        if data.sql_content is not None:
            is_valid, error = validate_sql(data.sql_content)
            if not is_valid:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid SQL: {error}"
                )

            new_version = script.current_version + 1
            version = ScriptVersion(
                script_id=script.id,
                version=new_version,
                sql_content=data.sql_content,
                change_description=data.change_description or f"Version {new_version}",
                created_by=current_user.id
            )
            db.add(version)
            script.current_version = new_version

        script.updated_by = current_user.id
        await db.commit()

        # Re-fetch with relationships loaded to ensure proper serialization
        result = await db.execute(
            select(Script)
            .options(selectinload(Script.versions), selectinload(Script.datasource))
            .where(Script.id == id)
        )
        return result.scalar_one()

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        import traceback
        print(f"Error updating script: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating script: {str(e)}"
        )


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_script(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Delete a script and all versions. OPERATOR/ADMIN only."""
    result = await db.execute(select(Script).where(Script.id == id))
    script = result.scalar_one_or_none()

    if not script:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('script.not_found')
        )

    await db.delete(script)
    await db.commit()


@router.post("/{id}/validate")
async def validate_script_sql(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Validate SQL syntax of current version."""
    result = await db.execute(
        select(ScriptVersion)
        .join(Script)
        .where(Script.id == id)
        .where(ScriptVersion.version == Script.current_version)
    )
    version = result.scalar_one_or_none()

    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('script.not_found')
        )

    is_valid, error = validate_sql(version.sql_content)

    return {
        "valid": is_valid,
        "error": error if not is_valid else None
    }


# Approval workflow endpoints
@router.post("/{script_id}/versions/{version_id}/submit", response_model=ScriptVersionStatusResponse)
async def submit_script_version_for_review(
    script_id: int,
    version_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """Submit a script version for review (OPERATOR only)."""
    # Fetch the script version
    result = await db.execute(
        select(ScriptVersion)
        .where(ScriptVersion.id == version_id)
        .where(ScriptVersion.script_id == script_id)
    )
    version = result.scalar_one_or_none()

    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('script.version_not_found')
        )

    # Check current status
    if version.status not in [ScriptVersionStatus.DRAFT, ScriptVersionStatus.REJECTED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('script.invalid_status_for_submit')
        )

    # Update status
    old_status = version.status
    version.status = ScriptVersionStatus.PENDING_REVIEW
    version.submitted_at = datetime.utcnow()
    version.submitted_by = current_user.id

    # Create review log
    review_log = ReviewLog(
        resource_type=ResourceType.SCRIPT_VERSION,
        resource_id=version.id,
        action=ReviewAction.SUBMIT,
        actor_id=current_user.id,
        old_status=old_status.value,
        new_status=ScriptVersionStatus.PENDING_REVIEW.value
    )
    db.add(review_log)

    await db.commit()
    await db.refresh(version)

    return version


@router.post("/{script_id}/versions/{version_id}/approve", response_model=ScriptVersionStatusResponse)
async def approve_script_version(
    script_id: int,
    version_id: int,
    data: ScriptVersionReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Approve a script version (REVIEWER only)."""
    # Fetch the script version
    result = await db.execute(
        select(ScriptVersion)
        .where(ScriptVersion.id == version_id)
        .where(ScriptVersion.script_id == script_id)
    )
    version = result.scalar_one_or_none()

    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('script.version_not_found')
        )

    # Check current status
    if version.status != ScriptVersionStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('script.invalid_status_for_review')
        )

    # Self-review check
    if version.submitted_by == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('review.self_review_not_allowed')
        )

    # Update status
    old_status = version.status
    version.status = ScriptVersionStatus.APPROVED
    version.reviewer_id = current_user.id
    version.review_comment = data.comment
    version.reviewed_at = datetime.utcnow()

    # Create review log
    review_log = ReviewLog(
        resource_type=ResourceType.SCRIPT_VERSION,
        resource_id=version.id,
        action=ReviewAction.APPROVE,
        actor_id=current_user.id,
        comment=data.comment,
        old_status=old_status.value,
        new_status=ScriptVersionStatus.APPROVED.value
    )
    db.add(review_log)

    await db.commit()
    await db.refresh(version)

    return version


@router.post("/{script_id}/versions/{version_id}/reject", response_model=ScriptVersionStatusResponse)
async def reject_script_version(
    script_id: int,
    version_id: int,
    data: ScriptVersionReviewRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_reviewer)
):
    """Reject a script version (REVIEWER only)."""
    # Require comment for rejection
    if not data.comment or not data.comment.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('review.comment_required_for_reject')
        )

    # Fetch the script version
    result = await db.execute(
        select(ScriptVersion)
        .where(ScriptVersion.id == version_id)
        .where(ScriptVersion.script_id == script_id)
    )
    version = result.scalar_one_or_none()

    if not version:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('script.version_not_found')
        )

    # Check current status
    if version.status != ScriptVersionStatus.PENDING_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('script.invalid_status_for_review')
        )

    # Self-review check
    if version.submitted_by == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('review.self_review_not_allowed')
        )

    # Update status
    old_status = version.status
    version.status = ScriptVersionStatus.REJECTED
    version.reviewer_id = current_user.id
    version.review_comment = data.comment
    version.reviewed_at = datetime.utcnow()

    # Create review log
    review_log = ReviewLog(
        resource_type=ResourceType.SCRIPT_VERSION,
        resource_id=version.id,
        action=ReviewAction.REJECT,
        actor_id=current_user.id,
        comment=data.comment,
        old_status=old_status.value,
        new_status=ScriptVersionStatus.REJECTED.value
    )
    db.add(review_log)

    await db.commit()
    await db.refresh(version)

    return version


@router.get("/pending-review")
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
    query = query.options(selectinload(ScriptVersion.script)).offset(skip).limit(page_size).order_by(ScriptVersion.submitted_at.desc())
    result = await db.execute(query)
    items = result.scalars().all()

    return {
        "items": [ScriptVersionResponse.model_validate(item) for item in items],
        "total": total,
        "page": page,
        "page_size": page_size
    }
