"""Email recipient groups API endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.api.deps import get_db, get_current_user, require_operator
from app.models.user import User
from app.models.recipient import EmailRecipientGroup, EmailRecipient
from app.schemas.recipient import (
    EmailRecipientGroupCreate,
    EmailRecipientGroupUpdate,
    EmailRecipientGroupResponse,
    EmailRecipientGroupListResponse,
    GroupMemberAdd,
    GroupMemberRemove,
    GroupMemberResponse
)
from app.i18n import t

router = APIRouter(prefix="/recipient-groups", tags=["Email Recipient Groups"])


@router.get("/", response_model=EmailRecipientGroupListResponse)
async def list_recipient_groups(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    search: Optional[str] = None,
    usage: Optional[str] = Query(
        default=None,
        description="Filter by default usage: to/cc/both. 'to' returns both To and Both groups; 'cc' returns Cc and Both."
    ),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all email recipient groups with pagination and filters.

    Args:
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        status: Filter by status (active/inactive)
        search: Search by group name
        db: Database session
        current_user: Current authenticated user

    Returns:
        Paginated list of email recipient groups
    """
    query = select(EmailRecipientGroup).options(selectinload(EmailRecipientGroup.recipients))

    if usage:
        allowed_usage = {"to", "cc", "both"}
        if usage not in allowed_usage:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('validation.field_invalid', field="usage")
            )
        if usage == "to":
            query = query.where(EmailRecipientGroup.default_usage.in_(["to", "both"]))
        elif usage == "cc":
            query = query.where(EmailRecipientGroup.default_usage.in_(["cc", "both"]))
        else:
            query = query.where(EmailRecipientGroup.default_usage == "both")

    # Filter by status
    if status is not None:
        is_active = status.lower() == "active"
        query = query.where(EmailRecipientGroup.is_active == is_active)

    # Search by name
    if search:
        query = query.where(EmailRecipientGroup.name.ilike(f"%{search}%"))

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Get paginated results
    query = query.offset(skip).limit(limit).order_by(EmailRecipientGroup.created_at.desc())
    result = await db.execute(query)
    items = result.scalars().all()

    return EmailRecipientGroupListResponse(
        items=[EmailRecipientGroupResponse.model_validate(item) for item in items],
        total=total or 0,
        skip=skip,
        limit=limit
    )


