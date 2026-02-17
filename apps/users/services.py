import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from models import users, roles, organizations
from apps.users.security import hash_password, verify_password
from apps.users.auth import create_access_token
from apps.users import exceptions as user_exceptions

from exceptions.custom_exceptions import CustomException


# ---------------- AUTH ---------------- #

async def authenticate_user(db: Session, email: str, password: str):
    user = db.query(users.User).filter(
        users.User.email == email,
        users.User.is_removed == False
    ).first()

    if not user or not verify_password(password, user.password_hash):
        raise CustomException(*user_exceptions.INVALID_CREDENTIALS)

    token = create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


# ---------------- USER ---------------- #

async def create_user(db: Session, user_data, current_user):

    try:
        if not user_data.role_name:
            raise CustomException(*user_exceptions.ROLE_REQUIRED)

        role = db.query(roles.Role).filter(
            roles.Role.name.ilike(user_data.role_name),
            roles.Role.is_removed == False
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

        organization = None
        if user_data.organization_name:
            organization = db.query(organizations.Organization).filter(
                organizations.Organization.name.ilike(user_data.organization_name),
                organizations.Organization.is_removed == False
            ).first()

            if not organization:
                raise CustomException(*user_exceptions.ORGANIZATION_NOT_FOUND)

        if current_user.is_super_user:

            if role_name == "superadmin":
                organization = None

            if role_name in ["admin", "employee"] and not organization:
                raise CustomException(*user_exceptions.ADMIN_EMPLOYEE_ORG_REQUIRED)

        elif current_user.role and current_user.role.name.lower() == "admin":

            if role_name in ["admin", "superadmin"]:
                raise CustomException(*user_exceptions.ROLE_NOT_ALLOWED_FOR_ADMIN)

            if role_name != "employee":
                raise CustomException(*user_exceptions.ADMIN_CAN_ONLY_CREATE_EMPLOYEE)

            organization = current_user.organization

        else:
            raise CustomException(*user_exceptions.UNAUTHORIZED_USER_CREATION)

        new_user = users.User(
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            email=user_data.email,
            number=user_data.number,
            password_hash=hash_password(user_data.password),
            role_id=role.id,
            organization_id=organization.id if organization else None,
            is_super_user=True if role_name == "superadmin" else False
        )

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
        users.User.id == user_id,
        users.User.is_removed == False
    ).first()

    if not user:
        raise CustomException(*user_exceptions.USER_NOT_FOUND)

    return user


async def get_users(db: Session, current_user):

    if current_user.is_super_user:
        return db.query(users.User).filter(
            users.User.is_removed == False
        ).all()

    if current_user.role and current_user.role.name.lower() == "admin":
        return db.query(users.User).filter(
            users.User.organization_id == current_user.organization_id,
            users.User.is_removed == False
        ).all()

    raise CustomException(*user_exceptions.NOT_AUTHORIZED_TO_VIEW_USERS)


async def update_user(db: Session, user_id: uuid.UUID, update_data, current_user):

    try:
        user = await get_user(db, user_id)

        if not current_user.is_super_user:
            if user.organization_id != current_user.organization_id:
                raise CustomException(*user_exceptions.CANNOT_UPDATE_OTHER_ORG_USER)

        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(user, key, value)

        db.commit()
        db.refresh(user)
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


# ---------------- ROLE ---------------- #

async def get_role(role_id: uuid.UUID, db: Session):
    role = db.query(roles.Role).filter(
        roles.Role.id == role_id,
        roles.Role.is_removed == False
    ).first()

    if not role:
        raise CustomException(*user_exceptions.ROLE_NOT_FOUND)

    return role


async def create_role(db: Session, role_data):

    try:
        new_role = roles.Role(name=role_data.name.lower())
        db.add(new_role)
        db.commit()
        db.refresh(new_role)
        return new_role

    except SQLAlchemyError:
        raise CustomException(*user_exceptions.ROLE_CREATION_FAILED)


async def get_roles(db: Session):
    return db.query(roles.Role).filter(
        roles.Role.is_removed == False
    ).all()


async def update_role(db: Session, role_id: uuid.UUID, update_data):

    try:
        role = await get_role(role_id, db)

        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(role, key, value)

        db.commit()
        db.refresh(role)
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
