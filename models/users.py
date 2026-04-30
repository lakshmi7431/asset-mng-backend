from sqlalchemy import Column, String, Boolean, ForeignKey,Integer
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql import BINARY
#from sqlalchemy.dialects.postgresql import UUID
import uuid 
from .organizations import Organization

from models.base import Base, BaseMixin
import enum
from sqlalchemy.orm import declarative_base

class UserRole(str, enum.Enum):
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    EMPLOYEE = "employee"



class User(Base, BaseMixin):
    __tablename__ = "users"
    __table_args__ = {"schema": "assetm"}
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    number = Column(String(10), unique=True, nullable=False)
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    password_hash = Column(String(250), nullable=False)
    #print("at user table")
    #role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id", ondelete="SET NULL"))
    #role_id = Column(String(50), ForeignKey("roles.name"))
    role_id = Column(String(36), ForeignKey("assetm.roles.id", ondelete="SET NULL"), nullable=True,name="fk_user_role")
    role = relationship("Role", backref="users")
    

    #organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)
    #organization_id = Column(String(60), ForeignKey("organizations.name"))
    organization_id = Column(String(36), ForeignKey("assetm.organizations.id", ondelete="SET NULL"), nullable=True,name="fk_user_org")
    organization = relationship("Organization", back_populates="users", foreign_keys=[organization_id])

    is_super_user = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

    @property
    def organization_name(self):
        return self.organization.name if self.organization else None

    def __repr__(self):
        return f"<User {self.first_name} {self.last_name} ({self.email})>"
