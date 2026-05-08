from sqlalchemy import Column, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
# from sqlalchemy.dialects.postgresql import UUID
from models.base import Base, BaseMixin
# import uuid

class Role(Base, BaseMixin):
    """
    Role Model - Organization-scoped
    
    Each role belongs to an organization. SuperAdmin can have global roles (org_id=None).
    This allows different organizations to have different roles with the same name.
    """
    __tablename__ = "roles"
    __table_args__ = (
        UniqueConstraint('name', 'organization_id', name='uq_role_name_org'),
        {"schema": "assetm"}
    )
    
    name = Column(String(50), nullable=False)
    organization_id = Column(
        String(36),
        ForeignKey("assetm.organizations.id", ondelete="CASCADE"),
        nullable=True  # None for global/superadmin roles
    )
    
    organization = relationship("Organization", backref="roles")

    def __repr__(self):
        return f"<Role {self.name} (org_id: {self.organization_id})>"
