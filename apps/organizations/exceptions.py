from fastapi import status
from constants.enums import StatusType


ORGANIZATION_ALREADY_EXISTS = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Organization with given name already exists",
)

ORGANIZATION_NOT_FOUND = (
    status.HTTP_404_NOT_FOUND,
    StatusType.ERROR.value,
    "Organization not found",
)

ORGANIZATION_CREATION_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to create organization",
)

ORGANIZATION_UPDATE_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to update organization",
)

ORGANIZATION_DELETE_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to delete organization",
)

FAILED_TO_GET_ORGANIZATIONS = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to fetch organizations",
)
