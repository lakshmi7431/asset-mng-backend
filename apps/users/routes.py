from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from uuid import UUID
from typing import List

from utils.schemas import BaseResponseSchema, BaseResponseListSchema
from constants.enums import StatusType

from settings.db import get_db

from apps.users.services import (
    create_user, get_user, get_users, update_user, delete_user,
    create_role, get_role, get_roles, update_role, delete_role, authenticate_user
)

from apps.users.schemas import UserCreate, UserUpdate, UserRead, RoleCreate, RoleUpdate, RoleRead,LoginResponse

from apps.users.dependencies import get_current_user, superadmin_only, admin_or_superadmin_required

from models.users import User

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# ------------------- USER ENDPOINTS -------------------


@router.post("/login", response_model=LoginResponse, summary="User Login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    token_data = await authenticate_user(db, form_data.username, form_data.password)
    return token_data




# ------------------- ROLE ENDPOINTS -------------------

@router.post("/roles", response_model=BaseResponseSchema[RoleRead], summary="Create Role (SuperAdmin Only)")
async def create_role_endpoint(
    role_in: RoleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(superadmin_only())
):
    role = await create_role(db, role_in)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Role created successfully",
        data=role
    )


@router.get("/roles", response_model=BaseResponseListSchema[RoleRead], summary="List Roles")
async def list_roles_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    roles = await get_roles(db)
    return BaseResponseListSchema(
        status=StatusType.SUCCESS,
        message="Roles have been successfully retrieved",
        data=roles
    )


@router.get("/roles/{role_id}", response_model=BaseResponseSchema[RoleRead], summary="Get Role By ID")
async def get_role_endpoint(
    role_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    role = await get_role(role_id, db)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Role has been successfully retrieved",
        data=role
    )


@router.patch("/roles/{role_id}", response_model=BaseResponseSchema[RoleRead], summary="Update Role (SuperAdmin Only)")
async def update_role_endpoint(
    role_id: UUID,
    role_in: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(superadmin_only())
):
    updated_role = await update_role(db, role_id, role_in)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Role updated successfully",
        data=updated_role
    )


@router.delete("/roles/{role_id}", response_model=BaseResponseSchema[None], summary="Delete Role (SuperAdmin Only)")
async def delete_role_endpoint(
    role_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(superadmin_only())
):
    await delete_role(db, role_id)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Role deleted successfully",
        data=None
    )





@router.post("/", response_model=BaseResponseSchema[UserRead], summary="Create User")
async def create_user_endpoint(
    user_in: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    user = await create_user(db, user_in, current_user)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="User Created Successfully",
        data=user
    )


@router.get("/", response_model=BaseResponseListSchema[UserRead], summary="List Users")
async def list_users_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    users = await get_users(db, current_user)
    return BaseResponseListSchema(
        status=StatusType.SUCCESS,
        message="Users have been successfully retrieved",
        data=users
    )


@router.get("/{user_id}", response_model=BaseResponseSchema[UserRead], summary="Get User By ID")
async def get_user_endpoint(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    user = await get_user(db, user_id)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="User data have been successfully retrieved",
        data=user
    )


@router.patch("/{user_id}", response_model=BaseResponseSchema[UserRead], summary="Update User")
async def update_user_endpoint(
    user_id: UUID,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    updated_user = await update_user(db, user_id, user_in, current_user)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Successfully updated the user details",
        data=updated_user
    )


@router.delete("/{user_id}", response_model=BaseResponseSchema[None], summary="Delete User")
async def delete_user_endpoint(
    user_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    await delete_user(db, user_id, current_user)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="User deleted successfully",
        data=None
    )

