"""Mail sender management API endpoints."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, require_admin
from app.core.security import encrypt_password, decrypt_password
from app.executor.email_sender import EmailSender
from app.i18n import t
from app.models.mail_sender import MailSender
from app.models.user import User
from app.schemas.mail_sender import (
    MailSenderCreate,
    MailSenderUpdate,
    MailSenderResponse,
    MailSenderListResponse,
    MailSenderTestRequest,
)

router = APIRouter(prefix="/mail-senders", tags=["Mail Senders"])


def _sender_to_response(sender: MailSender) -> MailSenderResponse:
    """Convert MailSender ORM model to response with has_password field."""
    response = MailSenderResponse.model_validate(sender)
    response.has_password = bool(sender.smtp_password_encrypted)
    return response


@router.get("/", response_model=MailSenderListResponse)
async def list_mail_senders(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List mail senders with pagination."""
    skip = (page - 1) * page_size
    query = select(MailSender)

    if status:
        is_active = status.lower() == "active"
        query = query.where(MailSender.is_active == is_active)

    if search:
        query = query.where(MailSender.name.ilike(f"%{search}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query) or 0

    result = await db.execute(
        query.order_by(MailSender.is_default.desc(), MailSender.updated_at.desc())
        .offset(skip)
        .limit(page_size)
    )
    items = result.scalars().all()

    return MailSenderListResponse(
        items=[_sender_to_response(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size,
    )


@router.get("/{id}", response_model=MailSenderResponse)
async def get_mail_sender(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get mail sender by ID."""
    sender = await db.scalar(select(MailSender).where(MailSender.id == id))
    if not sender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t("mail_sender.not_found"),
        )
    return _sender_to_response(sender)


async def _unset_other_defaults(db: AsyncSession):
    """Ensure only one default sender."""
    await db.execute(update(MailSender).values(is_default=False))


@router.post("/", response_model=MailSenderResponse, status_code=status.HTTP_201_CREATED)
async def create_mail_sender(
    data: MailSenderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Create a new mail sender."""
    # Unique constraints
    exists = await db.scalar(select(MailSender).where(MailSender.name == data.name))
    if exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t("mail_sender.name_exists"),
        )

    exists_email = await db.scalar(select(MailSender).where(MailSender.email == data.email))
    if exists_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t("mail_sender.email_exists"),
        )

    encrypted_password = encrypt_password(data.smtp_password) if data.smtp_password else None

    if data.is_default:
        await _unset_other_defaults(db)

    sender = MailSender(
        name=data.name,
        email=data.email,
        display_name=data.display_name,
        reply_to=data.reply_to,
        smtp_host=data.smtp_host,
        smtp_port=data.smtp_port,
        smtp_username=data.smtp_username,
        smtp_password_encrypted=encrypted_password,
        use_tls=data.use_tls,
        is_active=data.is_active,
        is_default=data.is_default,
        remark=data.remark,
        created_by=current_user.id,
        updated_by=current_user.id,
    )
    db.add(sender)
    await db.commit()
    await db.refresh(sender)
    return _sender_to_response(sender)


@router.put("/{id}", response_model=MailSenderResponse)
async def update_mail_sender(
    id: int,
    data: MailSenderUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Update an existing mail sender."""
    sender = await db.scalar(select(MailSender).where(MailSender.id == id))
    if not sender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t("mail_sender.not_found"),
        )

    if data.name and data.name != sender.name:
        exists = await db.scalar(select(MailSender).where(MailSender.name == data.name))
        if exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("mail_sender.name_exists"),
            )

    if data.email and data.email != sender.email:
        exists_email = await db.scalar(select(MailSender).where(MailSender.email == data.email))
        if exists_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=t("mail_sender.email_exists"),
            )

    update_data = data.model_dump(exclude_unset=True)
    new_password = update_data.pop("smtp_password", None)
    if new_password is not None:
        update_data["smtp_password_encrypted"] = encrypt_password(new_password)

    if update_data.get("is_default"):
        await _unset_other_defaults(db)

    for field, value in update_data.items():
        setattr(sender, field, value)

    sender.updated_by = current_user.id
    await db.commit()
    await db.refresh(sender)
    return _sender_to_response(sender)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_mail_sender(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Delete mail sender."""
    sender = await db.scalar(select(MailSender).where(MailSender.id == id))
    if not sender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t("mail_sender.not_found"),
        )
    await db.delete(sender)
    await db.commit()


@router.post("/{id}/test")
async def test_mail_sender(
    id: int,
    body: MailSenderTestRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Send a test email using the specified sender."""
    sender = await db.scalar(select(MailSender).where(MailSender.id == id))
    if not sender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t("mail_sender.not_found"),
        )

    smtp_password = None
    if sender.smtp_password_encrypted:
        smtp_password = decrypt_password(sender.smtp_password_encrypted)

    email_sender = EmailSender(
        smtp_host=sender.smtp_host,
        smtp_port=sender.smtp_port,
        smtp_user=sender.smtp_username,
        smtp_password=smtp_password,
        from_email=sender.email,
        from_name=sender.display_name or sender.name,
        reply_to=sender.reply_to,
        use_tls=sender.use_tls,
    )

    try:
        await email_sender.send_email(
            to_emails=[body.to_email],
            subject="Mail sender test",
            body_html=f"<p>Test mail from sender <b>{sender.name}</b></p>",
        )
        return {"message": t("mail_sender.test_success")}
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t("mail_sender.test_failed", error=str(exc)),
        ) from exc
