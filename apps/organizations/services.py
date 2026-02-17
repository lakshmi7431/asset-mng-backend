import uuid
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from models import organizations
from apps.organizations.schemas import OrganizationCreate, OrganizationUpdate
from apps.organizations import exceptions as org_exceptions

from exceptions.custom_exceptions import CustomException


async def create_organization(db: Session, org_data: OrganizationCreate):
    """Create a new organization (SuperAdmin only)"""
    try:
        existing_org = db.query(organizations.Organization).filter(
            organizations.Organization.name.ilike(org_data.name),
            organizations.Organization.is_removed == False
        ).first()

        if existing_org:
            raise CustomException(*org_exceptions.ORGANIZATION_ALREADY_EXISTS)

        new_org = organizations.Organization(
            name=org_data.name
        )

        db.add(new_org)
        db.commit()
        db.refresh(new_org)

        return new_org

    except CustomException:
        raise

    except SQLAlchemyError:
        raise CustomException(*org_exceptions.ORGANIZATION_CREATION_FAILED)


async def get_organization(db: Session, org_id: uuid.UUID):
    """Get organization by ID"""
    try:
        org = db.query(organizations.Organization).filter(
            organizations.Organization.id == org_id,
            organizations.Organization.is_removed == False
        ).first()

        if not org:
            raise CustomException(*org_exceptions.ORGANIZATION_NOT_FOUND)

        return org

    except CustomException:
        raise

    except SQLAlchemyError:
        raise CustomException(*org_exceptions.ORGANIZATION_NOT_FOUND)


async def get_organizations(db: Session):
    """Get all organizations"""
    try:
        return db.query(organizations.Organization).filter(
            organizations.Organization.is_removed == False
        ).all()

    except SQLAlchemyError:
        raise CustomException(*org_exceptions.FAILED_TO_GET_ORGANIZATIONS)


async def update_organization(db: Session, org_id: uuid.UUID, update_data: OrganizationUpdate):
    """Update organization (SuperAdmin only)"""
    try:
        org = await get_organization(db, org_id)

        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(org, key, value)

        db.commit()
        db.refresh(org)

        return org

    except CustomException:
        raise

    except SQLAlchemyError:
        raise CustomException(*org_exceptions.ORGANIZATION_UPDATE_FAILED)


async def delete_organization(db: Session, org_id: uuid.UUID):
    """Soft delete organization (SuperAdmin only)"""
    try:
        org = await get_organization(db, org_id)

        org.is_removed = True
        db.commit()

        return True

    except CustomException:
        raise

    except SQLAlchemyError:
        raise CustomException(*org_exceptions.ORGANIZATION_DELETE_FAILED)
