from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from models.base import Base, BaseMixin
from sqlalchemy.orm import  Mapped
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from models.inventory import Assets


class Organization(Base, BaseMixin):
    """
    Organization Model

    SuperAdmin creates organizations.
    Each organization can have multiple users (admins + employees).
    """
    __tablename__ = "organizations"
    __table_args__ = {"schema": "assetm"}

    name = Column(String(150), unique=True, nullable=False)

    users = relationship("User",back_populates="organization")
    assets: Mapped[List["Assets"]] = relationship(
        "Assets", back_populates="organization"
    )

    def __repr__(self):
        return f"<Organization {self.name}>"
