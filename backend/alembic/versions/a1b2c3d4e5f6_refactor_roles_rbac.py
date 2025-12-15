"""refactor roles rbac

Revision ID: a1b2c3d4e5f6
Revises: ccb8a4d2c3e4
Create Date: 2025-12-11 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column
from datetime import datetime


# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = 'ccb8a4d2c3e4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    """
    Refactor RoleType enum from (ADMIN, DEVELOPER, VIEWER) to (OPERATOR, REVIEWER, ADMIN)
    Using VARCHAR instead of PostgreSQL ENUM for easier migrations.
    """
    connection = op.get_bind()

    # Step 1: Check if there's existing data in roles table
    existing_roles = connection.execute(sa.text("SELECT COUNT(*) FROM roles")).scalar()

    if existing_roles > 0:
        # Has data - need to migrate
        # Add new VARCHAR column
        op.add_column('roles', sa.Column('name_new', sa.String(20), nullable=True))

        # Map old enum values (uppercase) to new values (lowercase)
        op.execute(sa.text("""
            UPDATE roles
            SET name_new = CASE
                WHEN name::text = 'ADMIN' THEN 'admin'
                WHEN name::text = 'DEVELOPER' THEN 'operator'
                WHEN name::text = 'VIEWER' THEN 'operator'
                ELSE 'operator'
            END
        """))

        # Drop unique constraint on name if exists
        try:
            op.drop_constraint('roles_name_key', 'roles', type_='unique')
        except:
            pass

        # Drop old enum column
        op.drop_column('roles', 'name')

        # Rename new column
        op.alter_column('roles', 'name_new', new_column_name='name', nullable=False)
    else:
        # No data - just change column type
        # Drop unique constraint first
        try:
            op.drop_constraint('roles_name_key', 'roles', type_='unique')
        except:
            pass

        # Drop old enum column
        op.drop_column('roles', 'name')

        # Add new VARCHAR column
        op.add_column('roles', sa.Column('name', sa.String(20), nullable=False, server_default='operator'))

    # Add unique constraint
    op.create_unique_constraint('uq_roles_name', 'roles', ['name'])

    # Drop the old enum type
    op.execute(sa.text("DROP TYPE IF EXISTS roletype CASCADE"))

    # Step 2: Insert the three new roles
    existing_role_names = connection.execute(sa.text("SELECT name FROM roles")).fetchall()
    existing_names = {row[0] for row in existing_role_names}

    now = datetime.utcnow()
    roles_to_add = []

    if 'operator' not in existing_names:
        roles_to_add.append({
            'name': 'operator',
            'description': 'Can create and manage report tasks and scripts',
            'created_at': now,
            'updated_at': now
        })
    if 'reviewer' not in existing_names:
        roles_to_add.append({
            'name': 'reviewer',
            'description': 'Can review and approve scripts and tasks',
            'created_at': now,
            'updated_at': now
        })
    if 'admin' not in existing_names:
        roles_to_add.append({
            'name': 'admin',
            'description': 'Full system access',
            'created_at': now,
            'updated_at': now
        })

    if roles_to_add:
        roles_table = table(
            'roles',
            column('name', sa.String),
            column('description', sa.String),
            column('created_at', sa.DateTime),
            column('updated_at', sa.DateTime),
        )
        op.bulk_insert(roles_table, roles_to_add)

    # Step 3: Ensure all existing users have at least OPERATOR role
    users_without_roles = connection.execute(sa.text("""
        SELECT u.id
        FROM users u
        LEFT JOIN user_roles ur ON u.id = ur.user_id
        WHERE ur.user_id IS NULL
    """)).fetchall()

    if users_without_roles:
        operator_role_id = connection.execute(sa.text(
            "SELECT id FROM roles WHERE name = 'operator' LIMIT 1"
        )).scalar()

        if operator_role_id:
            for (user_id,) in users_without_roles:
                connection.execute(sa.text(
                    "INSERT INTO user_roles (user_id, role_id) VALUES (:user_id, :role_id)"
                ), {'user_id': user_id, 'role_id': operator_role_id})


def downgrade() -> None:
    """
    Revert to old PostgreSQL ENUM type
    """
    connection = op.get_bind()

    # Create old enum type
    op.execute(sa.text("CREATE TYPE roletype AS ENUM ('ADMIN', 'DEVELOPER', 'VIEWER')"))

    # Add temporary column with enum type
    op.add_column('roles', sa.Column('name_old', sa.Enum('ADMIN', 'DEVELOPER', 'VIEWER', name='roletype'), nullable=True))

    # Map new values back to old enum
    op.execute(sa.text("""
        UPDATE roles
        SET name_old = CASE
            WHEN name = 'admin' THEN 'ADMIN'::roletype
            WHEN name = 'operator' THEN 'DEVELOPER'::roletype
            WHEN name = 'reviewer' THEN 'DEVELOPER'::roletype
            ELSE 'DEVELOPER'::roletype
        END
    """))

    # Drop constraints and columns
    try:
        op.drop_constraint('uq_roles_name', 'roles', type_='unique')
    except:
        pass

    op.drop_column('roles', 'name')
    op.alter_column('roles', 'name_old', new_column_name='name', nullable=False)

    # Add unique constraint back
    op.create_unique_constraint('roles_name_key', 'roles', ['name'])

    # Clean up: delete reviewer role and reassign users
    reviewer_role = connection.execute(sa.text(
        "SELECT id FROM roles WHERE name = 'reviewer' LIMIT 1"
    )).scalar()

    if reviewer_role:
        developer_role = connection.execute(sa.text(
            "SELECT id FROM roles WHERE name = 'DEVELOPER' LIMIT 1"
        )).scalar()

        if developer_role:
            connection.execute(sa.text("""
                UPDATE user_roles SET role_id = :dev_id WHERE role_id = :rev_id
            """), {'dev_id': developer_role, 'rev_id': reviewer_role})

        connection.execute(sa.text("DELETE FROM roles WHERE name = 'reviewer'"))
