"""add task review fields

Revision ID: d4e5f6a7b8c9
Revises: c3d4e5f6a7b8
Create Date: 2025-12-11 10:03:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd4e5f6a7b8c9'
down_revision = 'c3d4e5f6a7b8'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Add approval workflow fields to report_tasks table.
    Links tasks to specific script versions and tracks approval process.
    """
    # Add script_version_id to link task to specific version
    op.add_column('report_tasks',
                  sa.Column('script_version_id', sa.Integer(), nullable=True))

    # Add reviewer_id (foreign key to users)
    op.add_column('report_tasks',
                  sa.Column('reviewer_id', sa.Integer(), nullable=True))

    # Add review_comment
    op.add_column('report_tasks',
                  sa.Column('review_comment', sa.Text(), nullable=True))

    # Add reviewed_at timestamp
    op.add_column('report_tasks',
                  sa.Column('reviewed_at', sa.DateTime(), nullable=True))

    # Add submitted_at timestamp
    op.add_column('report_tasks',
                  sa.Column('submitted_at', sa.DateTime(), nullable=True))

    # Add submitted_by (foreign key to users)
    op.add_column('report_tasks',
                  sa.Column('submitted_by', sa.Integer(), nullable=True))

    # Create foreign key constraints
    op.create_foreign_key(
        'fk_report_tasks_script_version',
        'report_tasks',
        'script_versions',
        ['script_version_id'],
        ['id'],
        ondelete='SET NULL'
    )

    op.create_foreign_key(
        'fk_report_tasks_reviewer',
        'report_tasks',
        'users',
        ['reviewer_id'],
        ['id'],
        ondelete='SET NULL'
    )

    op.create_foreign_key(
        'fk_report_tasks_submitter',
        'report_tasks',
        'users',
        ['submitted_by'],
        ['id'],
        ondelete='SET NULL'
    )

    # Create index on script_version_id for faster lookups
    op.create_index(
        'ix_report_tasks_script_version_id',
        'report_tasks',
        ['script_version_id']
    )

    # Data migration: Set all existing tasks to status='DRAFT'
    # Note: TaskStatus enum uses uppercase values in PostgreSQL
    op.execute(sa.text("""
        UPDATE report_tasks
        SET status = 'DRAFT'::taskstatus
        WHERE status IS NULL
    """))

    # Data migration: Populate script_version_id with latest version of linked script
    # For each task, find the script_version with the highest version number for that script
    connection = op.get_bind()

    # Get all tasks with their script_id
    tasks = connection.execute(sa.text("""
        SELECT id, script_id
        FROM report_tasks
        WHERE script_version_id IS NULL
    """)).fetchall()

    # For each task, find the latest script version
    for task_id, script_id in tasks:
        if script_id:
            # Get the script_version with the highest version number for this script
            latest_version = connection.execute(sa.text("""
                SELECT id
                FROM script_versions
                WHERE script_id = :script_id
                ORDER BY version DESC
                LIMIT 1
            """), {'script_id': script_id}).scalar()

            if latest_version:
                # Update the task with this script_version_id
                connection.execute(sa.text("""
                    UPDATE report_tasks
                    SET script_version_id = :version_id
                    WHERE id = :task_id
                """), {'version_id': latest_version, 'task_id': task_id})

    connection.commit()


def downgrade() -> None:
    """
    Remove approval workflow fields from report_tasks table.
    """
    # Drop index
    op.drop_index('ix_report_tasks_script_version_id', table_name='report_tasks')

    # Drop foreign key constraints
    op.drop_constraint('fk_report_tasks_submitter', 'report_tasks', type_='foreignkey')
    op.drop_constraint('fk_report_tasks_reviewer', 'report_tasks', type_='foreignkey')
    op.drop_constraint('fk_report_tasks_script_version', 'report_tasks', type_='foreignkey')

    # Drop columns in reverse order
    op.drop_column('report_tasks', 'submitted_by')
    op.drop_column('report_tasks', 'submitted_at')
    op.drop_column('report_tasks', 'reviewed_at')
    op.drop_column('report_tasks', 'review_comment')
    op.drop_column('report_tasks', 'reviewer_id')
    op.drop_column('report_tasks', 'script_version_id')
