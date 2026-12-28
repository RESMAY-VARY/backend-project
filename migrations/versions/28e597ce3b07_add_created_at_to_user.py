"""Add created_at to User

Revision ID: 28e597ce3b07
Revises: 2e305eb1b535
Create Date: 2026-12-26 13:05:03.649515

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '28e597ce3b07'
down_revision = '2e305eb1b535'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.add_column(sa.Column('created_at', sa.DateTime(), nullable=True))


def downgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.drop_column('created_at')
