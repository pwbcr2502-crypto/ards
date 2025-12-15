"""add role_menus

Revision ID: f6a7b8c9d0e1
Revises: e5f6a7b8c9d0
Create Date: 2025-12-11 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column
from datetime import datetime


# revision identifiers, used by Alembic.
revision = 'f6a7b8c9d0e1'
down_revision = 'e5f6a7b8c9d0'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create role_menus table and seed default permissions."""

    # Create role_menus table
    op.create_table(
        'role_menus',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('role_id', sa.Integer(), nullable=False),
        sa.Column('menu_key', sa.String(length=100), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['role_id'], ['roles.id'], ondelete='CASCADE')
    )

    # Create index on role_id
    op.create_index('idx_role_menus_role_id', 'role_menus', ['role_id'])

    # Create unique constraint on role_id + menu_key
    op.create_unique_constraint('uq_role_menus_role_menu', 'role_menus', ['role_id', 'menu_key'])

    # Seed default menu permissions
    connection = op.get_bind()

    # Get role IDs
    admin_role = connection.execute(
        sa.text("SELECT id FROM roles WHERE name = 'admin' LIMIT 1")
    ).scalar()

    reviewer_role = connection.execute(
        sa.text("SELECT id FROM roles WHERE name = 'reviewer' LIMIT 1")
    ).scalar()

    operator_role = connection.execute(
        sa.text("SELECT id FROM roles WHERE name = 'operator' LIMIT 1")
    ).scalar()

    executor_role = connection.execute(
        sa.text("SELECT id FROM roles WHERE name = 'executor' LIMIT 1")
    ).scalar()

    # Prepare role_menus table for bulk insert
    role_menus_table = table(
        'role_menus',
        column('role_id', sa.Integer),
        column('menu_key', sa.String),
        column('created_at', sa.DateTime),
        column('updated_at', sa.DateTime),
    )

    now = datetime.utcnow()
    role_menus_data = []

    # Admin menus (ALL)
    if admin_role:
        admin_menus = [
            'dashboard',
            'development',
            'development.scripts',
            'development.tasks',
            'development.datasources',
            'review-center',
            'review-center.script-review',
            'review-center.task-review',
            'executions',
            'mail-management',
            'mail-management.recipients',
            'mail-management.recipient-groups',
            'mail-management.mail-senders',
            'mail-management.mail-templates',
            'user-management',
            'user-management.users',
            'user-management.roles',
            'settings'
        ]
        for menu_key in admin_menus:
            role_menus_data.append({
                'role_id': admin_role,
                'menu_key': menu_key,
                'created_at': now,
                'updated_at': now
            })

    # Reviewer menus
    if reviewer_role:
        reviewer_menus = [
            'dashboard',
            'review-center',
            'review-center.script-review',
            'review-center.task-review',
            'executions',
            'mail-management',
            'mail-management.recipients',
            'mail-management.recipient-groups',
            'mail-management.mail-senders',
            'mail-management.mail-templates'
        ]
        for menu_key in reviewer_menus:
            role_menus_data.append({
                'role_id': reviewer_role,
                'menu_key': menu_key,
                'created_at': now,
                'updated_at': now
            })

    # Operator menus
    if operator_role:
        operator_menus = [
            'dashboard',
            'development',
            'development.scripts',
            'development.tasks',
            'development.datasources',
            'executions',
            'mail-management',
            'mail-management.recipients',
            'mail-management.recipient-groups',
            'mail-management.mail-senders',
            'mail-management.mail-templates'
        ]
        for menu_key in operator_menus:
            role_menus_data.append({
                'role_id': operator_role,
                'menu_key': menu_key,
                'created_at': now,
                'updated_at': now
            })

    # Executor menus
    if executor_role:
        executor_menus = [
            'dashboard',
            'executions'
        ]
        for menu_key in executor_menus:
            role_menus_data.append({
                'role_id': executor_role,
                'menu_key': menu_key,
                'created_at': now,
                'updated_at': now
            })

    # Insert all role menu permissions
    if role_menus_data:
        op.bulk_insert(role_menus_table, role_menus_data)


def downgrade() -> None:
    """Drop role_menus table."""
    # Drop index
    op.drop_index('idx_role_menus_role_id', table_name='role_menus')

    # Drop unique constraint
    op.drop_constraint('uq_role_menus_role_menu', 'role_menus', type_='unique')

    # Drop table (will cascade delete all data)
    op.drop_table('role_menus')
