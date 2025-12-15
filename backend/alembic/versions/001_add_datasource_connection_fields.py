"""add datasource connection fields

Revision ID: 001
Revises:
Create Date: 2025-12-07 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add connection_status column
    op.add_column('datasources', sa.Column('connection_status', sa.String(length=20), nullable=True))

    # Add last_tested_at column
    op.add_column('datasources', sa.Column('last_tested_at', sa.DateTime(), nullable=True))


def downgrade() -> None:
    # Remove the columns in reverse order
    op.drop_column('datasources', 'last_tested_at')
    op.drop_column('datasources', 'connection_status')
