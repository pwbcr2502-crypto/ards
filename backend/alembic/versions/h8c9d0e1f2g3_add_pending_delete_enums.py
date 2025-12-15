"""add pending_delete enums

Revision ID: h8c9d0e1f2g3
Revises: g7b8c9d0e1f2
Create Date: 2025-12-13 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'h8c9d0e1f2g3'
down_revision = 'g7b8c9d0e1f2'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Add new enum values for soft delete functionality:
    - TaskStatus: PENDING_DELETE
    - ReviewAction: REQUEST_DELETE, APPROVE_DELETE (if enum exists)
    """
    # Add PENDING_DELETE to taskstatus enum (already exists as enum type)
    op.execute("ALTER TYPE taskstatus ADD VALUE IF NOT EXISTS 'PENDING_DELETE'")

    # Check if reviewaction enum type exists, if not we'll create it and migrate
    connection = op.get_bind()
    result = connection.execute(
        sa.text("SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'reviewaction')")
    ).scalar()

    if result:
        # Enum type exists, add new values
        op.execute("ALTER TYPE reviewaction ADD VALUE IF NOT EXISTS 'REQUEST_DELETE'")
        op.execute("ALTER TYPE reviewaction ADD VALUE IF NOT EXISTS 'APPROVE_DELETE'")
    else:
        # Enum type doesn't exist yet - review_logs table uses String columns
        # Create the enum type with all values
        op.execute("""
            CREATE TYPE reviewaction AS ENUM (
                'submit', 'approve', 'reject', 'request_delete', 'approve_delete'
            )
        """)
        op.execute("""
            CREATE TYPE resourcetype AS ENUM ('script_version', 'task')
        """)

        # Alter review_logs table columns to use enum types
        # First convert action column
        op.execute("""
            ALTER TABLE review_logs
            ALTER COLUMN action TYPE reviewaction
            USING action::reviewaction
        """)

        # Then convert resource_type column
        op.execute("""
            ALTER TABLE review_logs
            ALTER COLUMN resource_type TYPE resourcetype
            USING resource_type::resourcetype
        """)


def downgrade() -> None:
    """
    Note: PostgreSQL does not support removing values from enums.
    To truly downgrade, you would need to:
    1. Create a new enum type without the new values
    2. Alter columns to use the new type
    3. Drop the old type
    4. Rename the new type to the old name

    This is complex and rarely needed, so we leave this as a no-op.
    The enum values will remain but won't be used if you downgrade the code.
    """
    pass
