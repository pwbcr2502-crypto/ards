"""fix review_logs column names

Revision ID: i9d0e1f2g3h4
Revises: h8c9d0e1f2g3
Create Date: 2025-12-13 21:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'i9d0e1f2g3h4'
down_revision = 'h8c9d0e1f2g3'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Fix review_logs column names to match the model definition.

    Database columns:       Model expects:
    - reviewer_id      ->   actor_id
    - from_status      ->   old_status
    - to_status        ->   new_status
    """
    # Rename columns to match model
    op.alter_column('review_logs', 'reviewer_id', new_column_name='actor_id')
    op.alter_column('review_logs', 'from_status', new_column_name='old_status')
    op.alter_column('review_logs', 'to_status', new_column_name='new_status')

    # Add updated_at column (required by TimestampMixin)
    op.add_column('review_logs', sa.Column('updated_at', sa.DateTime(), nullable=True))

    # Update foreign key constraint name
    op.drop_constraint('fk_review_logs_reviewer', 'review_logs', type_='foreignkey')
    op.create_foreign_key(
        'fk_review_logs_actor',
        'review_logs',
        'users',
        ['actor_id'],
        ['id'],
        ondelete='SET NULL'
    )

    # Update index name
    op.drop_index('ix_review_logs_reviewer_id', table_name='review_logs')
    op.create_index('ix_review_logs_actor_id', 'review_logs', ['actor_id'])


def downgrade() -> None:
    """
    Revert column names back to original.
    """
    # Revert index name
    op.drop_index('ix_review_logs_actor_id', table_name='review_logs')
    op.create_index('ix_review_logs_reviewer_id', 'review_logs', ['reviewer_id'])

    # Revert foreign key constraint name
    op.drop_constraint('fk_review_logs_actor', 'review_logs', type_='foreignkey')
    op.create_foreign_key(
        'fk_review_logs_reviewer',
        'review_logs',
        'users',
        ['reviewer_id'],
        ['id'],
        ondelete='SET NULL'
    )

    # Remove updated_at column
    op.drop_column('review_logs', 'updated_at')

    # Rename columns back to original
    op.alter_column('review_logs', 'actor_id', new_column_name='reviewer_id')
    op.alter_column('review_logs', 'old_status', new_column_name='from_status')
    op.alter_column('review_logs', 'new_status', new_column_name='to_status')
