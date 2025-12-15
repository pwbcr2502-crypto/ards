"""APScheduler job manager for scheduled task execution."""
import logging
from datetime import datetime
from typing import Optional
from pathlib import Path
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.memory import MemoryJobStore
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models.task import ReportTask
from app.models.email_config import TaskEmailConfig, TaskEmailGroupLink
from app.models.script import Script, ScriptVersion
from app.models.datasource import DataSource
from app.models.execution import ExecutionLog, ExecutionStatus
from app.models.schedule import TaskSchedule
from app.models.recipient import EmailRecipientGroup
from app.models.mail_sender import MailSender
from app.core.security import decrypt_password
from app.core.sql_validator import validate_sql, inject_limit
from app.core.parameter_resolver import resolve_parameters
from app.executor.database_executor import DatabaseExecutor
from app.executor.excel_generator import ExcelGenerator
from app.executor.csv_generator import CSVGenerator
from app.executor.email_sender import EmailSender
from app.config import settings

logger = logging.getLogger(__name__)


def _decrypt_optional_secret(secret: Optional[str]) -> str:
    """Decrypt secrets stored with enc: prefix; return raw when unmarked."""
    if not secret:
        return ""
    if secret.startswith("enc:"):
        try:
            return decrypt_password(secret[4:])
        except Exception:
            logger.warning("Failed to decrypt secret, skipping encryption.")
            return ""
    return secret


