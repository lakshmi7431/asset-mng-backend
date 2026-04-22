from settings.db import get_db
from sqlalchemy.orm import Session
from fastapi import FastAPI,HTTPException,APIRouter,Depends
from models.inventory import *
from utils.schemas import BaseResponseSchema, BaseResponseListSchema
from constants.enums import StatusType
from pydantic import BaseModel
from apps.users import exceptions as user_exceptions
from exceptions.custom_exceptions import CustomException
from apps.users.dependencies import admin_only
from models.users import User
from .schemas import UserWithAssetsOut, AssignAssetToUserSchema,AssetOut,AssetOutput
from .services import get_users_with_assets, assign_asset_to_user
#from apps.users.services import create_asset_log,get_log,get_logs,update_log
from .schemas import *
from .services import *
#from apps.users.services import get_assets as fetch_assets_from_db

# app=FastAPI()
router= APIRouter(
    prefix="/assets",
    tags=["assets"]
)


@router.post("/updateassets")
async def update(data:UpdateModel,db:Session = Depends(get_db),current_user: User = Depends(admin_only())):
    if data.type=="mouse":
        #  print(f"updatekeyboard{data.asset_id}with{data.connection_type},{data.brand}")
        #  return{"msg":f"user{data.asset_id}"}
        
            mouse=Mouse(
                asset_id=data.asset_id,
                connection_type=data.connection_type,
                brand=data.brand
                
            )
            print(mouse,"before adding it to the database")
            db.add(mouse)
            db.commit()
            return{"msg":"mouse updated successfully"}
    elif data.type=="keyboard":
       
    
            keyboard=Keyboard(
                asset_id=data.asset_id,
                connection_type=data.connection_type,
                brand=data.brand,
                material=data.material
                
            )
           
            db.add(keyboard)
            db.commit()
            return{"msg":"keyboard updated successfully"}   
    elif data.type=="desktop":
        desktop=Desktop(
            asset_id=data.asset_id,
            type=data.type,
            cpu_proceessor=data.cpu_processor,
            ram_gb=data.ram_gb,
            storage_size=data.storage_size,
            gpu_model=data.gpu_model,
            mac_address=data.mac_address
            
        )  
        db.add(Desktop)
        db.commit()
        return{"msg":"desktop updated successfully"} 
    elif data.type=="laptop":
        laptop=Laptop(
            asset_id=data.asset_id,
             type=data.type,
            cpu_proceessor=data.cpu_processor,
            ram_gb=data.ram_gb,
            storage_size=data.storage_size,
            gpu_model=data.gpu_model
        ) 
        db.add(laptop)
        db.commit()
        return{"msg":"laptop added successfully"}
    elif data.type=="network_cables":
        network_cables=NetworkCables(
            asset_id=data.asset_id,
            wattage=data.wattage,
            cable_type=data.cable_type,
            lenght_meters=data.length_meters
        )    
        db.add(network_cables)
        db.commit()
        return{"msg":"network_cables added successfully"}
    elif data.type=="network_switch":
        network_switch=NetworkSwitch(
          asset_id=data.asset_id,
           hostname=data.hostname,
    ip_address=data.ip_address,
    firmware_version=data.firmware,
    mac_address=data.mac_address,
    ports_count=data.ports_count,
    location_room=data.location_room
        )
        db.add(network_switch)
        db.commit()
        return{"msg":"network_switch added successfully"}
    elif data.type=="laptop_stand":
        laptop_stand=LaptopStand(
            asset_id=data.asset_id,
            brand=data.brand,
     compatibility_size=data.compatibility,
     material=data.material
        )
        db.add(laptop_stand)
        db.commit()
        return{"msg":"laptop_stand added successfully"}
    elif data.type=="printer":
        printer=Printer(
            asset_id=data.asset_id,
            vendor=data.vendor,
            ip_address=data.ip_address
        )
        db.add(printer)
        db.commit()
        return{"msg":"printer added successfully"}
    elif data.type=="route":
        route=Router( 
    asset_id=data.asset_id,
    hostname=data.hostname,
    ip_address=data.ip_address,
    firmware_version=data.firmware_version,
    mac_address=data.mac_address,
    ports_count=data.ports_count,
    location_room=data.location_room
    )
        db.add(router)
        db.commit()
        return{"msg":"router added successfully"}
    elif data.type=="server":
        server=Server(
            asset_id=data.asset_id,
            hostname=data.hostname,
    ip_address=data.ip_address,
    firmware_version=data.firmware_version,
    mac_address=data.mac_address,
    ports_count=data.ports_count
    )
        db.add(server)
        db.commit()
        return{"msg":"server added successfully"}
    elif data.type=="wifi":
        wifi=Wifi(
            asset_id=data.asset_id,
            hostname=data.hostname,
    ip_address=data.ip_address,
    firmware_version=data.firmware_version,
    mac_address=data.mac_address,
    ports_count=data.ports_count,
    location_room=data.location_room
        )
        db.add(wifi)
        db.commit()
        return{"msg":"wifi added successfully"}
    elif data.type=="monitor":
        monitor=Monitor(
            asset_id=data.asset_id,
            size=data.size,
    resoltion=data.resolution
        )
        db.add(monitor)
        db.commit()
        return{"msg":"monitor added successfully"}
    elif data.type=="os":
        os=Os(
            os_id=data.asset_id,
            name=data.name,
    license_type=data.license_type,
    license_key=data.license_key,
    installed_on=data.installed_on
        )
        db.add(os)
        db.commit()
        return{"msg":"os added successfully"}
    elif data.type=="license":
        license=License(
        asset_id=data.asset_id,
        license_id=data.license_id,
    license_key=data.license_key,
    software_name=data.software_name,
    version=data.version,
    seats_used=data.seats_used)
        db.add(license)
        db.commit()
        return{"msg":"license added successfully"}
    else:
        print("exception raise")
    # elif data.type=="keyboardupdate":
    #     print(f"updatekeyboard{data.asset_id}with{data.connection_type},{data.brand},{data.material}")
    #     return{"nsg":f"user{data.asset_id}"}
