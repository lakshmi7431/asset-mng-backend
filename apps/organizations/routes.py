from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from uuid import UUID

from settings.db import get_db

from apps.organizations.schemas import (
    OrganizationCreate, OrganizationUpdate, OrganizationRead
)
from apps.organizations.services import (
    create_organization, get_organization, get_organizations, update_organization, delete_organization
)
from apps.users.dependencies import superadmin_only,admin_or_superadmin_required

from models.users import User
from utils.schemas import BaseResponseSchema, BaseResponseListSchema
from constants.enums import StatusType

router = APIRouter(
    prefix="/organizations",
    tags=["Organizations"]
)

# ------------------- ORGANIZATION ENDPOINTS -------------------

@router.post("/", response_model=BaseResponseSchema[OrganizationRead], summary="Create Organization (SuperAdmin Only)")
async def create_organization_endpoint(
    org_in: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    organization = await create_organization(db, org_in)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Organization created successfully",
        data=organization
    )


@router.get("/", response_model=BaseResponseListSchema[OrganizationRead], summary="List All Organizations")
async def list_organizations_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    organizations = await get_organizations(db)
    return BaseResponseListSchema(
        status=StatusType.SUCCESS,
        message="Retrieved organizations successfully",
        data=organizations
    )


@router.get("/{org_id}", response_model=BaseResponseSchema[OrganizationRead], summary="Get Organization By ID")
async def get_organization_endpoint(
    org_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(superadmin_only())
):
    organization = await get_organization(db, org_id)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Retrieved organization successfully",
        data=organization
    )


@router.patch("/{org_id}", response_model=BaseResponseSchema[OrganizationRead], summary="Update Organization (SuperAdmin Only)")
async def update_organization_endpoint(
    org_id: str,
    org_in: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(superadmin_only())
):
    updated_organization = await update_organization(db, org_id, org_in)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Organization updated successfully",
        data=updated_organization
    )


@router.delete("/{org_id}", response_model=BaseResponseSchema[None], summary="Delete Organization (SuperAdmin Only)")
async def delete_organization_endpoint(
    org_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(superadmin_only())
):
    await delete_organization(db, org_id)
    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Organization deleted successfully",
        data=None
    )


