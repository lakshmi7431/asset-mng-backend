"""Add organization_id to roles table and create unique constraint

Revision ID: add_org_to_roles
Revises: cf66b4676101
Create Date: 2026-04-28 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'add_org_to_roles'
down_revision: Union[str, Sequence[str], None] = 'cf66b4676101'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema - Add organization_id to roles."""
    # Add organization_id column to roles table
    op.add_column(
        'roles',
        sa.Column('organization_id', sa.String(36), nullable=True),
        schema='assetm'
    )
    
    # Create foreign key constraint to organizations table
    op.create_foreign_key(
        'fk_role_organization',
        'roles',
        'organizations',
        ['organization_id'],
        ['id'],
        source_schema='assetm',
        referent_schema='assetm',
        ondelete='CASCADE'
    )
    
    # Create unique constraint on (name, organization_id)
    op.create_unique_constraint(
        'uq_role_name_org',
        'roles',
        ['name', 'organization_id'],
        schema='assetm'
    )
    
    # Drop the old unique constraint on name only
    op.drop_constraint('roles_name_key', 'roles', schema='assetm', type_='unique')


def downgrade() -> None:
    """Downgrade schema - Remove organization_id from roles."""
    # Recreate the unique constraint on name only
    op.create_unique_constraint(
        'roles_name_key',
        'roles',
        ['name'],
        schema='assetm'
    )
    
    # Drop the unique constraint on (name, organization_id)
    op.drop_constraint('uq_role_name_org', 'roles', schema='assetm', type_='unique')
    
    # Drop foreign key
    op.drop_constraint('fk_role_organization', 'roles', schema='assetm', type_='foreignkey')
    
    # Remove organization_id column
    op.drop_column('roles', 'organization_id', schema='assetm')