@router.post("/insertassets/")
async def assetsinsert(data:AssetUpdate,db:Session=Depends(get_db),current_user: User = Depends(admin_only())):
    asset=Assets(
        #asset_id=data.asset_id,
        model_id=data.model_id,
        serial_number=data.serial_number,
        purchase_date=data.purchase_date,
        warranty_expiry=data.warranty_expiry,
        current_status=data.current_status
    )
    db.add(asset)
    db.commit()
    return{"msg":"asset is added"}
# @router.get("/getassets/")
# async def get_assets(db: Session = Depends(get_db)):
#     asset = await fetch_assets_from_db(db) 
#     return BaseResponseSchema(
       
#        status=StatusType.SUCCESS,
#        message="assets has been successfully retrieved",
#        data=asset
#    
@router.get("/assets", response_model=BaseResponseListSchema[AssetOut])
def get_assets(db: Session = Depends(get_db),current_user: User = Depends(admin_only())):
    asset=db.query(Assets).all()
    
    return BaseResponseListSchema(
       
       status=StatusType.SUCCESS,
       message="assets has been successfully retrieved",
       data=asset)
@router.patch("/{asset_id}", response_model=BaseResponseSchema[AssetOut])
def update_asset_endpoint(
    asset_id: int,
    asset_in: AssetUpdate,
    db: Session = Depends(get_db),current_user: User = Depends(admin_only())
):
    updated_asset = update_asset(db, asset_id, asset_in)

    return BaseResponseSchema(
        status=StatusType.SUCCESS,
        message="Asset updated successfully",
        data=updated_asset
    )






        
        
@router.post("/", response_model=AssetManagementRead)
async def create_log(data: AssetManagementCreate, db: Session = Depends(get_db),current_user: User = Depends(admin_only())):
    return await create_asset_log(db, data)
@router.get("/", response_model=list[AssetManagementRead])
async def get_all_logs(db: Session = Depends(get_db),current_user: User = Depends(admin_only())):
    return await get_logs(db)
@router.get("/logs/{log_id}", response_model=AssetManagementRead)
async def get_single_log(log_id: int, db: Session = Depends(get_db),current_user: User = Depends(admin_only())):
    log = await get_log(db, log_id)
    if not log:
        raise HTTPException(404, "Log not found")
    return log
