import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from fastapi import Depends, HTTPException
from jose import JWTError, jwt                                          
#from models import users, roles, organizations,inventory
from apps.users.security import hash_password, verify_password
from apps.users.auth import create_access_token
from apps.users import exceptions as user_exceptions
from apps.inventory.routes import get_assets
from exceptions.custom_exceptions import CustomException
from settings.db import get_db
from apps.users.schemas import UserCreate, UserUpdate   
from apps.users.dependencies import oauth2_scheme
from sqlalchemy.orm import joinedload
from models import *



# ---------------- AUTH ---------------- #

async def authenticate_user(db: Session, email: str, password: str):
    user = db.query(users.User).filter(
        users.User.email == email,
        users.User.is_removed == False
    ).first()

    if not user or not verify_password(password, user.password_hash):
        raise CustomException(*user_exceptions.INVALID_CREDENTIALS)
    
    token = create_access_token({"sub": str(user.email)})
    
    return {"access_token": token, "token_type": "bearer"}



# ---------------- USER ---------------- #

async def create_user(db: Session, user_data, current_user):

    try:
        if not user_data.role_name:
            raise CustomException(*user_exceptions.ROLE_REQUIRED)

        # Determine which organization context to use
        target_org = None
        if current_user.is_super_user:
            # SuperAdmin can create users for any organization
            if user_data.organization_name:
                target_org = db.query(organizations.Organization).filter(
                    organizations.Organization.name.ilike(user_data.organization_name),
                    organizations.Organization.is_removed == False
                ).first()
        else:
            # Organization admins can only create users for their own organization
            target_org = current_user.organization
        
        # Get role for the target organization
        role = db.query(roles.Role).filter(
            roles.Role.name.ilike(user_data.role_name),
            roles.Role.is_removed == False,
            # Filter by organization_id - matches the target organization or global roles (NULL)
            (roles.Role.organization_id == (target_org.id if target_org else None)) |
            (roles.Role.organization_id == None)  # Global roles available to all
        ).first()

        if not role:
            raise CustomException(*user_exceptions.ROLE_NOT_FOUND)

        role_name = role.name.lower()
       
        existing_email = db.query(users.User).filter(
            users.User.email == user_data.email,
            users.User.is_removed == False
        ).first()
        if existing_email:
            raise CustomException(*user_exceptions.USER_EMAIL_ALREADY_EXISTS)

        existing_number = db.query(users.User).filter(
            users.User.number == user_data.number,
            users.User.is_removed == False
        ).first()
        if existing_number:
            raise CustomException(*user_exceptions.USER_NUMBER_ALREADY_EXISTS)
        
        organization = target_org
        # Default organization from current user
# organization = current_user.organization

# # SUPER ADMIN LOGIC
# if current_user.is_super_user:
#     if user_data.organization_name:
#         organization = db.query(organizations.Organization).filter(
#             organizations.Organization.name.ilike(user_data.organization_name),
#             organizations.Organization.is_removed == False
#         ).first()

#     if role_name == "superadmin":
#         organization = None

#     if role_name in ["admin", "employee"] and not organization:
#         raise CustomException(*user_exceptions.ADMIN_EMPLOYEE_ORG_REQUIRED)


# # ADMIN LOGIC (STRICT CONTROL)
# elif current_user.role and current_user.role.name.lower() == "admin":

#     if role_name == "superadmin":
#         raise CustomException(*user_exceptions.ROLE_NOT_ALLOWED_FOR_ADMIN)

#     if role_name != "employee":
#         raise CustomException(*user_exceptions.ADMIN_CAN_ONLY_CREATE_EMPLOYEE)

#     # 🔒 FORCE admin's own organization ONLY
#     organization = current_user.organization

#     if not organization:
#         raise CustomException(*user_exceptions.ORGANIZATION_NOT_FOUND)

#     print("Admin creating employee in their own org:", organization.name)


