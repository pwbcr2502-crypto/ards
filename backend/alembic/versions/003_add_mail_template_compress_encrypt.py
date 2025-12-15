"""add compress/encrypt fields for mail templates and task email config

Revision ID: 003
Revises: 002
Create Date: 2025-12-08 13:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column('mail_templates', sa.Column('compress_enabled', sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column('mail_templates', sa.Column('compress_format', sa.String(length=10), server_default='zip', nullable=False))
    op.add_column('mail_templates', sa.Column('encrypt_enabled', sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column('mail_templates', sa.Column('encrypt_password', sa.String(length=255), nullable=True))
    op.add_column('mail_templates', sa.Column('encrypt_hint', sa.String(length=255), nullable=True))

    op.add_column('task_email_configs', sa.Column('compress_override', sa.Boolean(), nullable=True))
    op.add_column('task_email_configs', sa.Column('encrypt_override', sa.Boolean(), nullable=True))
    op.add_column('task_email_configs', sa.Column('encrypt_password_override', sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column('task_email_configs', 'encrypt_password_override')
    op.drop_column('task_email_configs', 'encrypt_override')
    op.drop_column('task_email_configs', 'compress_override')

    op.drop_column('mail_templates', 'encrypt_hint')
    op.drop_column('mail_templates', 'encrypt_password')
    op.drop_column('mail_templates', 'encrypt_enabled')
    op.drop_column('mail_templates', 'compress_format')
    op.drop_column('mail_templates', 'compress_enabled')
