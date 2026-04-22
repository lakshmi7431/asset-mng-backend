from sqlalchemy.orm import Session,joinedload
from models.inventory import AssetManagement
from apps.users import exceptions as user_exceptions
from exceptions.custom_exceptions import CustomException
from sqlalchemy.exc import SQLAlchemyError
from models.inventory import Assets
from models.users import User
from fastapi import HTTPException
# CREATE
async def create_asset_log(db: Session, data):
    obj = AssetManagement(**data.dict())
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


# GET ALL
async def get_logs(db: Session):
    return db.query(AssetManagement).all()


# GET ONE
async def get_log(db: Session, log_id: int):
    return db.query(AssetManagement).filter(
        AssetManagement.log_id == log_id
    ).first()


# UPDATE
async def update_log(db: Session, log_id: int, data):
    obj = await get_log(db, log_id)
    if not obj:
        return None

    for key, value in data.dict(exclude_unset=True).items():
        setattr(obj, key, value)

    db.commit()
    db.refresh(obj)
    return obj
#get asset
def get_assets(db: Session, asset_id: int):
    asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
    if not asset:
        raise CustomException(*user_exceptions.ASSET_NOT_FOUND)
    return asset
#ipdate the asset
def update_asset(db: Session, asset_id: int, update_data):

    try:
        asset = get_assets(db,asset_id)

        for key, value in update_data.dict(exclude_unset=True).items():
            setattr(asset, key, value)

        db.commit()
        db.refresh(asset)
        return asset

    except CustomException:
        raise
    except SQLAlchemyError:
        raise CustomException(*user_exceptions.ASSET_NOT_FOUND)
    
async def get_user(db: Session, log_id: int):
    return db.query(AssetManagement).filter(
        AssetManagement.log_id == log_id
    ).first()



def get_users_with_assets(db: Session):
    
    users = (
        db.query(User)
        .options(joinedload(User.assets)) 
        .all()
    )
   

def assign_asset_to_user(db: Session, user_id: int, asset_id: int):

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    if asset in user.assets:
        raise HTTPException(status_code=400, detail="Asset already assigned to this user")

    user.assets.append(asset)
    db.commit()
    db.refresh(user)
    return user