# # OTHER USERS
# else:
#     raise CustomException(*user_exceptions.UNAUTHORIZED_USER_CREATION)
                

        if not organization:
                raise CustomException(*user_exceptions.ORGANIZATION_NOT_FOUND)

        if current_user.is_super_user:

            if role_name == "superadmin":
                organization = None
                
            if role_name in ["admin", "employee"] and not organization:
                
                raise CustomException(*user_exceptions.ADMIN_EMPLOYEE_ORG_REQUIRED)
                
            print("at the role check for the current_user")
        elif current_user.role and current_user.role.name.lower() == "admin":

            if role_name == "superadmin":
                raise CustomException(*user_exceptions.ROLE_NOT_ALLOWED_FOR_ADMIN)

            # if role_name != "employee":
            #     raise CustomException(*user_exceptions.ADMIN_CAN_ONLY_CREATE_EMPLOYEE)

            organization = current_user.organization
            print(current_user.role,"at the create_user function")

        else:
            raise CustomException(*user_exceptions.UNAUTHORIZED_USER_CREATION)
        # ✅ Restrict: Only ONE admin per organization
        if role_name == "admin":

            # determine org_id safely
            org_id = None

            if current_user.is_super_user:
                org_id = organization.id if organization else None
            else:
                org_id = current_user.organization.id if current_user.organization else None

            if org_id:
                existing_admin = db.query(users.User).filter(
                    users.User.organization_id == org_id,
                    users.User.is_removed == False,
                    users.User.role.has(name="admin")
                ).first()

                if existing_admin:
                    raise CustomException("Admin already exists for this organization")

        new_user = users.User(
            # id=user_data.id,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            email=user_data.email,
            number=user_data.number,
            password_hash=hash_password(user_data.password),
            role_id=role.id,
            organization_id=organization.id if organization else None,
            is_super_user=True if role_name == "superadmin" else False
        )
        print(new_user.first_name, new_user.email, new_user.role_id, new_user.organization_id)
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return new_user

    except CustomException:
        raise
    except SQLAlchemyError:
        raise CustomException(*user_exceptions.USER_CREATION_FAILED)


async def get_user(db: Session, user_id: uuid.UUID):
    user = db.query(users.User).filter(
        users.User.id == str(user_id),
        users.User.is_removed == False
    ).first()

    if not user:
        raise CustomException(*user_exceptions.USER_NOT_FOUND)
    print(user.number,"at get user")
    return user

# async def get_users(db: Session, current_user):

#     if current_user.is_super_user:
#         return db.query(users.User).filter(
#             users.User.is_removed == False
#         ).all()
         
#     if current_user.role and current_user.role.name.lower() == "admin":
#         return db.query(users.User).filter(
#             users.User.organization_id == current_user.organization_id,
#             users.User.is_removed == False
#         ).all()
        
#     raise CustomException(*user_exceptions.NOT_AUTHORIZED_TO_VIEW_USERS)
async def get_users(db: Session, current_user):

    query = db.query(
        users.User,
        roles.Role.name.label("role_name")
    ).join(
        roles.Role,
        users.User.role_id == roles.Role.id,
        isouter=True   # ✅ important (handles NULL roles)
    )

    # 🔹 Apply filters
    if current_user.is_super_user:
        query = query.filter(users.User.is_removed == False)

    elif current_user.role and current_user.role.name.lower() == "admin":
        query = query.filter(
            users.User.organization_id == current_user.organization_id,
            users.User.is_removed == False
        )
    else:
        raise CustomException(*user_exceptions.NOT_AUTHORIZED_TO_VIEW_USERS)

    results = query.all()

    # 🔥 Map result
    final_result = []

    for user, role_name in results:
        user_dict = {
            **user.__dict__,
            "role_name": role_name
        }

        user_dict.pop("_sa_instance_state", None)
        user_dict.pop("fk_user_role", None)

        final_result.append(user_dict)

    return final_result


async def update_user(db: Session, user_id: uuid.UUID, update_data, current_user):
    #print(update_data,"at update_user_updateddata")
    #print(current_user,"at update_user_currentuser")
    
    try:
        user = await get_user(db, user_id)
        print(user,"at_update_user")
        if not current_user.is_super_user:
            if user.organization_id != current_user.organization_id:
                raise CustomException(*user_exceptions.CANNOT_UPDATE_OTHER_ORG_USER)

        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(user, key, value)
            
        db.commit()
        db.refresh(user)
        print(user.role_id,"at update user")
        return user

    except CustomException:
        raise
    except SQLAlchemyError:
        raise CustomException(*user_exceptions.USER_UPDATE_FAILED)


async def delete_user(db: Session, user_id: uuid.UUID, current_user):

    try:
        user = await get_user(db, user_id)

        if not current_user.is_super_user:
            if user.organization_id != current_user.organization_id:
                raise CustomException(*user_exceptions.CANNOT_DELETE_OTHER_ORG_USER)

        user.is_removed = True
        db.commit()
        return True

    except CustomException:
        raise
    except SQLAlchemyError:
        raise CustomException(*user_exceptions.USER_DELETE_FAILED)

