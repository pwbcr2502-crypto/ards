"""Role Management API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List
import json

from app.api.deps import get_db, require_admin
from app.models.user import User, Role
from app.models.role_menu import RoleMenu
from app.models.audit import AuditLog
from app.schemas.user_management import RoleResponse, RoleUpdate, RoleMenuUpdate
from app.i18n import t

router = APIRouter(prefix="/roles", tags=["Role Management"])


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
    resource_id: int,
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


@router.get("", response_model=List[RoleResponse])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """List all roles with their menu permissions and user counts."""
    # Get all roles with their menus
    result = await db.execute(
        select(Role).options(selectinload(Role.menus)).order_by(Role.id)
    )
    roles = result.scalars().unique().all()

    # Get user counts for each role
    role_responses = []
    for role in roles:
        # Count users with this role
        count_result = await db.execute(
            select(func.count(User.id))
            .select_from(User)
            .join(User.roles)
            .where(Role.id == role.id)
        )
        user_count = count_result.scalar_one()

        role_response = RoleResponse(
            id=role.id,
            name=role.name,
            description=role.description,
            menus=[menu.menu_code for menu in role.menus],
            user_count=user_count,
            created_at=role.created_at,
            updated_at=role.updated_at
        )
        role_responses.append(role_response)

    return role_responses


@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get role by ID with menu permissions."""
    result = await db.execute(
        select(Role).options(selectinload(Role.menus)).where(Role.id == role_id)
    )
    role = result.scalar_one_or_none()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('role.not_found')
        )

    # Count users with this role
    count_result = await db.execute(
        select(func.count(User.id))
        .select_from(User)
        .join(User.roles)
        .where(Role.id == role.id)
    )
    user_count = count_result.scalar_one()

    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        menus=[menu.menu_code for menu in role.menus],
        user_count=user_count,
        created_at=role.created_at,
        updated_at=role.updated_at
    )


@router.put("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: int,
    role_update: RoleUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update role description (name cannot be changed)."""
    # Get role
    result = await db.execute(
        select(Role).options(selectinload(Role.menus)).where(Role.id == role_id)
    )
    role = result.scalar_one_or_none()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('role.not_found')
        )

    # Update description
    if role_update.description is not None:
        role.description = role_update.description

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="update",
        resource_type="role",
        resource_id=role.id,
        details={"role_name": role.name, "description": role.description},
        ip_address=get_client_ip(request)
    )

    await db.commit()
    await db.refresh(role)

    # Count users
    count_result = await db.execute(
        select(func.count(User.id))
        .select_from(User)
        .join(User.roles)
        .where(Role.id == role.id)
    )
    user_count = count_result.scalar_one()

    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        menus=[menu.menu_code for menu in role.menus],
        user_count=user_count,
        created_at=role.created_at,
        updated_at=role.updated_at
    )


@router.put("/{role_id}/menus", response_model=RoleResponse)
async def update_role_menus(
    role_id: int,
    menu_update: RoleMenuUpdate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update menu permissions for a role."""
    # Get role
    result = await db.execute(
        select(Role).options(selectinload(Role.menus)).where(Role.id == role_id)
    )
    role = result.scalar_one_or_none()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('role.not_found')
        )

    # Delete existing menu permissions
    await db.execute(
        select(RoleMenu).where(RoleMenu.role_id == role_id)
    )
    for menu in role.menus:
        await db.delete(menu)

    # Add new menu permissions
    for menu_code in menu_update.menu_codes:
        role_menu = RoleMenu(role_id=role_id, menu_code=menu_code)
        db.add(role_menu)

    # Create audit log
    await create_audit_log(
        db=db,
        user=current_user,
        action="update_menus",
        resource_type="role",
        resource_id=role.id,
        details={"role_name": role.name, "menu_codes": menu_update.menu_codes},
        ip_address=get_client_ip(request)
    )

    await db.commit()
    await db.refresh(role)

    # Reload menus
    result = await db.execute(
        select(Role).options(selectinload(Role.menus)).where(Role.id == role_id)
    )
    role = result.scalar_one()

    # Count users
    count_result = await db.execute(
        select(func.count(User.id))
        .select_from(User)
        .join(User.roles)
        .where(Role.id == role.id)
    )
    user_count = count_result.scalar_one()

    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        menus=[menu.menu_code for menu in role.menus],
        user_count=user_count,
        created_at=role.created_at,
        updated_at=role.updated_at
    )