@router.patch("/{log_id}", response_model=AssetManagementRead)
async def update_single_log(
    log_id: int,
    data: AssetManagementUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    log = await update_log(db, log_id, data)
    if not log:
        raise HTTPException(404, "Log not found")
    return log
# @router.get("/{user.id}")
# async def get_single_log(user_id: int, db: Session = Depends(get_db),current_user: User = Depends(admin_only())):
#     resp1=await get_log(db, user_id)
#     if not resp1:
#         raise HTTPException(404, "Log not found")
#     return resp1

# @router.get("/users-with-assets", response_model=BaseResponseListSchema[UserWithAssetsOut])
# def get_all_users_with_assets(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):
#     """Returns all users along with their assigned assets."""
#     users = get_users_with_assets(db)
#     return BaseResponseListSchema(
#         status=StatusType.SUCCESS,
#         message="Users with assets retrieved successfully",
#         data=users
#     )

# @router.post("/assign-asset", response_model=BaseResponseSchema[UserWithAssetsOut])
# def assign_asset_to_user_endpoint(
#     data: AssignAssetToUserSchema,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):
#     """Assigns an asset to a specific user."""
#     user = assign_asset_to_user(db, user_id=data.user_id, asset_id=data.asset_id)
#     return BaseResponseSchema(
#         status=StatusType.SUCCESS,
#         message=f"Asset {data.asset_id} successfully assigned to user {data.user_id}",
#         data=user)
    
@router.get("/users-with-assets")
def get_users_with_assets(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    records = db.query(AssetManagement).all()

    result = {}

    for record in records:

        if record.user_id not in result:
            result[record.user_id] = {
                "user_id": record.user_id,
                "assets": []
            }

        result[record.user_id]["assets"].append({
            "asset_id": record.asset.asset_id
        })

    return {
        "status": "SUCCESS",
        "message": "Users with assets retrieved",
        "data": list(result.values())
    }
# @router.post("/assign-asset")
# def assign_asset_to_user(
#     data: AssignAssetSchema,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):

#     assignment = AssetAssignment(
#         user_id=data.user_id,
#         asset_id=data.asset_id
#     )

#     db.add(assignment)
#     db.commit()

#     return {
#         "status": "SUCCESS",
#         "message": "Asset assigned successfully"
#     }
@router.get("/api/assets")
async def get_assets(db: Session = Depends(get_db)):
    query = text("""
        SELECT 
            a.asset_id,
            a.model_id,
            a.serial_number,
            a.purchase_date,
            a.warranty_expiry,
            a.current_status,
            CASE
                WHEN lap.asset_id IS NOT NULL THEN 'laptop'
                WHEN des.asset_id IS NOT NULL THEN 'desktop'
                WHEN key.asset_id IS NOT NULL THEN 'keyboard'
                WHEN mo.asset_id  IS NOT NULL THEN 'mouse'
                WHEN mon.asset_id IS NOT NULL THEN 'monitor'
                WHEN pri.asset_id IS NOT NULL THEN 'printer'
                WHEN ser.asset_id IS NOT NULL THEN 'server'
                WHEN rou.asset_id IS NOT NULL THEN 'router'
                WHEN os.asset_id  IS NOT NULL THEN 'os'
                WHEN lic.asset_id IS NOT NULL THEN 'license'
                WHEN lc.asset_id  IS NOT NULL THEN 'laptop_charger'
                WHEN ls.asset_id  IS NOT NULL THEN 'laptop_stand'
                WHEN nc.asset_id  IS NOT NULL THEN 'network_cables'
                WHEN ns.asset_id  IS NOT NULL THEN 'network_switch'
                ELSE 'unknown'
            END AS asset_type
        FROM assets a
        LEFT JOIN laptop         lap ON lap.asset_id = a.asset_id
        LEFT JOIN desktop        des ON des.asset_id = a.asset_id
        LEFT JOIN keyboard       key ON key.asset_id = a.asset_id
        LEFT JOIN mouse          mo  ON mo.asset_id  = a.asset_id
        LEFT JOIN monitor        mon ON mon.asset_id = a.asset_id
        LEFT JOIN printer        pri ON pri.asset_id = a.asset_id
        LEFT JOIN server         ser ON ser.asset_id = a.asset_id
        LEFT JOIN router         rou ON rou.asset_id = a.asset_id
        LEFT JOIN os             os  ON os.asset_id  = a.asset_id
        LEFT JOIN license        lic ON lic.asset_id = a.asset_id
        LEFT JOIN laptop_charger lc  ON lc.asset_id  = a.asset_id
        LEFT JOIN laptop_stand   ls  ON ls.asset_id  = a.asset_id
        LEFT JOIN network_cables nc  ON nc.asset_id  = a.asset_id
        LEFT JOIN network_switch ns  ON ns.asset_id  = a.asset_id
    """)
    
    result = db.execute(query).fetchall()
    return [dict(row._mapping) for row in result]
