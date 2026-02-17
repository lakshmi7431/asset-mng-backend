from sqlalchemy import Column, String
from sqlalchemy.dialects.postgresql import UUID
from models.base import Base, BaseMixin
import uuid

class Role(Base, BaseMixin):
    """
    Simple role table: superadmin, admin, employee
    """
    name = Column(String(50), unique=True, nullable=False)

    def __repr__(self):
        return f"<Role {self.name}>"
