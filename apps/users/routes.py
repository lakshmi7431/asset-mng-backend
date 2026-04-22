# from fastapi import APIRouter, Depends,Request,HTTPException
# from fastapi.security import OAuth2PasswordRequestForm
# from sqlalchemy.orm import Session
# from uuid import UUID
# from typing import List

# # from fastapi import APIRouter, Depends, Request   
# # from sqlalchemy.orm import Session

# # from settings.db import get_db
# from apps.users.schemas import LoginRequest, LoginResponse   
# from apps.users.services import verify_user               
# from .auth import create_access_token                  

# from services.email_services import send_login_notification
# #from .services import get_assets as fetch_assets_from_db
# from utils.schemas import BaseResponseSchema, BaseResponseListSchema
# from constants.enums import StatusType
# from settings.db import get_db
# from apps.users.services import (
#     create_user, get_user, get_users, update_user, delete_user,
#     create_role, get_role, get_roles, update_role, delete_role, authenticate_user
# )
# from apps.users.schemas import UserCreate, UserUpdate, UserRead, RoleCreate, RoleUpdate, RoleRead,LoginResponse
# from apps.users.dependencies import get_current_user, superadmin_only, admin_or_superadmin_required,admin_only
# # from models.users import User
# # from models.roles import Role
# from models import *

# router = APIRouter(
#     prefix="/users",
#     tags=["Users"]
# )




# # @router.post("/login", response_model=LoginResponse, summary="User Login")
# # async def login(
# #     form_data: OAuth2PasswordRequestForm = Depends(),
# #     db: Session = Depends(get_db)
# # ):  
# #     token_data = await authenticate_user(db, form_data.username, form_data.password)
# #     #print(token_data,"at login")
# #     return token_data
     
# # apps/users/routes.py
# # Your existing file — only ADD the highlighted parts



# @router.post("/login", summary="user_login")
# async def login(
#     request: Request,
#     form_data: OAuth2PasswordRequestForm = Depends(),
#     db: Session = Depends(get_db)
# ):  

#     user = verify_user(db, form_data.username, form_data.password)
    
#     access_token = create_access_token({"sub": user.email, "role": user.role.name if user.role else None})

#     # ip_address = request.headers.get("x-forwarded-for") or request.client.host or "Unknown"
#     # browser = request.headers.get("user-agent", "Unknown Browser")

#     # await send_login_notification(
#     #     user_name=user.first_name,
#     #     to_email=user.email,
#     #     ip_address=ip_address,
#     #     browser=browser
#     # )
    
#     return {
#     "access_token": access_token,   # ← must be at TOP LEVEL for Swagger
#     "token_type": "bearer",
#     "status": "success",
#     "message": "Login successful",
#     "data": {
#         "user": {"email": user.email}
#     }
# }

#     # return {
#     #     "status": "success",
#     #     "message": "Login successful",
#     #     "data": {
#     #         "token": token,
#     #         "user": {
#     #             "email": user.email
#     #         }
#     #     }
#     # }



# @router.post("/roles", response_model=BaseResponseSchema[RoleRead], summary="Create Role (SuperAdmin Only)")
# async def create_role_endpoint(
#     role_in: RoleCreate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(superadmin_only())
# ):
#     role = await create_role(db, role_in)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="Role created successfully",
#         data=role
#     )


# @router.get("/roles", response_model=BaseResponseListSchema[RoleRead], summary="List Roles")
# async def list_roles_endpoint(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     roles = await get_roles(db)
#     return BaseResponseListSchema(
#         status=StatusType.SUCCESS,
#         message="Roles have been successfully retrieved",
#         data=roles
#     )


# @router.get("/roles/{role_id}", response_model=BaseResponseSchema[RoleRead], summary="Get Role By ID")
# async def get_role_endpoint(
#     role_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):  
#     role = await get_role(role_id, db)
    
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="Role has been successfully retrieved",
#         data=role
#     )


# @router.patch("/roles/{role_id}", response_model=BaseResponseSchema[RoleRead], summary="Update Role (SuperAdmin Only)")
# async def update_role_endpoint(
#     role_id: UUID,
#     role_in: RoleUpdate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(superadmin_only())
# ):
#     updated_role = await update_role(db, role_id, role_in)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="Role updated successfully",
#         data=updated_role
#     )


# @router.delete("/roles/{role_id}", response_model=BaseResponseSchema[None], summary="Delete Role (SuperAdmin Only)")
# async def delete_role_endpoint(
#     role_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(superadmin_only())
# ):   
#     #print(role_id)   
#     await delete_role(db, role_id)
#     # print(db,"data")
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="Role deleted successfully",
#         data=None
#     )





# @router.post("/", response_model=BaseResponseSchema[UserRead], summary="Create User")
# async def create_user_endpoint(
#     user_in: UserCreate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     user = await create_user(db, user_in,current_user)
#     print(user)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
       
