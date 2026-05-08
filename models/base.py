import uuid
from sqlalchemy.orm import declarative_base, declarative_mixin, declared_attr
from sqlalchemy import Column, Boolean, DateTime,String

from sqlalchemy.sql import func


Base = declarative_base()

@declarative_mixin
class BaseMixin:
    __abstract__ = True


    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    is_removed = Column(Boolean, server_default="0")
    is_active = Column(Boolean, server_default="1")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    @declared_attr
    def __tablename__(cls):
        name = cls.__name__
        table = ''.join(
            ['_' + c.lower() if c.isupper() else c for c in name]
        ).lstrip('_')
        return f"{table}s"
