from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel
from datetime import datetime


class OrganizationBase(BaseModel):
    name: str


class OrganizationCreate(OrganizationBase):
    """Schema for creating an organization"""
    pass  


class OrganizationUpdate(BaseModel):
    """Schema for updating an organization"""
    name: Optional[str] = None
    is_active: Optional[bool] = None


class OrganizationRead(OrganizationBase):
    id: UUID
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class OrganizationsList(BaseModel):
    organizations: List[OrganizationRead]
