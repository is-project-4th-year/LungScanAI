"""add gradcam_image_path to ct_scans

Revision ID: add_gradcam_path
Revises: 8a6aa0eb4501
Create Date: 2025-01-12 20:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_gradcam_path'
down_revision = '8a6aa0eb4501'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Check if column already exists (it's in the initial migration for SQLite)
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = [col['name'] for col in inspector.get_columns('ct_scans')]
    
    # Only add column if it doesn't exist
    if 'grad_cam_image_path' not in columns:
        op.add_column('ct_scans', sa.Column('grad_cam_image_path', sa.String(length=500), nullable=True))
    # If it already exists, do nothing (for SQLite where it's in initial migration)


def downgrade() -> None:
    # Check if column exists before trying to drop it
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = [col['name'] for col in inspector.get_columns('ct_scans')]
    
    if 'grad_cam_image_path' in columns:
        op.drop_column('ct_scans', 'grad_cam_image_path')