#         message="User Created Successfully",
#         data=user
#     )




# @router.get("/", response_model=BaseResponseListSchema[UserRead], summary="List Users")
# async def list_users_endpoint(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     users = await get_users(db, current_user)
#     return BaseResponseListSchema(
#         status=StatusType.SUCCESS,
#         message="Users have been successfully retrieved",
#         data=users
#     )


# @router.get("/{user_id}", response_model=BaseResponseSchema[UserRead], summary="Get User By ID")
# async def get_user_endpoint(
#     user_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     user = await get_user(db, user_id)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="User data have been successfully retrieved",
#         data=user
#     )


# @router.patch("/{user_id}", response_model=BaseResponseSchema[UserRead], summary="Update User")
# async def update_user_endpoint(
#     user_id: UUID,
#     user_in: UserUpdate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     updated_user = await update_user(db, user_id, user_in, current_user)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="Successfully updated the user details",
#         data=updated_user
#     )


# @router.delete("/{user_id}", response_model=BaseResponseSchema[None], summary="Delete User")
# async def delete_user_endpoint(
#     user_id: UUID,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     await delete_user(db, user_id, current_user)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="User deleted successfully",
#         data=None
#     )

# from .security import hash_password

# # @router.post("/register")
# # def register(data: UserCreate, db: Session = Depends(get_db)):
# #     role = db.query(Role).filter(Role.name == data.role_name).first()
# #     if not role:
# #         raise HTTPException(status_code=400, detail="Role not found")
# #     org=db.query(Organization).filter(Organization.name == data.organization_name).first()
# #     if not org:
# #         raise HTTPException(status_code=400, detail="organization not found")
# #     user = User(
# #     first_name=data.first_name,
# #     last_name=data.last_name,
# #     number=data.number,
# #     role_id=role.id,
# #     organization_id=org.id,
# #     email=data.email,
# #     password_hash=hash_password(data.password),
# #     is_super_user=data.is_super_user,
# #     is_active=data.is_active
# #     )
   
# #     db.add(user)
# #     db.commit()
# #     return user

# @router.post("/register")
# def register(data: UserCreate, db: Session = Depends(get_db)):
#     print(f"Received data: {data}")  # ← See all incoming data
#     print(f"Organization name: {data.organization_name}")  # ← Check this specifically
    
#     role = db.query(Role).filter(Role.name == data.role_name).first()
#     if not role:
#         raise HTTPException(status_code=400, detail="Role not found")
    
#     org = db.query(Organization).filter(Organization.name == data.organization_name).first()
#     print(f"Found organization: {org}")  # ← Does it exist?
    
#     if not org:
#         raise HTTPException(status_code=400, detail="organization not found")
    
#     user = User(
#         first_name=data.first_name,
#         last_name=data.last_name,
#         number=data.number,
#         role_id=role.id,
#         organization_id=org.id,  # ← This should work now
#         email=data.email,
#         password_hash=hash_password(data.password),
#         is_super_user=data.is_super_user,
#         is_active=data.is_active
#     )
#     db.add(user)
#     db.commit()
#     return user

from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Any, List
from models import *

from apps.users.schemas import (
    LoginRequest,
    LoginResponse,
    UserCreate,
    UserUpdate,
    UserRead,
    RoleCreate,
    RoleUpdate,
    RoleRead,
)
from apps.users.services import (
    verify_user,
    create_user,
    get_user,
    get_users,
    update_user,
    delete_user,
    create_role,
    get_role,
    get_roles,
    update_role,
    delete_role,
    authenticate_user,
)
from .auth import create_access_token

from services.email_services import send_login_notification
from utils.schemas import BaseResponseSchema, BaseResponseListSchema
from constants.enums import StatusType
from settings.db import get_db
from apps.users.dependencies import (
    get_current_user,
    superadmin_only,
    admin_or_superadmin_required,
    admin_only,
)
from .security import hash_password

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/login", summary="user_login")
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = verify_user(db, form_data.username, form_data.password)

    access_token = create_access_token(
        {"sub": user.email, "role": user.role.name if user.role else None,"org_id": user.organization_id }
    )

    # optional notification logic omitted...
    print(user,"at the")
    return {
        "access_token": access_token,  # must be at top level for docs
        "token_type": "bearer",
        "status": "success",
        "message": "Login successful",
        "data": {"user": {"email": user.email}},
    }


@router.post(
    "/roles",
    response_model=BaseResponseSchema[RoleRead],
    summary="Create Role (SuperAdmin Only)",
)
async def create_role_endpoint(
    role_in: RoleCreate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(superadmin_only()),
):
    role = await create_role(db, role_in)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Role created successfully",
        data=role,
    )


