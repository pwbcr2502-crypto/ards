"""Email recipients API endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_

from app.api.deps import get_db, get_current_user, require_operator
from app.models.user import User
from app.models.recipient import EmailRecipient
from app.schemas.recipient import (
    EmailRecipientCreate,
    EmailRecipientUpdate,
    EmailRecipientResponse,
    EmailRecipientListResponse
)
from app.i18n import t

router = APIRouter(prefix="/recipients", tags=["Email Recipients"])


@router.get("/", response_model=EmailRecipientListResponse)
async def list_recipients(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    department: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all email recipients with pagination and filters.

    Args:
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        status: Filter by status (active/inactive)
        department: Filter by department name
        search: Search by name or email
        db: Database session
        current_user: Current authenticated user

    Returns:
        Paginated list of email recipients
    """
    query = select(EmailRecipient)

    # Filter by status
    if status is not None:
        is_active = status.lower() == "active"
        query = query.where(EmailRecipient.is_active == is_active)

    # Filter by department
    if department:
        query = query.where(EmailRecipient.department == department)

    # Search by name or email
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            or_(
                EmailRecipient.name.ilike(search_pattern),
                EmailRecipient.email.ilike(search_pattern)
            )
        )

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(EmailRecipient.created_at.desc())
    result = await db.execute(query)
    items = result.scalars().all()

    return EmailRecipientListResponse(
        items=[EmailRecipientResponse.model_validate(item) for item in items],
        total=total or 0,
        skip=skip,
        limit=limit
    )


@router.get("/{id}", response_model=EmailRecipientResponse)
async def get_recipient(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific email recipient by ID.

    Args:
        id: Recipient ID
        db: Database session
        current_user: Current authenticated user

    Returns:
        Email recipient details

    Raises:
        HTTPException: If recipient not found
    """
    result = await db.execute(select(EmailRecipient).where(EmailRecipient.id == id))
    recipient = result.scalar_one_or_none()

    if not recipient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient.not_found')
        )

    return recipient


@router.post("/", response_model=EmailRecipientResponse, status_code=status.HTTP_201_CREATED)
async def create_recipient(
    data: EmailRecipientCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Create a new email recipient.

    Args:
        data: Recipient creation data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Created email recipient

    Raises:
        HTTPException: If email already exists
    """
    # Check email uniqueness
    result = await db.execute(
        select(EmailRecipient).where(EmailRecipient.email == data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('recipient.email_exists')
        )

    recipient = EmailRecipient(
        name=data.name,
        department=data.department,
        email=data.email,
        is_active=data.is_active,
        created_by=current_user.id,
        updated_by=current_user.id
    )

    db.add(recipient)
    await db.commit()
    await db.refresh(recipient)

    return recipient


@router.put("/{id}", response_model=EmailRecipientResponse)
async def update_recipient(
    id: int,
    data: EmailRecipientUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Update an email recipient.

    Args:
        id: Recipient ID
        data: Recipient update data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Updated email recipient

    Raises:
        HTTPException: If recipient not found or email already exists
    """
    result = await db.execute(select(EmailRecipient).where(EmailRecipient.id == id))
    recipient = result.scalar_one_or_none()

    if not recipient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient.not_found')
        )

    # Check email uniqueness if email is being updated
    if data.email and data.email != recipient.email:
        result = await db.execute(
            select(EmailRecipient).where(EmailRecipient.email == data.email)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('recipient.email_exists')
            )

    # Update fields
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(recipient, field, value)

    recipient.updated_by = current_user.id
    await db.commit()
    await db.refresh(recipient)

    return recipient


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipient(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Delete an email recipient.

    Args:
        id: Recipient ID
        db: Database session
        current_user: Current authenticated user

    Raises:
        HTTPException: If recipient not found
    """
    result = await db.execute(select(EmailRecipient).where(EmailRecipient.id == id))
    recipient = result.scalar_one_or_none()

    if not recipient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient.not_found')
        )

    await db.delete(recipient)
    await db.commit()


@router.get("/departments/list")
async def list_departments(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a list of all unique departments.

    Args:
        db: Database session
        current_user: Current authenticated user

    Returns:
        List of department names
    """
    query = select(EmailRecipient.department).distinct().where(
        EmailRecipient.department.isnot(None),
        EmailRecipient.is_active == True
    ).order_by(EmailRecipient.department)

    result = await db.execute(query)
    departments = result.scalars().all()

    return {
        "departments": [dept for dept in departments if dept]
    }
