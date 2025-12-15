"""API dependencies for authentication and database sessions."""
from typing import AsyncGenerator, Optional, List
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import AsyncSessionLocal
from app.core.security import verify_token
from app.core.exceptions import AuthenticationError
from app.models.user import User, RoleType
from app.i18n import t

security = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Database session dependency."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get current authenticated user."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=t('auth.unauthorized'),
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        token = credentials.credentials
        payload = verify_token(token)
        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=t('auth.token_invalid')
            )

        result = await db.execute(
            select(User)
            .options(selectinload(User.roles))
            .where(User.id == int(user_id))
        )
        user = result.scalar_one_or_none()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=t('user.not_found')
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=t('auth.user_inactive')
            )

        return user

    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('auth.user_inactive')
        )
    return current_user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require admin privileges."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('common.permission_denied')
        )
    return current_user


async def require_role(
    required_roles: List[RoleType],
    current_user: User = Depends(get_current_user)
) -> User:
    """Check if user has any of the required roles."""
    # Check if user has any of the required roles
    has_required_role = any(current_user.has_role(role) for role in required_roles)

    if not has_required_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('common.permission_denied')
        )

    return current_user


def require_operator(current_user: User = Depends(get_current_user)) -> User:
    """Require operator, reviewer, or admin role."""
    required_roles = [RoleType.OPERATOR, RoleType.REVIEWER, RoleType.ADMIN]
    has_required_role = any(current_user.has_role(role) for role in required_roles)

    if not has_required_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('common.permission_denied')
        )

    return current_user


def require_reviewer(current_user: User = Depends(get_current_user)) -> User:
    """Require reviewer or admin role."""
    if not current_user.is_reviewer:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('common.permission_denied')
        )

    return current_user


def require_executor(current_user: User = Depends(get_current_user)) -> User:
    """Require executor, operator, reviewer, or admin role.

    Executor is the lowest privilege level that can execute approved tasks.
    """
    required_roles = [RoleType.EXECUTOR, RoleType.OPERATOR, RoleType.REVIEWER, RoleType.ADMIN]
    has_required_role = any(current_user.has_role(role) for role in required_roles)

    if not has_required_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=t('common.permission_denied')
        )

    return current_user
