"""merge all branches

Revision ID: 2e0f66072cd2
Revises: 003, 9541b12ae17c
Create Date: 2025-12-09 11:52:51.975354

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '2e0f66072cd2'
down_revision = ('003', '9541b12ae17c')
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
