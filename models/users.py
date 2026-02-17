from sqlalchemy import Column, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from models.base import Base, BaseMixin
import enum


class UserRole(str, enum.Enum):
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    EMPLOYEE = "employee"


class User(Base, BaseMixin):
    __tablename__ = "users"

    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    number = Column(String(10), unique=True, nullable=False)

    password_hash = Column(String, nullable=False)

    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id", ondelete="SET NULL"))
    role = relationship("Role", backref="users")

    organization_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)
    organization = relationship("Organization", back_populates="users", foreign_keys=[organization_id])

    is_super_user = Column(Boolean, default=False)

    @property
    def organization_name(self):
        return self.organization.name if self.organization else None

    def __repr__(self):
        return f"<User {self.first_name} {self.last_name} ({self.email})>"
