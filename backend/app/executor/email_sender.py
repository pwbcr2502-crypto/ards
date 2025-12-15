import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import List, Optional
import os
import tempfile
import shutil
from pathlib import Path
from jinja2 import Template
from app.config import settings
from app.core.exceptions import ARDSException
from app.i18n import t


class EmailSender:
    """
    SMTP email sender with attachment support
    """

    def __init__(
        self,
        smtp_host: str = None,
        smtp_port: int = None,
        smtp_user: str = None,
        smtp_password: str = None,
        from_email: str = None,
        from_name: str = None,
        host: str = None,
        port: int = None,
        username: str = None,
        password: str = None,
        reply_to: str = None,
        use_tls: bool = True,
    ):
        # Accept both explicit SMTP args and legacy aliases
        self.smtp_host = smtp_host or host or settings.SMTP_HOST
        self.smtp_port = smtp_port or port or settings.SMTP_PORT
        self.smtp_user = smtp_user or username or settings.SMTP_USER
        self.smtp_password = smtp_password or password or settings.SMTP_PASSWORD
        self.from_email = from_email or settings.SMTP_FROM_EMAIL
        self.from_name = from_name or settings.SMTP_FROM_NAME
        self.reply_to = reply_to
        self.use_tls = use_tls

    async def send_email(
        self,
        to_emails: List[str],
        subject: str,
        body_html: str = None,
        body_text: str = None,
        cc_emails: List[str] = None,
        bcc_emails: List[str] = None,
        attachments: List[str] = None
    ) -> bool:
        """
        Send email with optional attachments

        Args:
            to_emails: List of recipient email addresses
            subject: Email subject
            body_html: HTML body content
            body_text: Plain text body content
            cc_emails: List of CC email addresses
            bcc_emails: List of BCC email addresses
            attachments: List of file paths to attach

        Returns:
            True if email sent successfully

        Raises:
            ARDSException if sending fails
        """
        try:
            # Create message
            message = MIMEMultipart('alternative')
            message['Subject'] = subject
            message['From'] = f"{self.from_name} <{self.from_email}>"
            message['To'] = ', '.join(to_emails)
            if self.reply_to:
                message['Reply-To'] = self.reply_to

            if cc_emails:
                message['Cc'] = ', '.join(cc_emails)

            # Add body
            if body_text:
                part_text = MIMEText(body_text, 'plain')
                message.attach(part_text)

            if body_html:
                part_html = MIMEText(body_html, 'html')
                message.attach(part_html)

            # Add attachments
            if attachments:
                for file_path in attachments:
                    await self._add_attachment(message, file_path)

            # Prepare recipients
            recipients = to_emails[:]
            if cc_emails:
                recipients.extend(cc_emails)
            if bcc_emails:
                recipients.extend(bcc_emails)

            # Send email
            await self._send_smtp(message, recipients)

            return True

        except Exception as e:
            raise ARDSException(t('email.send_failed', error=str(e)))

    async def _add_attachment(self, message: MIMEMultipart, file_path: str):
        """Add file attachment to email message"""
        if not os.path.exists(file_path):
            raise ARDSException(t('email.attachment_not_found', file_path=file_path))

        filename = os.path.basename(file_path)

        with open(file_path, 'rb') as f:
            part = MIMEApplication(f.read(), Name=filename)

        part['Content-Disposition'] = f'attachment; filename="{filename}"'
        message.attach(part)

    async def _send_smtp(self, message: MIMEMultipart, recipients: List[str]):
        """Send email via SMTP"""
        try:
            # Connect to SMTP server
            smtp = aiosmtplib.SMTP(
                hostname=self.smtp_host,
                port=self.smtp_port,
                use_tls=self.use_tls and self.smtp_port == 465,
                start_tls=False  # Disable auto STARTTLS, manage manually
            )

            await smtp.connect()

            # Use STARTTLS when TLS requested and not using implicit TLS
            if self.use_tls and self.smtp_port != 465:
                await smtp.starttls()

            # Login if credentials provided
            if self.smtp_user and self.smtp_password:
                await smtp.login(self.smtp_user, self.smtp_password)

            # Send message
            await smtp.send_message(message, recipients=recipients)

            # Close connection
            await smtp.quit()

        except Exception as e:
            raise ARDSException(t('email.smtp_error', error=str(e)))

    async def send_report_email(
        self,
        to_emails: List[str],
        subject_template: str,
        body_template: str,
        report_file: str,
        context: dict,
        cc_emails: List[str] = None,
        compress_enabled: bool = False,
        encrypt_enabled: bool = False,
        encrypt_password: str = "",
        compress_format: str = "zip",
        encrypt_hint: Optional[str] = None,
    ) -> bool:
        """
        Send report email with optional compression/encryption of attachment.
        """
        # Render templates
        subject = Template(subject_template).render(**context)
        body_html = Template(body_template).render(**context)

        attachments = []
        temp_file = None
        if report_file:
            temp_file = await self._prepare_attachment(
                report_file,
                compress_enabled=compress_enabled,
                compress_format=compress_format,
                encrypt_enabled=encrypt_enabled,
                encrypt_password=encrypt_password,
            )
            attachments.append(temp_file)

            # Add hint to body if provided
            if encrypt_hint:
                body_html += f"<p><em>{encrypt_hint}</em></p>"

        try:
            return await self.send_email(
                to_emails=to_emails,
                subject=subject,
                body_html=body_html,
                cc_emails=cc_emails,
                attachments=attachments if attachments else None
            )
        finally:
            if temp_file and Path(temp_file).exists():
                try:
                    tmp_dir = Path(temp_file).parent
                    shutil.rmtree(tmp_dir, ignore_errors=True)
                except OSError:
                    pass

    async def _prepare_attachment(
        self,
        file_path: str,
        compress_enabled: bool,
        compress_format: str,
        encrypt_enabled: bool,
        encrypt_password: str,
    ) -> str:
        """Optionally compress and encrypt an attachment; returns path to temp file."""
        working_path = Path(file_path)
        if not working_path.exists():
            raise ARDSException(t('email.attachment_not_found', file_path=file_path))

        temp_dir = Path(tempfile.mkdtemp(prefix="ards_email_"))
        current_path = working_path

        try:
            if encrypt_enabled and encrypt_password:
                try:
                    import pyzipper
                except ImportError as exc:  # pragma: no cover - dependency check
                    raise ARDSException("pyzipper is required for encrypted attachments.") from exc

                archive_path = temp_dir / f"{working_path.stem}.zip"
                with pyzipper.AESZipFile(
                    archive_path,
                    'w',
                    compression=pyzipper.ZIP_DEFLATED,
                    encryption=pyzipper.WZ_AES
                ) as zipf:
                    zipf.setpassword(encrypt_password.encode("utf-8"))
                    zipf.setencryption(pyzipper.WZ_AES, nbits=256)
                    zipf.write(working_path, arcname=working_path.name)
                current_path = archive_path

            elif compress_enabled:
                archive_path = temp_dir / f"{working_path.stem}.zip"
                import zipfile

                with zipfile.ZipFile(archive_path, 'w', compression=zipfile.ZIP_DEFLATED) as zipf:
                    zipf.write(working_path, arcname=working_path.name)

                current_path = archive_path
            else:
                copied_path = temp_dir / working_path.name
                shutil.copy2(working_path, copied_path)
                current_path = copied_path

            return str(current_path)
        except Exception as exc:
            # Cleanup temp directory on failure
            if temp_dir.exists():
                shutil.rmtree(temp_dir, ignore_errors=True)
            raise ARDSException(t('email.attachment_prepare_failed', error=str(exc)))
        finally:
            # Do not clean temp_dir here because caller may still need the file until send completes
            # The caller removes the returned file; the temp directory will be left empty afterward.
            pass

    async def test_connection(self) -> bool:
        """Test SMTP connection"""
        try:
            smtp = aiosmtplib.SMTP(
                hostname=self.smtp_host,
                port=self.smtp_port,
                use_tls=False,
                start_tls=False  # Disable auto STARTTLS, manage manually
            )

            await smtp.connect()

            if self.smtp_port == 587:
                await smtp.starttls()

            if self.smtp_user and self.smtp_password:
                await smtp.login(self.smtp_user, self.smtp_password)

            await smtp.quit()

            return True

        except Exception as e:
            raise ARDSException(t('settings.smtp_test_failed', error=str(e)))


# Default email templates
DEFAULT_SUCCESS_TEMPLATE = """
<html>
<body>
    <h2>Report Generation Successful</h2>
    <p>Your report <strong>{{ task_name }}</strong> has been generated successfully.</p>
    <ul>
        <li>Task ID: {{ task_id }}</li>
        <li>Execution Time: {{ execution_time }}</li>
        <li>Rows Processed: {{ rows_processed }}</li>
        <li>File Size: {{ file_size }}</li>
    </ul>
    <p>Please find the report attached.</p>
</body>
</html>
"""

DEFAULT_FAILURE_TEMPLATE = """
<html>
<body>
    <h2>Report Generation Failed</h2>
    <p>Your report <strong>{{ task_name }}</strong> failed to generate.</p>
    <ul>
        <li>Task ID: {{ task_id }}</li>
        <li>Execution Time: {{ execution_time }}</li>
        <li>Error: {{ error_message }}</li>
    </ul>
    <p>Please check the configuration and try again.</p>
</body>
</html>
"""
