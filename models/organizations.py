from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from models.base import Base, BaseMixin


class Organization(Base, BaseMixin):
    """
    Organization Model

    SuperAdmin creates organizations.
    Each organization can have multiple users (admins + employees).
    """

    name = Column(String(150), unique=True, nullable=False)

    users = relationship("User",back_populates="organization")

    def __repr__(self):
        return f"<Organization {self.name}>"
