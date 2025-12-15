"""add mail templates and link to task email config

Revision ID: 002
Revises: 001
Create Date: 2025-12-08 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'mail_templates',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('subject_template', sa.String(length=255), nullable=False),
        sa.Column('body_template', sa.Text(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('updated_by', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name'),
    )
    op.create_index(op.f('ix_mail_templates_id'), 'mail_templates', ['id'], unique=False)
    op.create_index(op.f('ix_mail_templates_name'), 'mail_templates', ['name'], unique=False)

    op.add_column('task_email_configs', sa.Column('mail_template_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'fk_task_email_configs_mail_template',
        'task_email_configs',
        'mail_templates',
        ['mail_template_id'],
        ['id'],
        ondelete='SET NULL'
    )


def downgrade() -> None:
    op.drop_constraint('fk_task_email_configs_mail_template', 'task_email_configs', type_='foreignkey')
    op.drop_column('task_email_configs', 'mail_template_id')
    op.drop_index(op.f('ix_mail_templates_name'), table_name='mail_templates')
    op.drop_index(op.f('ix_mail_templates_id'), table_name='mail_templates')
    op.drop_table('mail_templates')
