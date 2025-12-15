"""add script categorization fields

Revision ID: 9541b12ae17c
Revises: f10c7eda6ec4
Create Date: 2025-12-09 01:28:28.336952

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = '9541b12ae17c'
down_revision = 'f10c7eda6ec4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create ENUM types for PostgreSQL
    report_period_enum = postgresql.ENUM(
        'daily', 'weekly', 'semi_monthly', 'monthly', 'quarterly', 'annual', 'other',
        name='reportperiod',
        create_type=True
    )
    target_department_enum = postgresql.ENUM(
        'business', 'finance', 'compliance', 'risk', 'internal_audit', 'other',
        name='targetdepartment',
        create_type=True
    )

    # Create enum types in database
    report_period_enum.create(op.get_bind(), checkfirst=True)
    target_department_enum.create(op.get_bind(), checkfirst=True)

    # Add columns to scripts table
    op.add_column('scripts', sa.Column('report_period', report_period_enum, nullable=True))
    op.add_column('scripts', sa.Column('target_department', target_department_enum, nullable=True))

    # Create indexes for filtering performance
    op.create_index('ix_scripts_report_period', 'scripts', ['report_period'], unique=False)
    op.create_index('ix_scripts_target_department', 'scripts', ['target_department'], unique=False)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_scripts_target_department', table_name='scripts')
    op.drop_index('ix_scripts_report_period', table_name='scripts')

    # Drop columns
    op.drop_column('scripts', 'target_department')
    op.drop_column('scripts', 'report_period')

    # Drop ENUM types
    sa.Enum(name='targetdepartment').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='reportperiod').drop(op.get_bind(), checkfirst=True)