@router.get("/{id}", response_model=EmailRecipientGroupResponse)
async def get_recipient_group(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific email recipient group by ID.

    Args:
        id: Group ID
        db: Database session
        current_user: Current authenticated user

    Returns:
        Email recipient group details with members

    Raises:
        HTTPException: If group not found
    """
    result = await db.execute(
        select(EmailRecipientGroup)
        .options(selectinload(EmailRecipientGroup.recipients))
        .where(EmailRecipientGroup.id == id)
    )
    group = result.scalar_one_or_none()

    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient_group.not_found')
        )

    return group


@router.post("/", response_model=EmailRecipientGroupResponse, status_code=status.HTTP_201_CREATED)
async def create_recipient_group(
    data: EmailRecipientGroupCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Create a new email recipient group.

    Args:
        data: Group creation data (including optional recipient_ids)
        db: Database session
        current_user: Current authenticated user

    Returns:
        Created email recipient group

    Raises:
        HTTPException: If group name already exists or recipient IDs invalid
    """
    # Check name uniqueness
    result = await db.execute(
        select(EmailRecipientGroup).where(EmailRecipientGroup.name == data.name)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('recipient_group.name_exists')
        )

    # Fetch recipients first if provided (before creating group to avoid lazy-load issues)
    recipients_to_add = []
    if data.recipient_ids:
        result = await db.execute(
            select(EmailRecipient).where(EmailRecipient.id.in_(data.recipient_ids))
        )
        recipients_to_add = list(result.scalars().all())

        if len(recipients_to_add) != len(data.recipient_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('common.not_found')
            )

    # Create group with recipients initialized directly to avoid async lazy-load
    group = EmailRecipientGroup(
        name=data.name,
        description=data.description,
        default_usage=data.default_usage,
        is_active=data.is_active,
        created_by=current_user.id,
        updated_by=current_user.id,
        recipients=recipients_to_add
    )

    db.add(group)
    await db.commit()
    await db.refresh(group, attribute_names=["recipients"])

    return group


@router.put("/{id}", response_model=EmailRecipientGroupResponse)
async def update_recipient_group(
    id: int,
    data: EmailRecipientGroupUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Update an email recipient group.

    Args:
        id: Group ID
        data: Group update data
        db: Database session
        current_user: Current authenticated user

    Returns:
        Updated email recipient group

    Raises:
        HTTPException: If group not found or name already exists
    """
    result = await db.execute(
        select(EmailRecipientGroup)
        .options(selectinload(EmailRecipientGroup.recipients))
        .where(EmailRecipientGroup.id == id)
    )
    group = result.scalar_one_or_none()

    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient_group.not_found')
        )

    # Check name uniqueness if name is being updated
    if data.name and data.name != group.name:
        result = await db.execute(
            select(EmailRecipientGroup).where(EmailRecipientGroup.name == data.name)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('recipient_group.name_exists')
            )

    # Update fields
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(group, field, value)

    group.updated_by = current_user.id
    await db.commit()
    await db.refresh(group)

    return group


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_recipient_group(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Delete an email recipient group.

    Args:
        id: Group ID
        db: Database session
        current_user: Current authenticated user

    Raises:
        HTTPException: If group not found
    """
    result = await db.execute(
        select(EmailRecipientGroup).where(EmailRecipientGroup.id == id)
    )
    group = result.scalar_one_or_none()

    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient_group.not_found')
        )

    await db.delete(group)
    await db.commit()


@router.post("/{id}/members", response_model=GroupMemberResponse)
async def add_group_members(
    id: int,
    data: GroupMemberAdd,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Add members to an email recipient group.

    Args:
        id: Group ID
        data: List of recipient IDs to add
        db: Database session
        current_user: Current authenticated user

    Returns:
        Operation result with member count

    Raises:
        HTTPException: If group not found or recipient IDs invalid
    """
    # Get group
    result = await db.execute(
        select(EmailRecipientGroup)
        .options(selectinload(EmailRecipientGroup.recipients))
        .where(EmailRecipientGroup.id == id)
    )
    group = result.scalar_one_or_none()

    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient_group.not_found')
        )

    # Get recipients to add
    result = await db.execute(
        select(EmailRecipient).where(EmailRecipient.id.in_(data.recipient_ids))
    )
    recipients = result.scalars().all()

    if len(recipients) != len(data.recipient_ids):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('recipient_group.invalid_recipients')
        )

    # Get existing member IDs
    existing_ids = {r.id for r in group.recipients}

    # Add only new members
    added_count = 0
    for recipient in recipients:
        if recipient.id not in existing_ids:
            group.recipients.append(recipient)
            added_count += 1

    group.updated_by = current_user.id
    await db.commit()
    await db.refresh(group, attribute_names=["recipients"])

    return GroupMemberResponse(
        group_id=group.id,
        added_count=added_count,
        current_member_count=len(group.recipients),
        message=f"Successfully added {added_count} member(s) to the group"
    )


@router.delete("/{id}/members", response_model=GroupMemberResponse)
async def remove_group_members(
    id: int,
    data: GroupMemberRemove,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator)
):
    """
    Remove members from an email recipient group.

    Args:
        id: Group ID
        data: List of recipient IDs to remove
        db: Database session
        current_user: Current authenticated user

    Returns:
        Operation result with member count

    Raises:
        HTTPException: If group not found
    """
    # Get group
    result = await db.execute(
        select(EmailRecipientGroup)
        .options(selectinload(EmailRecipientGroup.recipients))
        .where(EmailRecipientGroup.id == id)
    )
    group = result.scalar_one_or_none()

    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('recipient_group.not_found')
        )

    # Remove members
    removed_count = 0
    for recipient in list(group.recipients):
        if recipient.id in data.recipient_ids:
            group.recipients.remove(recipient)
            removed_count += 1

    group.updated_by = current_user.id
    await db.commit()
    await db.refresh(group, attribute_names=["recipients"])

    return GroupMemberResponse(
        group_id=group.id,
        removed_count=removed_count,
        current_member_count=len(group.recipients),
        message=f"Successfully removed {removed_count} member(s) from the group"
    )