class JobManager:
    """Manages scheduled report task execution."""

    def __init__(self):
        self.scheduler = AsyncIOScheduler(
            jobstores={"default": MemoryJobStore()},
            job_defaults={
                "coalesce": True,
                "max_instances": 1,
                "misfire_grace_time": 60
            }
        )

    async def start(self):
        """Start the scheduler and load existing jobs."""
        logger.info("Starting job manager...")
        self.scheduler.start()
        await self._load_scheduled_tasks()

    async def shutdown(self):
        """Shutdown the scheduler."""
        logger.info("Shutting down job manager...")
        self.scheduler.shutdown(wait=False)

    async def _load_scheduled_tasks(self):
        """Load all active scheduled tasks from database."""
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(TaskSchedule)
                .join(ReportTask)
                .where(TaskSchedule.is_enabled == True)
                .where(ReportTask.is_active == True)
            )
            schedules = result.scalars().all()

            for schedule in schedules:
                await self.add_task_job(schedule.task_id, schedule.cron_expression)

    async def add_task_job(self, task_id: int, cron_expression: str) -> bool:
        """Add or update a scheduled job for a task."""
        job_id = f"task_{task_id}"

        try:
            # Remove existing job if any
            if self.scheduler.get_job(job_id):
                self.scheduler.remove_job(job_id)

            # Parse cron expression
            trigger = CronTrigger.from_crontab(cron_expression)

            # Add new job
            self.scheduler.add_job(
                self._execute_task_wrapper,
                trigger=trigger,
                id=job_id,
                args=[task_id],
                name=f"Report Task {task_id}"
            )

            logger.info(f"Added job for task {task_id} with cron: {cron_expression}")
            return True

        except Exception as e:
            logger.error(f"Failed to add job for task {task_id}: {e}")
            return False

    async def remove_task_job(self, task_id: int) -> bool:
        """Remove a scheduled job."""
        job_id = f"task_{task_id}"

        try:
            if self.scheduler.get_job(job_id):
                self.scheduler.remove_job(job_id)
                logger.info(f"Removed job for task {task_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to remove job for task {task_id}: {e}")
            return False

    async def _execute_task_wrapper(self, task_id: int):
        """Wrapper for scheduled execution."""
        await self.execute_task(task_id, "SCHEDULED")

    async def execute_task(
        self,
        task_id: int,
        trigger_type: str = "MANUAL",
        user_id: Optional[int] = None,
        custom_params: Optional[dict] = None
    ) -> int:
        """Execute a report task.

        Returns the execution log ID.
        """
        async with AsyncSessionLocal() as db:
            # Load task with relationships
            result = await db.execute(
                select(ReportTask)
                .options(
                selectinload(ReportTask.script).selectinload(Script.versions),
                selectinload(ReportTask.script).selectinload(Script.datasource),
                selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.mail_template),
                selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.mail_sender),
                selectinload(ReportTask.email_config)
                .selectinload(TaskEmailConfig.group_links)
                .selectinload(TaskEmailGroupLink.group)
                .selectinload(EmailRecipientGroup.recipients),
                selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.recipient_group).selectinload(EmailRecipientGroup.recipients),
                selectinload(ReportTask.email_config).selectinload(TaskEmailConfig.cc_group).selectinload(EmailRecipientGroup.recipients),
                )
                .where(ReportTask.id == task_id)
            )
            task = result.scalar_one_or_none()

            if not task:
                logger.error(f"Task {task_id} not found")
                return -1

            # Create execution log
            execution = ExecutionLog(
                task_id=task_id,
                status=ExecutionStatus.RUNNING,
                start_time=datetime.utcnow(),
                triggered_by=trigger_type,
                triggered_by_user=user_id
            )
            db.add(execution)
            await db.commit()
            await db.refresh(execution)

            try:
                # Get script version - use task's approved version if set, otherwise fall back to current
                script = task.script

                # Security: Use the approved script_version_id bound to the task
                # This ensures we execute the SQL that was reviewed and approved
                if task.script_version_id:
                    current_version = next(
                        (v for v in script.versions if v.id == task.script_version_id),
                        None
                    )
                else:
                    # Fallback for legacy tasks without version binding
                    current_version = next(
                        (v for v in script.versions if v.version == script.current_version),
                        None
                    )

                if not current_version:
                    raise ValueError("Script version not found")

                # Get datasource
                datasource = script.datasource
                if not datasource:
                    raise ValueError("Data source not found")

                # Resolve parameters in SQL
                sql = resolve_parameters(current_version.sql_content, custom_params)

                # Validate SQL
                is_valid, error = validate_sql(sql)
                if not is_valid:
                    raise ValueError(f"Invalid SQL: {error}")

                # Inject LIMIT
                sql = inject_limit(sql, task.max_rows, datasource.type.value)

                # Execute query
                executor = DatabaseExecutor()
                password = decrypt_password(datasource.encrypted_password)

                # Generate output file
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"report_{task_id}_{timestamp}"

                if task.output_format.value == "excel":
                    filename += ".xlsx"
                    generator = ExcelGenerator(f"{settings.REPORT_FILES_PATH}/{filename}")
                else:
                    filename += ".csv"
                    generator = CSVGenerator(f"{settings.REPORT_FILES_PATH}/{filename}")

                # Stream results to file
                row_count = 0
                columns = None

                async for batch in executor.execute_query(
                    db_type=datasource.type.value,
                    host=datasource.host,
                    port=datasource.port,
                    database=datasource.database,
                    username=datasource.username,
                    password=password,
                    sql=sql,
                    timeout=task.query_timeout
                ):
                    if columns is None:
                        columns = batch.get("columns", [])
                        await generator.write_header(columns)

                    rows = batch.get("rows", [])
                    await generator.write_rows(rows)
                    row_count += len(rows)

                await generator.close()

                # Get file size
                import os
                file_path = f"{settings.REPORT_FILES_PATH}/{filename}"
                file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0

                # Update execution log
                execution.status = ExecutionStatus.SUCCESS
                execution.end_time = datetime.utcnow()
                execution.rows_processed = row_count
                execution.file_path = filename
                execution.file_size = file_size

                await db.commit()

                # Send email notification if configured
                if task.email_config and task.email_config.is_enabled:
                    if task.email_config.send_on_success:
                        await self._send_notification(task, execution, success=True, db=db)

                logger.info(f"Task {task_id} completed: {row_count} rows")

            except Exception as e:
                logger.error(f"Task {task_id} failed: {e}")
                execution.status = ExecutionStatus.FAILED
                execution.end_time = datetime.utcnow()
                execution.error_message = str(e)
                await db.commit()

                # Send failure notification
                if task.email_config and task.email_config.is_enabled:
                    if task.email_config.send_on_failure:
                        await self._send_notification(task, execution, success=False, db=db)

            return execution.id

    async def _send_notification(
        self,
        task: ReportTask,
        execution: ExecutionLog,
        success: bool,
        db: AsyncSession
    ):
        """Send email notification for task execution."""
        try:
            email_config = task.email_config

            mail_sender = email_config.mail_sender if email_config and email_config.mail_sender and email_config.mail_sender.is_active else None

            # Fallback to default mail sender if task has none
            if not mail_sender:
                mail_sender = await db.scalar(
                    select(MailSender).where(MailSender.is_default == True, MailSender.is_active == True)
                )

            smtp_password = None
            if mail_sender and mail_sender.smtp_password_encrypted:
                smtp_password = decrypt_password(mail_sender.smtp_password_encrypted)

            sender = EmailSender(
                smtp_host=mail_sender.smtp_host or settings.SMTP_HOST,
                smtp_port=mail_sender.smtp_port or settings.SMTP_PORT,
                smtp_user=mail_sender.smtp_username or settings.SMTP_USER,
                smtp_password=smtp_password or settings.SMTP_PASSWORD,
                from_email=mail_sender.email if mail_sender else settings.SMTP_FROM_EMAIL,
                from_name=(mail_sender.display_name or mail_sender.name) if mail_sender else settings.SMTP_FROM_NAME,
                reply_to=mail_sender.reply_to if mail_sender else None,
                use_tls=mail_sender.use_tls if mail_sender else True,
            )

            # Build recipients from direct entries + groups
            recipients, cc = self._build_recipient_lists(email_config)

            if not recipients:
                logger.warning("Task %s has no active recipients; email skipped", task.id)
                return

            # Build subject
            status_text = "Success" if success else "Failed"
            subject = email_config.subject_template.replace(
                "${task_name}", task.name
            ).replace(
                "${status}", status_text
            ).replace(
                "${date}", datetime.now().strftime("%Y-%m-%d")
            )

            # Build body
            body = f"""
            <h2>Report Task Execution {status_text}</h2>
            <p><strong>Task:</strong> {task.name}</p>
            <p><strong>Status:</strong> {execution.status.value}</p>
            <p><strong>Start Time:</strong> {execution.start_time}</p>
            <p><strong>End Time:</strong> {execution.end_time}</p>
            <p><strong>Rows Processed:</strong> {execution.rows_processed}</p>
            """

            if not success:
                body += f"<p><strong>Error:</strong> {execution.error_message}</p>"

            # Attach file if success
            attachments = []
            cleanup_paths: list[str] = []
            try:
                if success and execution.file_path:
                    file_path = f"{settings.REPORT_FILES_PATH}/{execution.file_path}"

                    # Determine compression/encryption from template with overrides
                    template = getattr(email_config, "mail_template", None)
                    compress_enabled = email_config.compress_override if email_config.compress_override is not None else (template.compress_enabled if template else False)
                    encrypt_enabled = email_config.encrypt_override if email_config.encrypt_override is not None else (template.encrypt_enabled if template else False)

                    raw_password = email_config.encrypt_password_override or (template.encrypt_password if template else "")
                    encrypt_password = _decrypt_optional_secret(raw_password)
                    encrypt_hint = template.encrypt_hint if template else None

                    if encrypt_enabled and not encrypt_password:
                        logger.warning("Encryption enabled but no password provided; sending without encryption.")
                        encrypt_enabled = False

                    prepared = await sender._prepare_attachment(  # noqa: SLF001
                        file_path=file_path,
                        compress_enabled=compress_enabled or encrypt_enabled,
                        compress_format="zip",
                        encrypt_enabled=encrypt_enabled,
                        encrypt_password=encrypt_password or "",
                    )
                    attachments.append(prepared)
                    cleanup_paths.append(prepared)

                    if encrypt_hint and encrypt_enabled:
                        body += f"<p><em>{encrypt_hint}</em></p>"

                await sender.send_email(
                    to_emails=recipients,
                    cc_emails=cc,
                    subject=subject,
                    body_html=body,
                    attachments=attachments if attachments else None
                )
            finally:
                for path in cleanup_paths:
                    try:
                        temp_dir = Path(path).parent
                        if temp_dir.exists():
                            import shutil
                            shutil.rmtree(temp_dir, ignore_errors=True)
                    except Exception:
                        logger.warning("Failed to cleanup temp attachment: %s", path)


        except Exception as e:
            logger.error(f"Failed to send notification: {e}")

    def _parse_address_list(self, addresses: Optional[str]) -> list[str]:
        """Split comma-separated emails into a cleaned list."""
        if not addresses:
            return []
        return [addr.strip() for addr in addresses.split(",") if addr and addr.strip()]

    def _build_recipient_lists(self, email_config: TaskEmailConfig) -> tuple[list[str], list[str]]:
        """Combine direct recipients with group members and de-duplicate."""
        to_emails: list[str] = []
        cc_emails: list[str] = []
        to_seen: set[str] = set()
        cc_seen: set[str] = set()

        def add_email(target: list[str], seen: set[str], email: str):
            if email and email not in seen:
                seen.add(email)
                target.append(email)

        for email in self._parse_address_list(email_config.recipients):
            add_email(to_emails, to_seen, email)

        for email in self._parse_address_list(email_config.cc_recipients):
            add_email(cc_emails, cc_seen, email)

        # New group links
        for link in email_config.group_links:
            group = link.group
            if not group or not group.is_active:
                continue
            for recipient in group.recipients:
                if not recipient.is_active:
                    continue
                if link.usage == "cc":
                    add_email(cc_emails, cc_seen, recipient.email)
                else:
                    add_email(to_emails, to_seen, recipient.email)

        # Backward compatibility: legacy group fields
        if email_config.recipient_group and email_config.recipient_group.is_active:
            for recipient in email_config.recipient_group.recipients:
                if recipient.is_active:
                    add_email(to_emails, to_seen, recipient.email)
        if email_config.cc_group and email_config.cc_group.is_active:
            for recipient in email_config.cc_group.recipients:
                if recipient.is_active:
                    add_email(cc_emails, cc_seen, recipient.email)

        # Avoid duplicates across To and Cc
        to_set = set(to_emails)
        cc_emails = [email for email in cc_emails if email not in to_set]

        logger.info(
            "Email recipients built for task %s - To: %s, Cc: %s",
            email_config.task_id,
            len(to_emails),
            len(cc_emails),
        )
        return to_emails, cc_emails


# Global job manager instance
job_manager = JobManager()
