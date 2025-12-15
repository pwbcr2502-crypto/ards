"""add schedule_type and schedule_config to report_tasks

Revision ID: j0e1f2g3h4i5
Revises: i9d0e1f2g3h4
Create Date: 2025-12-13 20:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB


# revision identifiers, used by Alembic.
revision = 'j0e1f2g3h4i5'
down_revision = 'i9d0e1f2g3h4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Add schedule_type and schedule_config columns to report_tasks table.

    Migration logic:
    - Tasks WITH TaskSchedule and non-empty cron_expression → 'cron'
    - Tasks WITHOUT TaskSchedule or empty cron_expression → 'manual'
    """
    # 1. Add columns (nullable initially to allow data migration)
    op.add_column('report_tasks', sa.Column('schedule_type', sa.String(20), nullable=True))
    op.add_column('report_tasks', sa.Column('schedule_config', JSONB, nullable=True))

    # 2. Create index
    op.create_index('ix_report_tasks_schedule_type', 'report_tasks', ['schedule_type'])

    # 3. Data migration: set schedule_type based on TaskSchedule existence
    op.execute("""
        UPDATE report_tasks t
        SET schedule_type = CASE
            WHEN EXISTS (
                SELECT 1 FROM task_schedules ts
                WHERE ts.task_id = t.id
                AND ts.cron_expression IS NOT NULL
                AND ts.cron_expression != ''
            ) THEN 'cron'
            ELSE 'manual'
        END
        WHERE t.schedule_type IS NULL
    """)

    # 4. Optional: Make schedule_type non-nullable after data migration
    # (Comment this out if you want to keep it nullable)
    # op.alter_column('report_tasks', 'schedule_type', nullable=False)


def downgrade() -> None:
    """
    Remove schedule_type and schedule_config columns from report_tasks.
    """
    op.drop_index('ix_report_tasks_schedule_type', table_name='report_tasks')
    op.drop_column('report_tasks', 'schedule_config')
    op.drop_column('report_tasks', 'schedule_type')