def verify_user(db: Session, email: str, password: str) -> User:
    user = db.query(User).filter(User.email == email).first()
    #print(user)
    if not user:
        
        raise CustomException(
            status_code=401,
            custom_status="UNAUTHORIZED",
            message="Invalid email or password",
            data={}
        )
  
   
    if not user.is_active:
        raise CustomException(
            status_code=403,
            custom_status="FORBIDDEN",
            message="Your account has been deactivated. Contact administrator.",
            data={}
        )

   
    if not verify_password(password, user.password_hash):
        raise CustomException(
            status_code=401,
            custom_status="UNAUTHORIZED",
            message="Invalid email or password",
            data={}
        )

   
    return user



async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    SECRET_KEY: str = "mysecretkey"
    ALGORITHM: str = "HS256"

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        org_id = payload.get("org_id")
        # role_name = payload.get("role_name")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = (
        db.query(User)
        .options(joinedload(User.role))          # eagerly load the Role row
        .filter(User.email == email)
        .first()
    )
    print(user,"at current_user")
    if user is None:
        raise credentials_exception

    # Attach role_name as a plain attribute for easy access downstream
    user.role_name = user.role.name if user.role else None
    
    print(user,"at the get_current_user at services")
    return user
    
# ---------------- ROLE ---------------- #

async def get_role(role_id: uuid.UUID, db: Session):
    role = db.query(roles.Role).filter(
        roles.Role.id == role_id,
        roles.Role.is_removed == False
    ).first()
    
    if not role:
        raise CustomException(*user_exceptions.ROLE_NOT_FOUND)

    return role


# async def create_role(db: Session, role_data):

#     try:
#         new_role = roles.Role(name=role_data.name.lower())
#         db.add(new_role)
#         db.commit()
#         db.refresh(new_role)
#         return new_role

#     except SQLAlchemyError:
#         raise CustomException(*user_exceptions.ROLE_CREATION_FAILED)


async def create_role(db: Session, role_data, current_user=None):
    """
    Create a role.
    - SuperAdmin can create global roles (organization_id=None) or org-specific roles
    - Organization admins can only create roles for their organization
    """
    try:
        organization_id = role_data.organization_id
        
        # Authorization check
        if current_user and not current_user.is_super_user:
            # Non-superadmin can only create roles for their own organization
            if organization_id and organization_id != current_user.organization_id:
                raise CustomException(*user_exceptions.UNAUTHORIZED_ACCESS)
            organization_id = current_user.organization_id
        
        # Validate organization exists if specified
        if organization_id:
            org = db.query(organizations.Organization).filter(
                organizations.Organization.id == organization_id,
                organizations.Organization.is_removed == False
            ).first()
            if not org:
                raise CustomException(*user_exceptions.ORGANIZATION_NOT_FOUND)
        
        new_role = roles.Role(
            name=role_data.name.lower(),
            organization_id=organization_id
        )
        db.add(new_role)
        db.commit()
        db.refresh(new_role)
        return new_role

    except CustomException:
        db.rollback()
        raise
    except SQLAlchemyError as e:
        db.rollback()
        print("ROLE CREATION ERROR:", repr(e))
        raise CustomException(*user_exceptions.ROLE_CREATION_FAILED)

async def get_roles(db: Session, current_user=None):
    """
    Get roles based on user permission level:
    - SuperAdmin: All roles (global + all organizations)
    - Organization users: Only roles for their organization
    """
    if not current_user:
        # No user context - return only active roles
        return db.query(roles.Role).filter(
            roles.Role.is_removed == False
        ).all()
    
    if current_user.is_super_user:
        # SuperAdmin gets all roles
        return db.query(roles.Role).filter(
            roles.Role.is_removed == False
        ).all()
    else:
        # Organization users get roles for their organization only
        return db.query(roles.Role).filter(
            roles.Role.organization_id == current_user.organization_id,
            roles.Role.is_removed == False
        ).all()


async def update_role(db: Session, role_id: uuid.UUID, update_data):
    print(update_data,"at update_role_updateddata")
    try:
        role = await get_role(role_id, db)
        print(role,"in try")
        for key, value in update_data.model_dump(exclude_unset=True).items():
            setattr(role, key, value)
            print(update_data.model_dump(exclude_unset=True), "update fields")
            print(role,key,value,"at setter method")
        print(role,"at update role services")
        print(role.name," before refresh")
        db
        db.commit()
        # print(role,"after commit")
        db.refresh(role)
        #print(role.name,"after refresh")
        return role

    except CustomException:
        raise
    except SQLAlchemyError:
        raise CustomException(*user_exceptions.ROLE_UPDATE_FAILED)


async def delete_role(db: Session, role_id: uuid.UUID):
    
    try:
        role = await get_role(role_id, db)
        
        role.is_removed = True
       
        db.commit()
        return True

    except CustomException:
        raise
    except SQLAlchemyError:
        raise CustomException(*user_exceptions.ROLE_DELETE_FAILED)
