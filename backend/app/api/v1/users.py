"""User Management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional
import json

from app.api.deps import get_db, require_admin
from app.models.user import User, Role
from app.models.audit import AuditLog
from app.schemas.user_management import (
    UserCreate, UserUpdate, UserResponse, UserListResponse, PasswordReset
)
from app.core.security import hash_password
from app.i18n import t

router = APIRouter(prefix="/users", tags=["User Management"])


def get_client_ip(request: Request) -> str:
    """Extract client IP address from request."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


async def create_audit_log(
    db: AsyncSession,
    user: User,
    action: str,
    resource_type: str,
    resource_id: Optional[int],
    details: dict,
    ip_address: str
):
    """Helper function to create audit log entries."""
    audit_log = AuditLog(
        user_id=user.id,
        username=user.username,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=json.dumps(details, ensure_ascii=False),
        ip_address=ip_address
    )
    db.add(audit_log)


@router.get("", response_model=UserListResponse)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by username, email, or full name"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    role_id: Optional[int] = Query(None, description="Filter by role ID"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List all users with pagination and filtering."""
    # Build query
    query = select(User).options(selectinload(User.roles))

    # Apply filters
    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            (User.username.ilike(search_pattern)) |
            (User.email.ilike(search_pattern)) |
            (User.full_name.ilike(search_pattern))
        )

    if is_active is not None:
        query = query.where(User.is_active == is_active)

    if role_id is not None:
        # Filter by role using join
        query = query.join(User.roles).where(Role.id == role_id)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    result = await db.execute(count_query)
    total = result.scalar_one()

    # Apply pagination
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size).order_by(User.id.desc())

    result = await db.execute(query)
    users = result.scalars().unique().all()

    # Format response
    user_responses = []
    for user in users:
        user_data = UserResponse(
            id=user.id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            is_superuser=user.is_superuser,
            roles=[{"id": role.id, "name": role.name, "description": role.description} for role in user.roles],
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        user_responses.append(user_data)

    return UserListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=user_responses
    )


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_create: UserCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create a new user."""
    # Check if username already exists
    result = await db.execute(select(User).where(User.username == user_create.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.username_exists')
        )

    # Check if email already exists
    result = await db.execute(select(User).where(User.email == user_create.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.email_exists')
        )

    # Validate roles exist
    if user_create.role_ids:
        result = await db.execute(select(Role).where(Role.id.in_(user_create.role_ids)))
        roles = result.scalars().all()
        if len(roles) != len(user_create.role_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('user.invalid_roles')
            )
    else:
        roles = []

    # Create user
    new_user = User(
        username=user_create.username,
        email=user_create.email,
        password_hash=hash_password(user_create.password),
        full_name=user_create.full_name,
        is_active=user_create.is_active,
        is_superuser=False
    )
    new_user.roles = roles

    db.add(new_user)
    await db.flush()

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="create",
        resource_type="user",
        resource_id=new_user.id,
        details={"username": new_user.username, "email": new_user.email},
        ip_address=get_client_ip(request)
    )

    await db.commit()
    await db.refresh(new_user)

    # Load roles for response
    await db.execute(select(User).options(selectinload(User.roles)).where(User.id == new_user.id))

    return UserResponse(
        id=new_user.id,
        username=new_user.username,
        email=new_user.email,
        full_name=new_user.full_name,
        is_active=new_user.is_active,
        is_superuser=new_user.is_superuser,
        roles=[{"id": role.id, "name": role.name, "description": role.description} for role in new_user.roles],
        created_at=new_user.created_at,
        updated_at=new_user.updated_at
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get user by ID."""
    result = await db.execute(
        select(User).options(selectinload(User.roles)).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('user.not_found')
        )

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        roles=[{"id": role.id, "name": role.name, "description": role.description} for role in user.roles],
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update user information."""
    # Get user
    result = await db.execute(
        select(User).options(selectinload(User.roles)).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('user.not_found')
        )

    # Prevent modifying superuser status or disabling own account
    if user.is_superuser and user_id != current_user.id:
        pass  # Admin can modify other superuser accounts

    if user_id == current_user.id and user_update.is_active is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.cannot_disable_self')
        )

    # Check email uniqueness if changed
    if user_update.email and user_update.email != user.email:
        result = await db.execute(select(User).where(User.email == user_update.email))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('user.email_exists')
            )

    # Update fields
    update_data = user_update.model_dump(exclude_unset=True)

    # Handle roles update
    if user_update.role_ids is not None:
        result = await db.execute(select(Role).where(Role.id.in_(user_update.role_ids)))
        roles = result.scalars().all()
        if len(roles) != len(user_update.role_ids):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t('user.invalid_roles')
            )
        user.roles = roles
        del update_data['role_ids']

    # Apply other updates
    for field, value in update_data.items():
        setattr(user, field, value)

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="update",
        resource_type="user",
        resource_id=user.id,
        details={"username": user.username, "changes": update_data},
        ip_address=get_client_ip(request)
    )

    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=user.id,
        username=user.username,
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        roles=[{"id": role.id, "name": role.name, "description": role.description} for role in user.roles],
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Delete a user."""
    # Get user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('user.not_found')
        )

    # Prevent deleting self
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.cannot_delete_self')
        )

    # Prevent deleting superuser
    if user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.cannot_delete_superuser')
        )

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="delete",
        resource_type="user",
        resource_id=user.id,
        details={"username": user.username},
        ip_address=get_client_ip(request)
    )

    await db.delete(user)
    await db.commit()


@router.post("/{user_id}/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(
    user_id: int,
    password_reset: PasswordReset,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Reset user password (admin only)."""
    # Get user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('user.not_found')
        )

    # Update password
    user.password_hash = hash_password(password_reset.new_password)

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="reset_password",
        resource_type="user",
        resource_id=user.id,
        details={"username": user.username},
        ip_address=get_client_ip(request)
    )

    await db.commit()

    return {"message": t('user.password_reset_success')}


@router.post("/{user_id}/enable", status_code=status.HTTP_200_OK)
async def enable_user(
    user_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Enable a user account."""
    # Get user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('user.not_found')
        )

    if user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.already_enabled')
        )

    user.is_active = True

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="enable",
        resource_type="user",
        resource_id=user.id,
        details={"username": user.username},
        ip_address=get_client_ip(request)
    )

    await db.commit()

    return {"message": t('user.enabled_success')}


@router.post("/{user_id}/disable", status_code=status.HTTP_200_OK)
async def disable_user(
    user_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Disable a user account."""
    # Prevent disabling self
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.cannot_disable_self')
        )

    # Get user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('user.not_found')
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.already_disabled')
        )

    # Prevent disabling superuser
    if user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('user.cannot_disable_superuser')
        )

    user.is_active = False

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="disable",
        resource_type="user",
        resource_id=user.id,
        details={"username": user.username},
        ip_address=get_client_ip(request)
    )

    await db.commit()

    return {"message": t('user.disabled_success')}
