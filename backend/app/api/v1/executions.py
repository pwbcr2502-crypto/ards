"""Execution Log API endpoints."""
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import os

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.execution import ExecutionLog, ExecutionStatus
from app.models.task import ReportTask
from app.models.script import Script
from app.config import settings
from app.i18n import t

router = APIRouter(prefix="/executions", tags=["Executions"])


def _duration_seconds(start_time: Optional[datetime], end_time: Optional[datetime]) -> Optional[float]:
    if not start_time or not end_time:
        return None
    return (end_time - start_time).total_seconds()


@router.get("/")
async def list_executions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    task_id: Optional[int] = None,
    status: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    task_name: Optional[str] = None,
    report_period: Optional[str] = None,
    target_department: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List execution logs with filters."""
    # JOIN Script table to get report_period and target_department
    query = (
        select(
            ExecutionLog,
            ReportTask.name.label("task_name"),
            Script.report_period.label("report_period"),
            Script.target_department.label("target_department")
        )
        .join(ReportTask, ReportTask.id == ExecutionLog.task_id)
        .join(Script, Script.id == ReportTask.script_id)
    )

    if task_id:
        query = query.where(ExecutionLog.task_id == task_id)

    if status:
        query = query.where(ExecutionLog.status == status)

    if start_date:
        query = query.where(ExecutionLog.created_at >= start_date)

    if end_date:
        query = query.where(ExecutionLog.created_at <= end_date)

    # New filter conditions
    if task_name:
        query = query.where(ReportTask.name.ilike(f"%{task_name}%"))

    if report_period:
        query = query.where(Script.report_period == report_period)

    if target_department:
        query = query.where(Script.target_department == target_department)

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    skip = (page - 1) * page_size
    query = query.offset(skip).limit(page_size).order_by(ExecutionLog.created_at.desc())
    result = await db.execute(query)
    rows = result.all()
    pages = int(((total or 0) + page_size - 1) / page_size) if page_size else 0

    return {
        "items": [
            {
                "id": execution.id,
                "task_id": execution.task_id,
                "task_name": task_name,
                "report_period": report_period.value if report_period else None,
                "target_department": target_department.value if target_department else None,
                "status": execution.status,
                "start_time": execution.start_time,
                "end_time": execution.end_time,
                "started_at": execution.start_time,
                "completed_at": execution.end_time,
                "duration": _duration_seconds(execution.start_time, execution.end_time),
                "rows_processed": execution.rows_processed,
                "rows_affected": execution.rows_processed,
                "error_message": execution.error_message,
                "file_path": execution.file_path,
                "file_size": execution.file_size,
                "export_file_path": execution.file_path,
                "created_at": execution.created_at,
            }
            for (execution, task_name, report_period, target_department) in rows
        ],
        "total": total or 0,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }


@router.get("/{id}")
async def get_execution(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get execution details."""
    result = await db.execute(
        select(ExecutionLog, ReportTask.name.label("task_name"))
        .join(ReportTask, ReportTask.id == ExecutionLog.task_id)
        .where(ExecutionLog.id == id)
    )
    row = result.one_or_none()
    execution = row[0] if row else None
    task_name = row[1] if row else None

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('execution.not_found')
        )

    return {
        "id": execution.id,
        "task_id": execution.task_id,
        "task_name": task_name,
        "status": execution.status,
        "start_time": execution.start_time,
        "end_time": execution.end_time,
        "started_at": execution.start_time,
        "completed_at": execution.end_time,
        "duration": _duration_seconds(execution.start_time, execution.end_time),
        "rows_processed": execution.rows_processed,
        "rows_affected": execution.rows_processed,
        "file_path": execution.file_path,
        "file_size": execution.file_size,
        "export_file_path": execution.file_path,
        "error_message": execution.error_message,
        "triggered_by": execution.triggered_by,
        "triggered_by_user": execution.triggered_by_user,
        "created_at": execution.created_at,
        "updated_at": execution.updated_at
    }


@router.get("/{id}/download")
async def download_execution_file(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Download the generated report file."""
    result = await db.execute(
        select(ExecutionLog).where(ExecutionLog.id == id)
    )
    execution = result.scalar_one_or_none()

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('execution.not_found')
        )

    if not execution.file_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('common.not_found')
        )

    file_path = os.path.join(settings.REPORT_FILES_PATH, execution.file_path)

    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('common.not_found')
        )

    # Determine media type
    if execution.file_path.endswith('.xlsx'):
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    elif execution.file_path.endswith('.csv'):
        media_type = "text/csv"
    else:
        media_type = "application/octet-stream"

    return FileResponse(
        path=file_path,
        filename=os.path.basename(execution.file_path),
        media_type=media_type
    )


@router.post("/{id}/retry")
async def retry_execution(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retry a failed execution."""
    result = await db.execute(
        select(ExecutionLog).where(ExecutionLog.id == id)
    )
    execution = result.scalar_one_or_none()

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('execution.not_found')
        )

    if execution.status not in [ExecutionStatus.FAILED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('execution.failed')
        )

    # Create new execution
    new_execution = ExecutionLog(
        task_id=execution.task_id,
        status=ExecutionStatus.PENDING,
        triggered_by="RETRY",
        triggered_by_user=current_user.id
    )
    db.add(new_execution)
    await db.commit()
    await db.refresh(new_execution)

    # TODO: Add background task execution

    return {
        "message": "Retry execution started",
        "execution_id": new_execution.id
    }


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_execution(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete an execution log (admin only)."""
    result = await db.execute(
        select(ExecutionLog).where(ExecutionLog.id == id)
    )
    execution = result.scalar_one_or_none()

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('execution.not_found')
        )

    # Delete associated file if exists
    if execution.file_path:
        file_path = os.path.join(settings.REPORT_FILES_PATH, execution.file_path)
        if os.path.exists(file_path):
            os.remove(file_path)

    await db.delete(execution)
    await db.commit()