@router.get(
    "/roles",
    response_model=BaseResponseListSchema[RoleRead],
    summary="List Roles",
)
async def list_roles_endpoint(
    db: Session = Depends(get_db),
    current_user: Any = Depends(admin_or_superadmin_required()),
):
    roles = await get_roles(db)
    return BaseResponseListSchema(
        status=StatusType.SUCCESS,
        message="Roles have been successfully retrieved",
        data=roles,
    )


@router.get(
    "/roles/{role_id}",
    response_model=BaseResponseSchema[RoleRead],
    summary="Get Role By ID",
)
async def get_role_endpoint(
    role_id: str,  # string, not SQLAlchemy UUID
    db: Session = Depends(get_db),
    current_user: Any = Depends(admin_or_superadmin_required())):
# ):admin_or_superadmin_required()
    role = await get_role(role_id, db)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Role has been successfully retrieved",
        data=role,
    )

@router.get("/me", response_model=BaseResponseSchema[UserRead])
async def get_me(
    db: Session = Depends(get_db),
    current_user: Any = Depends(get_current_user),  # already full user object
):
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="User retrieved successfully",
        data=current_user, )

# @router.patch(
#     "/roles/{role_id}",
#     response_model=BaseResponseSchema[RoleRead],
#     summary="Update Role (SuperAdmin Only)",
# )
# async def update_role_endpoint(
#     role_id: str,
#     role_in: RoleUpdate,
#     db: Session = Depends(get_db),
#     current_user: Any = Depends(superadmin_only()),
# ):
#     updated_role = await update_role(db, role_id, role_in)
#     print(updated_role,"at patch route")
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="Role updated successfully",
#         data=updated_role,
#     )


# @router.delete(
#     "/roles/{role_id}",
#     response_model=BaseResponseSchema[None],
#     summary="Delete Role (SuperAdmin Only)",
# )
# async def delete_role_endpoint(
#     role_id: str,
#     db: Session = Depends(get_db),
#     current_user: Any = Depends(superadmin_only()),
# ):
#     await delete_role(db, role_id)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message="Role deleted successfully",
#         data=None,
#     )


@router.post(
    "/",
    response_model=BaseResponseSchema[UserRead],
    summary="Create Users",
)
async def create_user_endpoint(
    user_in: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required()),
):
    user = await create_user(db, user_in, current_user)
    # print(user)
    print(user,"at the create user endpoint")
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="User Created Successfully",
        data=user,
    )


@router.get(
    "/",
    response_model=BaseResponseListSchema[UserRead],
    summary="List Users",
)
async def list_users_endpoint(
    db: Session = Depends(get_db),
    current_user: Any = Depends(admin_or_superadmin_required()),
):
    users = await get_users(db, current_user)
    return BaseResponseListSchema(
        status=StatusType.SUCCESS,
        message="Users have been successfully retrieved",
        data=users,
    )


@router.get(
    "/{user_id}",
    response_model=BaseResponseSchema[UserRead],
    summary="Get User By ID",
)
async def get_user_endpoint(
    user_id: str,  # string, not UUID type
    db: Session = Depends(get_db),
    current_user: Any = Depends(admin_or_superadmin_required()),
):
    user = await get_user(db, user_id)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="User data have been successfully retrieved",
        data=user,
    )


@router.patch(
    "/{user_id}",
    response_model=BaseResponseSchema[UserRead],
    summary="Update User",
)

async def update_user_endpoint(
    user_id: str,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: Any = Depends(admin_or_superadmin_required()),
):  
    #print("before")
    updated_user = await update_user(db, user_id, user_in, current_user)
    #print("after update_user_at_patch ")
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Successfully updated the user details",
        data=updated_user,
    )


@router.delete(
    "/{user_id}",
    response_model=BaseResponseSchema[None],
    summary="Delete User",
)
async def delete_user_endpoint(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: Any = Depends(admin_or_superadmin_required()),
):
    await delete_user(db, user_id, current_user)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="User deleted successfully",
        data=None,
    )


@router.post("/register")
def register(data: UserCreate, db: Session = Depends(get_db)):
    print(f"Received data: {data}")
    print(f"Organization name: {data.organization_name}")

    role = db.query(Role).filter(Role.name == data.role_name).first()
    if not role:
        raise HTTPException(status_code=400, detail="Role not found")

    org = db.query(Organization).filter(
        Organization.name == data.organization_name
    ).first()
    print(f"Found organization: {org}")

    if not org:
        raise HTTPException(status_code=400, detail="organization not found")

    user = User(
        first_name=data.first_name,
        last_name=data.last_name,
        number=data.number,
        role_id=role.id,
        organization_id=org.id,
        email=data.email,
        password_hash=hash_password(data.password),
        is_super_user=data.is_super_user,
        is_active=data.is_active,
    )
    db.add(user)
    db.commit()
    return user