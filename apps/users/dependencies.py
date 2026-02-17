from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from uuid import UUID

from settings.db import get_db
from apps.users.auth import decode_access_token
from models.users import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    payload = decode_access_token(token)
    user_id = payload.get("sub")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

    user = db.query(User).filter(
        User.id == UUID(user_id),
        User.is_removed == False
    ).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication"
        )

    return user

def admin_or_superadmin_required():
    async def checker(current_user: User = Depends(get_current_user)):

        if current_user.is_super_user:
            return current_user

        if current_user.role and current_user.role.name.lower() in ["admin", "superadmin"]:
            return current_user

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or Superadmin access required"
        )

    return checker


def superadmin_only():
    async def checker(current_user: User = Depends(get_current_user)):

        if current_user.is_super_user or (
            current_user.role and current_user.role.name.lower() == "superadmin"
        ):
            return current_user

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only superadmin can perform this action"
        )

    return checker
