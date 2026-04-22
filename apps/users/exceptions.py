from fastapi import status
from constants.enums import StatusType


INVALID_CREDENTIALS = (
    status.HTTP_401_UNAUTHORIZED,
    StatusType.ERROR.value,
    "Invalid email or password",
)

UNAUTHORIZED_USER_CREATION = (
    status.HTTP_403_FORBIDDEN,
    StatusType.ERROR.value,
    "You are not allowed to create users",
)

NOT_AUTHORIZED_TO_VIEW_USERS = (
    status.HTTP_403_FORBIDDEN,
    StatusType.ERROR.value,
    "Not authorized to view users",
)


USER_NOT_FOUND = (
    status.HTTP_404_NOT_FOUND,
    StatusType.ERROR.value,
    "User not found",
)

USER_CREATION_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to create user",
)

USER_EMAIL_ALREADY_EXISTS = (
    status.HTTP_409_CONFLICT,
    StatusType.ERROR.value,
    "User with this email already exists",
)

USER_NUMBER_ALREADY_EXISTS = (
    status.HTTP_409_CONFLICT,
    StatusType.ERROR.value,
    "User with this phone number already exists",
)

USER_UPDATE_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to update user",
)

USER_DELETE_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to delete user",
)

CANNOT_UPDATE_OTHER_ORG_USER = (
    status.HTTP_403_FORBIDDEN,
    StatusType.ERROR.value,
    "Cannot update user from another organization",
)

CANNOT_DELETE_OTHER_ORG_USER = (
    status.HTTP_403_FORBIDDEN,
    StatusType.ERROR.value,
    "Cannot delete user from another organization",
)
ASSET_NOT_FOUND=(
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Asset not found",
)

ROLE_NOT_FOUND = (
    status.HTTP_404_NOT_FOUND,
    StatusType.ERROR.value,
    "Role not found",
)

ROLE_REQUIRED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Role is required",
)

ROLE_CREATION_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to create role",
)

ROLE_UPDATE_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to update role",
)


ROLE_DELETE_FAILED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Failed to delete role",
)

ROLE_NOT_ALLOWED_FOR_ADMIN = (
    status.HTTP_403_FORBIDDEN,
    StatusType.ERROR.value,
    "Admin cannot create admin or superadmin",
)

ADMIN_CAN_ONLY_CREATE_EMPLOYEE = (
    status.HTTP_403_FORBIDDEN,
    StatusType.ERROR.value,
    "Admin can only create employees",
)

ADMIN_EMPLOYEE_ORG_REQUIRED = (
    status.HTTP_400_BAD_REQUEST,
    StatusType.ERROR.value,
    "Admin or Employee must belong to an organization",
)


ORGANIZATION_NOT_FOUND = (
    status.HTTP_404_NOT_FOUND,
    StatusType.ERROR.value,
    "Organization not found",
)
