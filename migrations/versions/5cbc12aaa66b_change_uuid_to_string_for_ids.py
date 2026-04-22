"""Change UUID to String for IDs

Revision ID: 5cbc12aaa66b
Revises: 
Create Date: 2026-03-07 11:34:25.037095

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision: str = '5cbc12aaa66b'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema - drop all foreign keys before modifying columns."""
    # Get all foreign key constraints that reference the columns we want to drop
    tables_to_clean = {
        'asset_management': ['asset_id'],
        'desktop': ['fk_desktop'],
        'keyboard': ['asset_id'],
        'laptop': ['fk_lap'],
        'laptop_charger': ['fk_lap_charger'],
        'laptop_stand': ['fk_lep_stand'],
        'license': ['license_id'],
        'monitor': ['fk_monitor'],
        'mouse': ['fk_mouse'],
        'network_cables': ['asset_id'],
        'network_switch': ['asset_id'],
        'os': ['os_id'],
        'printer': ['asset_id'],
        'router': ['asset_id'],
        'server': ['asset_id'],
        'users': ['organization_id', 'role_id'],
        'wifi': ['asset_id'],
    }
    
    # Drop ALL foreign keys on these tables (not just specific ones)
    connection = op.get_bind()
    for table_name in tables_to_clean.keys():
        # Get all foreign keys for this table
        result = connection.execute(sa.text(
            f"SELECT CONSTRAINT_NAME FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE "
            f"WHERE TABLE_NAME = '{table_name}' AND TABLE_SCHEMA = 'assetm' "
            f"AND REFERENCED_TABLE_NAME IS NOT NULL"
        ))
        
        for row in result:
            constraint_name = row[0]
            try:
                op.drop_constraint(constraint_name, table_name, type_='foreignkey', schema='assetm')
            except Exception as e:
                print(f"Could not drop {constraint_name} on {table_name}: {e}")
                pass
    
    # Now drop the columns
    op.drop_column('keyboard', 'asset_id', schema='assetm')
    op.drop_column('license', 'license_id', schema='assetm')
    op.drop_column('network_cables', 'asset_id', schema='assetm')
    op.drop_column('network_switch', 'asset_id', schema='assetm')
    op.drop_column('os', 'os_id', schema='assetm')
    op.drop_column('printer', 'asset_id', schema='assetm')
    op.drop_column('router', 'asset_id', schema='assetm')
    op.drop_column('server', 'asset_id', schema='assetm')
    op.drop_column('users', 'organization_id', schema='assetm')
    op.drop_column('users', 'role_id', schema='assetm')
    op.drop_column('wifi', 'asset_id', schema='assetm')
    
    # Add new columns with correct names
    op.add_column('users', sa.Column('fk_user_role', sa.String(length=36), nullable=True), schema='assetm')
    op.add_column('users', sa.Column('fk_user_org', sa.String(length=36), nullable=True), schema='assetm')


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'fk_user_org', schema='assetm')
    op.drop_column('users', 'fk_user_role', schema='assetm')
    op.add_column('users', sa.Column('organization_id', sa.String(36), nullable=True), schema='assetm')
    op.add_column('users', sa.Column('role_id', sa.String(36), nullable=True), schema='assetm')