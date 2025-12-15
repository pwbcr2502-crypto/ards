"""add script version status

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2025-12-11 10:01:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b2c3d4e5f6a7'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Add approval workflow fields to script_versions table.
    Status enum: 'draft', 'pending_review', 'approved', 'rejected', 'disabled'
    """
    # Add status column with default 'draft'
    op.add_column('script_versions',
                  sa.Column('status', sa.String(20), nullable=False, server_default='draft'))

    # Add reviewer_id (foreign key to users)
    op.add_column('script_versions',
                  sa.Column('reviewer_id', sa.Integer(), nullable=True))

    # Add review_comment
    op.add_column('script_versions',
                  sa.Column('review_comment', sa.Text(), nullable=True))

    # Add reviewed_at timestamp
    op.add_column('script_versions',
                  sa.Column('reviewed_at', sa.DateTime(), nullable=True))

    # Add submitted_at timestamp
    op.add_column('script_versions',
                  sa.Column('submitted_at', sa.DateTime(), nullable=True))

    # Add submitted_by (foreign key to users)
    op.add_column('script_versions',
                  sa.Column('submitted_by', sa.Integer(), nullable=True))

    # Create foreign key constraints
    op.create_foreign_key(
        'fk_script_versions_reviewer',
        'script_versions',
        'users',
        ['reviewer_id'],
        ['id'],
        ondelete='SET NULL'
    )

    op.create_foreign_key(
        'fk_script_versions_submitter',
        'script_versions',
        'users',
        ['submitted_by'],
        ['id'],
        ondelete='SET NULL'
    )

    # Create index on status column for faster queries
    op.create_index('ix_script_versions_status', 'script_versions', ['status'])

    # Data migration: Set all existing script_versions to status='draft'
    op.execute(sa.text("""
        UPDATE script_versions
        SET status = 'draft'
        WHERE status IS NULL OR status = ''
    """))


def downgrade() -> None:
    """
    Remove approval workflow fields from script_versions table.
    """
    # Drop index
    op.drop_index('ix_script_versions_status', table_name='script_versions')

    # Drop foreign key constraints
    op.drop_constraint('fk_script_versions_submitter', 'script_versions', type_='foreignkey')
    op.drop_constraint('fk_script_versions_reviewer', 'script_versions', type_='foreignkey')

    # Drop columns in reverse order
    op.drop_column('script_versions', 'submitted_by')
    op.drop_column('script_versions', 'submitted_at')
    op.drop_column('script_versions', 'reviewed_at')
    op.drop_column('script_versions', 'review_comment')
    op.drop_column('script_versions', 'reviewer_id')
    op.drop_column('script_versions', 'status')
