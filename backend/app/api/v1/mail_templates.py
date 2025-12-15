"""Mail templates API endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api.deps import get_db, get_current_user, require_operator
from app.models.user import User
from app.models.mail_template import MailTemplate
from app.schemas.mail_template import (
    MailTemplateCreate,
    MailTemplateUpdate,
    MailTemplateResponse,
    MailTemplateListResponse,
)
from app.i18n import t
from app.core.security import encrypt_password

router = APIRouter(prefix="/mail-templates", tags=["Mail Templates"])


def _encrypt_optional_secret(secret: Optional[str]) -> Optional[str]:
    """Encrypt non-empty secrets with prefix marker to avoid double-encryption."""
    if secret is None:
        return None
    if secret == "":
        return None
    if secret.startswith("enc:"):
        return secret
    return f"enc:{encrypt_password(secret)}"


@router.get("/", response_model=MailTemplateListResponse)
async def list_mail_templates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List mail templates with pagination and filters."""
    skip = (page - 1) * page_size
    limit = page_size

    query = select(MailTemplate)

    if is_active is not None:
        query = query.where(MailTemplate.is_active == is_active)

    if search:
        query = query.where(MailTemplate.name.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    result = await db.execute(
        query.order_by(MailTemplate.updated_at.desc())
        .offset(skip)
        .limit(limit)
    )
    items = result.scalars().all()

    return MailTemplateListResponse(
        items=[MailTemplateResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/{id}", response_model=MailTemplateResponse)
async def get_mail_template(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get mail template by ID."""
    result = await db.execute(select(MailTemplate).where(MailTemplate.id == id))
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t("mail_template.not_found"),
        )

    return template


@router.post("/", response_model=MailTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_mail_template(
    data: MailTemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator),
):
    """Create a new mail template."""
    exists = await db.execute(
        select(MailTemplate).where(MailTemplate.name == data.name)
    )
    if exists.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t("mail_template.name_exists"),
        )

    payload = data.model_dump()
    payload["encrypt_password"] = _encrypt_optional_secret(
        payload.get("encrypt_password") if payload.get("encrypt_enabled") else None
    )

    template = MailTemplate(
        **payload,
        created_by=current_user.id,
        updated_by=current_user.id,
    )
    db.add(template)
    await db.commit()
    await db.refresh(template)

    return template


@router.put("/{id}", response_model=MailTemplateResponse)
async def update_mail_template(
    id: int,
    data: MailTemplateUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator),
):
    """Update an existing mail template."""
    result = await db.execute(select(MailTemplate).where(MailTemplate.id == id))
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t("mail_template.not_found"),
        )

    # Check unique name if changed
    if data.name and data.name != template.name:
        exists = await db.execute(
            select(MailTemplate).where(MailTemplate.name == data.name)
        )
        if exists.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("mail_template.name_exists"),
            )

    update_data = data.model_dump(exclude_unset=True)

    # Handle encryption flags and password safely
    new_password = update_data.pop("encrypt_password", None)
    encrypt_enabled = update_data.get("encrypt_enabled")

    if new_password is not None:
        # Empty string clears the password
        if new_password == "":
            update_data["encrypt_password"] = None
        else:
            update_data["encrypt_password"] = _encrypt_optional_secret(new_password)
    elif encrypt_enabled is False:
        # Turning off encryption clears stored password
        update_data["encrypt_password"] = None

    for field, value in update_data.items():
        setattr(template, field, value)

    template.updated_by = current_user.id
    await db.commit()
    await db.refresh(template)

    return template


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_mail_template(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_operator),
):
    """Delete a mail template."""
    result = await db.execute(select(MailTemplate).where(MailTemplate.id == id))
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t("mail_template.not_found"),
        )

    await db.delete(template)
    await db.commit()
