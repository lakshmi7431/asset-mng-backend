from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session, joinedload


from settings.db import get_db
from apps.users.auth import decode_access_token
from models.users import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):  
    print(token,"at the dependency")
    if not token or token in ("undefined", "null", ""):
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is missing. Please login again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = decode_access_token(token)
    email = payload.get("sub")

    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).options(joinedload(User.role), joinedload(User.organization)).filter(
        User.email == email,
        User.is_removed.is_(False)
    ).first()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def admin_or_superadmin_required():
    async def checker(current_user: User = Depends(get_current_user)):
        print(f"User: {current_user}, Role: {current_user.role}, SuperUser: {current_user.is_super_user}")
        if current_user.is_super_user:
            return current_user
            
        if current_user.role and current_user.role.name.lower() in ["admin", "superadmin","Admin","SuperAdmin"]:
            return current_user
            print(current_user,"at the dependency")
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


def admin_only():
    async def checker(current_user: User = Depends(get_current_user)):

        if current_user.role and current_user.role.name.lower() == "admin":
            return current_user

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )

    return checker
