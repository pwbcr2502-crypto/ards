"""add executor role

Revision ID: e5f6a7b8c9d0
Revises: d4e5f6a7b8c9
Create Date: 2025-12-11 15:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column
from datetime import datetime


# revision identifiers, used by Alembic.
revision = 'e5f6a7b8c9d0'
down_revision = 'd4e5f6a7b8c9'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Add executor role to roles table."""
    connection = op.get_bind()

    # Check if executor role already exists
    existing = connection.execute(
        sa.text("SELECT id FROM roles WHERE name = 'executor' LIMIT 1")
    ).scalar()

    if not existing:
        now = datetime.utcnow()
        roles_table = table(
            'roles',
            column('name', sa.String),
            column('description', sa.String),
            column('created_at', sa.DateTime),
            column('updated_at', sa.DateTime),
        )
        op.bulk_insert(roles_table, [{
            'name': 'executor',
            'description': 'Can execute approved and active tasks, view task details and execution history (read-only)',
            'created_at': now,
            'updated_at': now
        }])


def downgrade() -> None:
    """Remove executor role."""
    connection = op.get_bind()

    # Get executor role id
    executor_role = connection.execute(
        sa.text("SELECT id FROM roles WHERE name = 'executor' LIMIT 1")
    ).scalar()

    if executor_role:
        # Delete user_roles associations first
        connection.execute(sa.text(
            "DELETE FROM user_roles WHERE role_id = :role_id"
        ), {'role_id': executor_role})

        # Delete the role
        connection.execute(sa.text(
            "DELETE FROM roles WHERE id = :role_id"
        ), {'role_id': executor_role})
