"""add mail sender management and recipient group usage"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column


# revision identifiers, used by Alembic.
revision = 'ccb8a4d2c3e4'
down_revision = '2e0f66072cd2'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Mail sender table
    op.create_table(
        'mail_senders',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('display_name', sa.String(length=255), nullable=True),
        sa.Column('reply_to', sa.String(length=255), nullable=True),
        sa.Column('smtp_host', sa.String(length=255), nullable=True),
        sa.Column('smtp_port', sa.Integer(), nullable=True),
        sa.Column('smtp_username', sa.String(length=255), nullable=True),
        sa.Column('smtp_password_encrypted', sa.String(length=512), nullable=True),
        sa.Column('use_tls', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('is_default', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column('remark', sa.Text(), nullable=True),
        sa.Column('created_by', sa.Integer(), nullable=True),
        sa.Column('updated_by', sa.Integer(), nullable=True),
        sa.UniqueConstraint('name'),
        sa.UniqueConstraint('email')
    )

    # Recipient group usage
    op.add_column('email_recipient_groups', sa.Column('default_usage', sa.String(length=10), nullable=False, server_default='to'))

    # Task email config -> sender FK
    op.add_column('task_email_configs', sa.Column('mail_sender_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'fk_task_email_configs_mail_sender',
        'task_email_configs',
        'mail_senders',
        ['mail_sender_id'],
        ['id'],
        ondelete='SET NULL'
    )

    # Association table for To/Cc group links
    op.create_table(
        'task_email_config_groups',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email_config_id', sa.Integer(), sa.ForeignKey('task_email_configs.id', ondelete='CASCADE'), nullable=False),
        sa.Column('group_id', sa.Integer(), sa.ForeignKey('email_recipient_groups.id', ondelete='CASCADE'), nullable=False),
        sa.Column('usage', sa.String(length=10), nullable=False, server_default='to'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint('email_config_id', 'group_id', 'usage', name='uq_task_email_group_usage')
    )

    # Backfill existing groups to "to"
    groups_table = table('email_recipient_groups', column('default_usage', sa.String))
    op.execute(groups_table.update().values(default_usage='to'))

    # Backfill existing task email configs into new link table
    connection = op.get_bind()
    try:
        configs = connection.execute(sa.text("""
            SELECT id, recipient_group_id, cc_group_id FROM task_email_configs
        """)).fetchall()
        inserts = []
        for cfg_id, to_gid, cc_gid in configs:
            if to_gid:
                inserts.append({'email_config_id': cfg_id, 'group_id': to_gid, 'usage': 'to'})
            if cc_gid:
                inserts.append({'email_config_id': cfg_id, 'group_id': cc_gid, 'usage': 'cc'})
        if inserts:
            op.bulk_insert(
                table(
                    'task_email_config_groups',
                    column('email_config_id', sa.Integer),
                    column('group_id', sa.Integer),
                    column('usage', sa.String),
                ),
                inserts
            )
    except Exception:
        # If backfill fails, continue without blocking migration
        pass


def downgrade() -> None:
    op.drop_table('task_email_config_groups')
    op.drop_constraint('fk_task_email_configs_mail_sender', 'task_email_configs', type_='foreignkey')
    op.drop_column('task_email_configs', 'mail_sender_id')
    op.drop_column('email_recipient_groups', 'default_usage')
    op.drop_table('mail_senders')
