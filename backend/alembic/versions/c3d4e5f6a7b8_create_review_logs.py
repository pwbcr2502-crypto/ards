"""create review logs

Revision ID: c3d4e5f6a7b8
Revises: b2c3d4e5f6a7
Create Date: 2025-12-11 10:02:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c3d4e5f6a7b8'
down_revision = 'b2c3d4e5f6a7'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Create review_logs table to track all review actions on scripts and tasks.
    Supports resource_type: 'script_version', 'task'
    Supports action: 'submit', 'approve', 'reject', 'modified'
    """
    op.create_table(
        'review_logs',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('resource_type', sa.String(50), nullable=False),
        sa.Column('resource_id', sa.Integer(), nullable=False),
        sa.Column('action', sa.String(20), nullable=False),
        sa.Column('reviewer_id', sa.Integer(), nullable=True),
        sa.Column('comment', sa.Text(), nullable=True),
        sa.Column('from_status', sa.String(30), nullable=False),
        sa.Column('to_status', sa.String(30), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )

    # Create foreign key constraint to users table
    op.create_foreign_key(
        'fk_review_logs_reviewer',
        'review_logs',
        'users',
        ['reviewer_id'],
        ['id'],
        ondelete='SET NULL'
    )

    # Create composite index on (resource_type, resource_id) for efficient lookup
    op.create_index(
        'ix_review_logs_resource',
        'review_logs',
        ['resource_type', 'resource_id']
    )

    # Create index on reviewer_id for efficient lookup by reviewer
    op.create_index(
        'ix_review_logs_reviewer_id',
        'review_logs',
        ['reviewer_id']
    )

    # Create index on created_at for time-based queries
    op.create_index(
        'ix_review_logs_created_at',
        'review_logs',
        ['created_at']
    )


def downgrade() -> None:
    """
    Drop review_logs table and all associated indexes.
    """
    # Drop indexes
    op.drop_index('ix_review_logs_created_at', table_name='review_logs')
    op.drop_index('ix_review_logs_reviewer_id', table_name='review_logs')
    op.drop_index('ix_review_logs_resource', table_name='review_logs')

    # Drop foreign key constraint
    op.drop_constraint('fk_review_logs_reviewer', 'review_logs', type_='foreignkey')

    # Drop table
    op.drop_table('review_logs')
