from typing import Optional, List
#from uuid import UUID
from pydantic import BaseModel, EmailStr,field_serializer
from datetime import datetime,date


class RoleBase(BaseModel):
    name: str


class RoleCreate(RoleBase):
    """
    Schema for creating a role
    organization_id: Optional - if None, creates a global role (SuperAdmin only)
    """
    #organization_id: Optional[str] = None
    organization_name: Optional[str] = None
    # print(organization_id,"at rolecreate schema")

class RoleUpdate(BaseModel):
    """
    Schema for updating a role
    """
    name: Optional[str] = None
    organization_id: Optional[str] = None


class RoleRead(RoleBase):
    id: str
    organization_id: Optional[str] = None
    organization_name: Optional[str] = None 

    model_config = {
        "from_attributes": True
    }


class OrganizationInfo(BaseModel):
    """Organization info for SuperAdmin role display"""
    id: str
    name: str

    model_config = {
        "from_attributes": True
    }


class RoleReadWithOrg(RoleBase):
    """Role with organization details - for SuperAdmin only"""
    id: str
    organizations: List[OrganizationInfo] = []

    model_config = {
        "from_attributes": True
    }


class UserBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    number: str

    role_name:str
    organization_name: str

    is_super_user: Optional[bool] = False
    is_active: Optional[bool] = True
    # print("at userBase")
    model_config = {
        "from_attributes": True
    }


class UserCreate(UserBase):
    password: str
    # print("at user")    

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    number: Optional[str] = None

    role_name: Optional[str] = None
    organization_id: Optional[str] = None
    #organization_name:Optional[str]=None
    is_super_user: Optional[bool] = None
    is_active: Optional[bool] = None
    

class UserRead(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: EmailStr
    number: str

    is_super_user: bool
    is_active: bool

    # store just the role identifier; the nested RoleRead type would expect an object
    # role_id: Optional[str] = None
    role_name: Optional[str] = None
    organization_id: Optional[str] = None
   

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @field_serializer("created_at", "updated_at")
    def serialize_date(self, value):
        return value.date() if value else None  
    #print(organization_id,"at userread schema")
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

class LoginRequest(BaseModel):
    email: EmailStr      
    password: str

    class Config:
        json_schema_extra = {
            "example": {
                "email": "john@example.com",
                "password": "John@1234"
            }
        }
