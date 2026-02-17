from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, EmailStr
from datetime import datetime


class RoleBase(BaseModel):
    name: str


class RoleCreate(RoleBase):
    """
    Schema for creating a role
    """
    pass


class RoleUpdate(BaseModel):
    """
    Schema for updating a role
    """
    name: Optional[str] = None


class RoleRead(RoleBase):
    id: UUID

    model_config = {
        "from_attributes": True
    }


class UserBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    number: str

    role_name: Optional[str] = None
    organization_name: Optional[str] = None

    is_super_user: Optional[bool] = False
    is_active: Optional[bool] = True

    model_config = {
        "from_attributes": True
    }


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    number: Optional[str] = None

    role_name: Optional[str] = None
    organization_name: Optional[str] = None

    is_super_user: Optional[bool] = None
    is_active: Optional[bool] = None


class UserRead(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: EmailStr
    number: str

    is_super_user: bool
    is_active: bool

    role: Optional[RoleRead] = None
    organization_name: Optional[str] = None

    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = {
        "from_attributes": True
    }


class UsersList(BaseModel):
    users: List[UserRead]

    model_config = {
        "from_attributes": True
    }


class LoginResponse(BaseModel):
    access_token: str
    token_type: str

    model_config = {
        "from_attributes": True
    }
