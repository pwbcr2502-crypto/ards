"""System Settings API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from pydantic import BaseModel, EmailStr
from typing import Optional

from app.api.deps import get_db, get_current_user, require_admin
from app.models.user import User
from app.models.mail_sender import MailSender
from app.config import settings
from app.core.security import encrypt_password
from app.i18n import t

router = APIRouter(prefix="/settings", tags=["Settings"])


class SmtpConfig(BaseModel):
    host: str
    port: int
    username: str
    password: Optional[str] = None
    from_email: str
    from_name: str
    use_tls: bool = True


class SmtpConfigResponse(BaseModel):
    host: str
    port: int
    username: str
    from_email: str
    from_name: str
    use_tls: bool


class SystemConfig(BaseModel):
    default_max_rows: int = 50000
    default_query_timeout: int = 300
    report_retention_days: int = 30
    max_concurrent_executions: int = 5


class SetDefaultSenderRequest(BaseModel):
    sender_id: int


class DefaultSenderResponse(BaseModel):
    id: int
    name: str
    email: str
    display_name: Optional[str] = None
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    is_active: bool
    is_default: bool


@router.get("/smtp", response_model=SmtpConfigResponse)
async def get_smtp_config(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get SMTP configuration (admin only)."""
    sender = await db.scalar(select(MailSender).where(MailSender.is_default == True))
    if sender:
        return SmtpConfigResponse(
            host=sender.smtp_host or "",
            port=sender.smtp_port or 0,
            username=sender.smtp_username or "",
            from_email=sender.email or "",
            from_name=sender.display_name or sender.name or "",
            use_tls=sender.use_tls,
        )

    # Fallback to environment defaults when DB is empty
    return SmtpConfigResponse(
        host=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        username=settings.SMTP_USER,
        from_email=settings.SMTP_FROM_EMAIL,
        from_name=settings.SMTP_FROM_NAME,
        use_tls=True
    )


@router.put("/smtp", response_model=SmtpConfigResponse)
async def update_smtp_config(
    config: SmtpConfig,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update SMTP configuration (admin only).

    Note: In production, these should be stored in database or vault,
    not just in memory.
    """
    # Ensure only one default sender
    await db.execute(update(MailSender).values(is_default=False))

    sender = await db.scalar(select(MailSender).where(MailSender.name == "system_default_smtp"))
    encrypted_password = None
    if config.password:
        encrypted_password = encrypt_password(config.password)

    if sender:
        if encrypted_password is not None:
            sender.smtp_password_encrypted = encrypted_password
        sender.smtp_host = config.host
        sender.smtp_port = config.port
        sender.smtp_username = config.username
        sender.email = config.from_email
        sender.display_name = config.from_name
        sender.use_tls = config.use_tls
        sender.is_active = True
        sender.is_default = True
        sender.updated_by = current_user.id
    else:
        sender = MailSender(
            name="system_default_smtp",
            email=config.from_email,
            display_name=config.from_name,
            smtp_host=config.host,
            smtp_port=config.port,
            smtp_username=config.username,
            smtp_password_encrypted=encrypted_password,
            use_tls=config.use_tls,
            is_active=True,
            is_default=True,
            created_by=current_user.id,
            updated_by=current_user.id
        )
        db.add(sender)

    await db.commit()
    await db.refresh(sender)

    return SmtpConfigResponse(
        host=sender.smtp_host or "",
        port=sender.smtp_port or 0,
        username=sender.smtp_username or "",
        from_email=sender.email or "",
        from_name=sender.display_name or sender.name or "",
        use_tls=sender.use_tls
    )


@router.post("/smtp/test")
async def test_smtp_config(
    config: SmtpConfig,
    current_user: User = Depends(require_admin)
):
    """Test SMTP configuration."""
    from app.executor.email_sender import EmailSender

    sender = EmailSender(
        host=config.host,
        port=config.port,
        username=config.username,
        password=config.password or "",
        from_email=config.from_email,
        from_name=config.from_name
    )

    try:
        # Send test email to admin
        success = await sender.send_email(
            to_emails=[current_user.email] if current_user.email else [config.from_email],
            subject="ARDS SMTP Test",
            body_html="<p>This is a test email from ARDS system.</p>",
            body_text="This is a test email from ARDS system."
        )

        return {
            "success": success,
            "message": t('settings.smtp_test_success') if success else t('settings.smtp_test_failed', error='')
        }
    except Exception as e:
        return {
            "success": False,
            "message": t('settings.smtp_test_failed', error=str(e))
        }


@router.get("/default-sender", response_model=Optional[DefaultSenderResponse])
async def get_default_sender(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get current default mail sender (admin only)."""
    sender = await db.scalar(
        select(MailSender).where(MailSender.is_default == True, MailSender.is_active == True)
    )
    if not sender:
        return None

    return DefaultSenderResponse(
        id=sender.id,
        name=sender.name,
        email=sender.email,
        display_name=sender.display_name,
        smtp_host=sender.smtp_host,
        smtp_port=sender.smtp_port,
        is_active=sender.is_active,
        is_default=sender.is_default
    )


@router.put("/default-sender", response_model=DefaultSenderResponse)
async def set_default_sender(
    request: SetDefaultSenderRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Set a mail sender as default (admin only)."""
    # Find the sender
    sender = await db.scalar(
        select(MailSender).where(MailSender.id == request.sender_id)
    )
    if not sender:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=t('settings.sender_not_found')
        )

    if not sender.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=t('settings.sender_not_active')
        )

    # Unset all other defaults
    await db.execute(update(MailSender).values(is_default=False))

    # Set this sender as default
    sender.is_default = True
    sender.updated_by = current_user.id

    await db.commit()
    await db.refresh(sender)

    return DefaultSenderResponse(
        id=sender.id,
        name=sender.name,
        email=sender.email,
        display_name=sender.display_name,
        smtp_host=sender.smtp_host,
        smtp_port=sender.smtp_port,
        is_active=sender.is_active,
        is_default=sender.is_default
    )


@router.get("/system", response_model=SystemConfig)
async def get_system_config(
    current_user: User = Depends(get_current_user)
):
    """Get system configuration."""
    return SystemConfig(
        default_max_rows=settings.DEFAULT_MAX_ROWS,
        default_query_timeout=settings.DEFAULT_QUERY_TIMEOUT,
        report_retention_days=30,
        max_concurrent_executions=5
    )


@router.put("/system", response_model=SystemConfig)
async def update_system_config(
    config: SystemConfig,
    current_user: User = Depends(require_admin)
):
    """Update system configuration (admin only)."""
    # In a real implementation, save to database
    return config


@router.get("/info")
async def get_system_info(
    current_user: User = Depends(get_current_user)
):
    """Get system information."""
    return {
        "version": "1.0.0",
        "name": "ARDS - Automated Reporting Distribution System",
        "database_types": ["mysql", "postgresql", "oracle", "sqlserver"],
        "output_formats": ["excel", "csv"],
        "features": {
            "scheduling": True,
            "email_notifications": True,
            "sql_validation": True,
            "streaming_export": True
        }
    }
