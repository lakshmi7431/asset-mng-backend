from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
import datetime
from pathlib import Path
from typing import List

import pandas as pd
from pydantic import ValidationError

from .schemas import MonitorUpdate, OSUpdate, DesktopUpdate,LicenseUpdate, MonitorUpdate, LaptopUpdate, MouseUpdate, KeyboardUpdate, PrinterUpdate, RouterUpdate, ServerUpdate, WifiUpdate, NetworkCableUpdate, NetworkSwitchUpdate, LaptopChargerUpdate, LaptopStandUpdate
from sqlalchemy import text,case
from settings.db import get_db
from apps.users.dependencies import admin_only,admin_or_superadmin_required
from models.users import User
from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session
from settings.db import get_db
from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session
from models import Organization
from exceptions.custom_exceptions import CustomException
from apps.users import exceptions as user_exceptions
from sqlalchemy import func
from sqlalchemy.orm import aliased
from sqlalchemy.orm import joinedload


router = APIRouter()

from models.inventory import (
    Assets,
    Mouse,
    Keyboard,
    Desktop,
    Laptop,
    Monitor,
    Printer,
    Router,
    Server,
    Wifi,
    NetworkCables,
    NetworkSwitch,
    LaptopCharger,
    LaptopStand,
    License,
    Os,
    AssetManagement
)

from .schemas import (
    UpdateModel,
    AssetBase,
    AssetUpdate,
    AssetOut,
    AssetManagementCreate,
    AssetManagementUpdate,
    AssetManagementRead,
    AssignAssetToUserSchema
)

router = APIRouter(
    prefix="/assets",
    tags=["Assets"]
)

MODEL_MAP = {
    "mouse": Mouse,
    "keyboard": Keyboard,
    "desktop": Desktop,
    "laptop": Laptop,
    "monitor": Monitor,
    "printer": Printer,
    "router": Router,
    "server": Server,
    "wifi": Wifi,
    "network_cable": NetworkCables,
    "network_switch": NetworkSwitch,
    "laptop_charger": LaptopCharger,
    "laptop_stand": LaptopStand,
    "os": Os,
    "license": License
}

REQUIRED_BULK_UPLOAD_COLUMNS = {
    "model_id",
    "serial_number",
    "purchase_date",
    "warranty_expiry",
    "current_status",
}


def _normalize_excel_value(value):
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.date()
    return value


def _build_asset_payload(row: dict) -> dict:
    return {
        "model_id": _normalize_excel_value(row.get("model_id")),
        "serial_number": _normalize_excel_value(row.get("serial_number")),
        "purchase_date": _normalize_excel_value(row.get("purchase_date")),
        "warranty_expiry": _normalize_excel_value(row.get("warranty_expiry")),
        "current_status": _normalize_excel_value(row.get("current_status")),
        "org_name": _normalize_excel_value(
            row.get("org_name", row.get("organization_name"))
        ),
    }


@router.post("/bulk-upload")
def bulk_upload_assets(file: UploadFile = File(...), db: Session = Depends(get_db)):
    allowed_extensions = {".xlsx", ".xls"}
    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only .xlsx or .xls files are supported",
        )

    try:
        df = pd.read_excel(file.file)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to read Excel file: {exc}",
        ) from exc

    if df.empty:
        raise HTTPException(status_code=400, detail="The uploaded Excel file is empty")

    df.columns = [str(column).strip() for column in df.columns]
    available_columns = set(df.columns)
    missing_columns = sorted(REQUIRED_BULK_UPLOAD_COLUMNS - available_columns)

    if "org_name" not in available_columns and "organization_name" not in available_columns:
        missing_columns.append("org_name")

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Missing required columns in Excel file",
                "missing_columns": missing_columns,
                "required_columns": sorted(REQUIRED_BULK_UPLOAD_COLUMNS | {"org_name"}),
            },
        )

    inserted = 0
    errors = []

    for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
        payload = _build_asset_payload(row)

        try:
            validated_payload = AssetBase.model_validate(payload)
        except ValidationError as exc:
            errors.append(
                {
                    "row": row_number,
                    "serial_number": payload.get("serial_number"),
                    "error": "Invalid row data",
                    "details": exc.errors(),
                }
            )
            continue

        org = (
            db.query(Organization)
            .filter(
                Organization.name == validated_payload.org_name,
                Organization.is_removed == False,
            )
            .first()
        )
        if not org:
            errors.append(
                {
                    "row": row_number,
                    "serial_number": validated_payload.serial_number,
                    "error": f"Organization '{validated_payload.org_name}' not found",
                }
            )
            continue

        existing_asset = (
            db.query(Assets)
            .filter(Assets.serial_number == validated_payload.serial_number)
            .first()
        )
        if existing_asset:
            errors.append(
                {
                    "row": row_number,
                    "serial_number": validated_payload.serial_number,
                    "error": "Asset with this serial number already exists",
                }
            )
            continue

        asset_data = validated_payload.model_dump(exclude={"org_name"})
        asset_data["org_id"] = org.id

        asset = Assets(**asset_data)
        db.add(asset)
        inserted += 1

    if inserted:
        db.commit()
    else:
        db.rollback()

    return {
        "message": "Asset bulk upload processed",
        "file_name": file.filename,
        "inserted": inserted,
        "failed": len(errors),
        "errors": errors,
        "required_columns": sorted(REQUIRED_BULK_UPLOAD_COLUMNS | {"org_name"}),
    }

# @router.post("/", response_model=AssetOut)
# async def create_asset(
#     data: AssetBase,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):
#     # 1. Validate organization exists
#     org = db.query(Organization).filter(
#         Organization.name.ilike(data.org_name),
#         Organization.is_removed == False
#     ).first()

#     if not org:
#         raise CustomException(*user_exceptions.ORGANIZATION_NOT_FOUND)

#     # 2. Build asset data — resolve org_name to org_id, drop asset_id
#     asset_data = data.dict()
#     # asset_data.pop("asset_id", None)
#     asset_data.pop("org_name", None)
#     asset_data["org_id"] = org.id

#     # 3. Create and save asset
#     asset = Assets(**asset_data)
#     db.add(asset)
#     db.commit()
#     db.refresh(asset)

#     return asset
    # new_asset = Assets(
    #     model_id=asset_data.model_id,
    #     serial_number=asset_data.serial_number,
    #     purchase_date=asset_data.purchase_date,
    #     warranty_expiry=asset_data.warranty_expiry,
    #     current_status=asset_data.current_status,
    #     org_id=organization.id   # ← mapped here from the name lookup
    # )

    # db.add(new_asset)
    # db.commit()
    # db.refresh(new_asset)
    # return new_asset
# def create_asset(
#     data: AssetBase,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):
#     print("before the asset")
#     asset = Assets(**data.dict())
#     print('it raise here')
#     # if not asset:
#     #     raise HTTPException(status_code=400, detail="duplicate entry not allowed")
#     db.add(asset)
#     db.commit()
#     db.refresh(asset)

#     return asset



# @router.get("/", response_model=list[AssetOut])
# def get_assets(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):

#     return db.query(Assets).all()


# @router.post("/", response_model=AssetOut)
# def create_asset(payload: AssetBase, db: Session = Depends(get_db)):
#     # asset = Assets(**payload.model_dump())
#     asset = Assets(**payload.model_dump())
#     db.add(asset)
#     db.commit()

#     # ✅ Reload with the organization joined
#     db.refresh(asset)
#     asset = (
#         db.query(Assets)
#         .options(joinedload(Assets.organization))
#         .filter(Assets.asset_id == asset.asset_id)
#         .first()
#     )

#     return AssetOut.from_orm_with_org(asset)
@router.post("/", response_model=AssetOut)
def create_asset(payload: AssetBase, db: Session = Depends(get_db)):
    
    # ✅ Step 1: Look up the organization by name
    org = db.query(Organization).filter(Organization.name == payload.org_name).first()
    if not org:
        raise HTTPException(status_code=404, detail=f"Organization '{payload.org_name}' not found")

    # ✅ Step 2: Build the asset data, swap org_name → org_id
    asset_data = payload.model_dump(exclude={"org_name"})
    asset_data["org_id"] = org.id

    # ✅ Step 3: Insert
    asset = Assets(**asset_data)
    db.add(asset)
    db.commit()

    # ✅ Step 4: Reload with organization joined
    db.refresh(asset)
    asset = (
        db.query(Assets)
        .options(joinedload(Assets.organization))
        .filter(Assets.asset_id == asset.asset_id)
        .first()
    )
    
    return AssetOut.from_orm_with_org(asset)
@router.get("/api/assets")
async def get_assets(db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())):
    print(current_user.role,"at the start of get assets")
    query = text("""
SELECT 
    a.asset_id,
    a.model_id,
    a.serial_number,
    a.purchase_date,
    a.warranty_expiry,
    a.current_status,
    o.name AS organization_name,

    COALESCE(am_latest.action_type, 'available') AS asset_status,

    CASE
        WHEN laptop.asset_id IS NOT NULL THEN 'laptop'
        WHEN desktop.asset_id IS NOT NULL THEN 'desktop'
        WHEN keyboard.asset_id IS NOT NULL THEN 'keyboard'
        WHEN mouse.asset_id IS NOT NULL THEN 'mouse'
        WHEN monitor.asset_id IS NOT NULL THEN 'monitor'
        WHEN printer.asset_id IS NOT NULL THEN 'printer'
        WHEN server.asset_id IS NOT NULL THEN 'server'
        WHEN router.asset_id IS NOT NULL THEN 'router'
        WHEN os.asset_id IS NOT NULL THEN 'os'
        WHEN license.asset_id IS NOT NULL THEN 'license'
        WHEN laptop_charger.asset_id IS NOT NULL THEN 'laptop_charger'
        WHEN laptop_stand.asset_id IS NOT NULL THEN 'laptop_stand'
        WHEN network_cables.asset_id IS NOT NULL THEN 'network_cables'
        WHEN network_switch.asset_id IS NOT NULL THEN 'network_switch'
        ELSE 'unknown'
    END AS asset_type

FROM assets a                                          

LEFT JOIN organizations o 
    ON a.org_id = o.id          

/* ✅ FIXED: Latest asset status (no duplication) */
LEFT JOIN (
    SELECT asset_id, action_type
    FROM (
        SELECT 
            am.asset_id, 
            am.action_type,
            ROW_NUMBER() OVER (
                PARTITION BY am.asset_id 
                ORDER BY am.action_date DESC
            ) AS rn
        FROM assetm.asset_management am
    ) ranked
    WHERE rn = 1
) am_latest 
ON am_latest.asset_id = a.asset_id

/* ✅ FIXED: Ensure ONLY ONE ROW per model table */
LEFT JOIN (SELECT DISTINCT asset_id FROM laptop) laptop 
    ON laptop.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM desktop) desktop 
    ON desktop.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM keyboard) keyboard 
    ON keyboard.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM mouse) mouse 
    ON mouse.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM monitor) monitor 
    ON monitor.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM printer) printer 
    ON printer.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM server) server 
    ON server.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM router) router 
    ON router.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM os) os 
    ON os.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM license) license 
    ON license.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM laptop_charger) laptop_charger 
    ON laptop_charger.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM laptop_stand) laptop_stand 
    ON laptop_stand.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM network_cables) network_cables 
    ON network_cables.asset_id = a.model_id

LEFT JOIN (SELECT DISTINCT asset_id FROM network_switch) network_switch 
    ON network_switch.asset_id = a.model_id
WHERE (:organization_id IS NULL OR a.org_id = :organization_id)
ORDER BY a.purchase_date DESC
""")
    # print(query,"at the start")
    # result = db.execute(query).fetchall()
    # print(query,"at the start")
    # print(f"Fetched {len(result)} assets")
    
#     result = db.execute(query, {
#     "organization_id": str(current_user.organization_id)   # ✅ ensure string
# }).fetchall()
    if current_user.role.name.lower() == "superadmin":
        params = {"organization_id": None}   
    else:
        params = {"organization_id": current_user.organization_id}  # 👤 filtered

    result = db.execute(query, params).fetchall()
    # print("USER:", current_user)
    # print("USER ORG:", current_user.organization_id)
    # print(current_user,"current user in get assets")
    # print(result,"at the end")
    return [dict(row._mapping) for row in result]



# @router.patch("/{asset_id}", response_model=AssetOut)
# def update_asset(
#     asset_id: int,
#     data: AssetUpdate,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):

#     asset = db.query(Assets).filter(
#         Assets.asset_id == asset_id
#     ).first()

#     if not asset:
#         raise HTTPException(status_code=404, detail="Asset not found")

#     for key, value in data.dict(exclude_unset=True).items():
#         setattr(asset, key, value)

#     db.commit()
#     db.refresh(asset)

#     return asset
@router.patch("/{asset_id}", response_model=AssetOut)
def update_asset(
    asset_id: int,
    data: AssetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    # 🔹 1. Get asset
    asset = db.query(Assets).filter(
        Assets.asset_id == asset_id
    ).first()

    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    update_data = data.dict(exclude_unset=True)

    # 🔹 2. Update normal fields
    for key, value in update_data.items():
        if key != "asset_status":
            setattr(asset, key, value)

    # 🔹 3. Insert asset status (FIXED)
    if update_data.get("asset_status"):

     last_log = db.query(AssetManagement).filter(
        AssetManagement.asset_id == asset.asset_id
    ).order_by(
        AssetManagement.action_date.desc()
    ).first()

    if not last_log or last_log.action_type != update_data["asset_status"]:
        new_log = AssetManagement(
            asset_id=asset.asset_id,
            user_id=current_user.id,
            action_type=update_data["asset_status"],
            action_date=datetime.datetime.now()
        )
        db.add(new_log)

    db.commit()
    db.refresh(asset)   # ✅ ensure latest asset state

    # 🔹 4. Return updated data (FIXED ORDERING)
    updated_asset = db.execute(text("""
    SELECT 
        a.asset_id,
        a.model_id,
        a.serial_number,
        a.purchase_date,
        a.warranty_expiry,
        a.current_status,
        o.id AS org_id,
        o.name AS organization_name,

        COALESCE(am_latest.action_type, 'available') AS asset_status,

        CASE
            WHEN laptop.asset_id IS NOT NULL THEN 'laptop'
            WHEN desktop.asset_id IS NOT NULL THEN 'desktop'
            WHEN keyboard.asset_id IS NOT NULL THEN 'keyboard'
            WHEN mouse.asset_id IS NOT NULL THEN 'mouse'
            WHEN monitor.asset_id IS NOT NULL THEN 'monitor'
            WHEN printer.asset_id IS NOT NULL THEN 'printer'
            WHEN server.asset_id IS NOT NULL THEN 'server'
            WHEN router.asset_id IS NOT NULL THEN 'router'
            WHEN os.asset_id IS NOT NULL THEN 'os'
            WHEN license.asset_id IS NOT NULL THEN 'license'
            WHEN laptop_charger.asset_id IS NOT NULL THEN 'laptop_charger'
            WHEN laptop_stand.asset_id IS NOT NULL THEN 'laptop_stand'
            WHEN network_cables.asset_id IS NOT NULL THEN 'network_cables'
            WHEN network_switch.asset_id IS NOT NULL THEN 'network_switch'
            ELSE 'unknown'
        END AS asset_type

    FROM assets a
    LEFT JOIN organizations o ON a.org_id = o.id

    LEFT JOIN (
        SELECT asset_id, action_type
        FROM (
            SELECT 
                am.asset_id, 
                am.action_type,
                ROW_NUMBER() OVER (
                    PARTITION BY am.asset_id 
                    ORDER BY am.action_date DESC, am.log_id DESC   -- ✅ FIX
                ) AS rn
            FROM assetm.asset_management am
        ) ranked
        WHERE rn = 1
    ) am_latest ON am_latest.asset_id = a.asset_id

    LEFT JOIN (SELECT DISTINCT asset_id FROM laptop) laptop 
        ON laptop.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM desktop) desktop 
        ON desktop.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM keyboard) keyboard 
        ON keyboard.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM mouse) mouse 
        ON mouse.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM monitor) monitor 
        ON monitor.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM printer) printer 
        ON printer.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM server) server 
        ON server.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM router) router 
        ON router.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM os) os 
        ON os.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM license) license 
        ON license.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM laptop_charger) laptop_charger 
        ON laptop_charger.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM laptop_stand) laptop_stand 
        ON laptop_stand.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM network_cables) network_cables 
        ON network_cables.asset_id = a.model_id
    LEFT JOIN (SELECT DISTINCT asset_id FROM network_switch) network_switch 
        ON network_switch.asset_id = a.model_id

    WHERE a.asset_id = :asset_id
    """), {"asset_id": asset_id}).fetchone()

    return dict(updated_asset._mapping)


@router.post("/details")
def add_asset_details(
    data: UpdateModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    print('at starting')
    model = MODEL_MAP.get(data.type)
    
    if not model:
        raise HTTPException(status_code=400, detail="Invalid asset type")

    asset = db.query(Assets).filter(
        Assets.model_id == data.asset_id
    ).first()
    print("data.asset_id (model_id value sent):", data.asset_id)
    print("asset found:", asset)
    print("asset.asset_id (real FK):", asset.asset_id if asset else "NOT FOUND")
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    obj = model(**data.dict(exclude={"type", "asset_id"}))
    obj.asset_id = data.asset_id
    print('data.asset_id after assignment:', data.asset_id)
    print("obj.asset_id before insert:", obj.asset_id)
    db.add(obj)
    db.commit()

    return {
        "message": f"{data.type} details added successfully"
    }



@router.post("/assign")
def assign_asset_to_user(
    data: AssignAssetToUserSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    user = db.query(User).filter(User.id == data.user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    asset = db.query(Assets).filter(
        Assets.asset_id == data.asset_id
    ).first()
    print(Assets.asset_id, data.asset_id,'at post of asset')
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    assignment = AssetManagement(
        user_id=data.user_id,
        asset_id=data.asset_id,
        action_type="assigned",
        assigned_date=datetime.datetime.utcnow()
    )

    db.add(assignment)
    db.commit()

    return {
        "message": "Asset assigned successfully"
    }



@router.get("/users/{user_id}")
def get_assets_by_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    records = db.query(AssetManagement).filter(
        AssetManagement.user_id == user_id
    ).all()

    assets = [record.asset for record in records]

    return {
        "user_id": user_id,
        "assets": assets
    }



@router.post("/logs", response_model=AssetManagementRead)
def create_asset_log(
    data: AssetManagementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    log = AssetManagement(**data.dict())
    

    db.add(log)
    db.commit()
    db.refresh(log)

    return log



# @router.get("/logs", response_model=list[AssetManagementRead])
# def get_logs(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):

#     return db.query(AssetManagement).all()
# @router.get("/logs", response_model=list[AssetManagementRead])
# def get_logs(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):

#     query = db.query(AssetManagement).join(
#         Assets, AssetManagement.asset_id == Assets.asset_id
#     )

    
#     if current_user.is_super_user:
#         logs = query.all()

    
#     else:
#         logs = query.filter(
#             Assets.org_id == current_user.organization_id,
#             # AssetManagement.is_removed == False   # optional
#         ).all()

#     return logs

@router.get("/logs")
def get_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    subquery = db.query(
    AssetManagement,
        func.row_number().over(
            partition_by=AssetManagement.asset_id,
            order_by=[AssetManagement.action_date.desc(),
                     AssetManagement.log_id.desc()]
        ).label("rn")
    ).subquery()

    am_alias = aliased(AssetManagement, subquery)
    query = db.query(
        am_alias,

        # ✅ USER NAME
        User.first_name,
        User.last_name,

        # ✅ ASSET TYPE
        case(
            (Laptop.asset_id != None, 'laptop'),
            (Desktop.asset_id != None, 'desktop'),
            (Keyboard.asset_id != None, 'keyboard'),
            (Mouse.asset_id != None, 'mouse'),
            (Monitor.asset_id != None, 'monitor'),
            (Printer.asset_id != None, 'printer'),
            (Server.asset_id != None, 'server'),
            (Router.asset_id != None, 'router'),
            (Os.asset_id != None, 'os'),
            (License.asset_id != None, 'license'),
            (LaptopCharger.asset_id != None, 'laptop_charger'),
            (LaptopStand.asset_id != None, 'laptop_stand'),
            (NetworkCables.asset_id != None, 'network_cables'),
            (NetworkSwitch.asset_id != None, 'network_switch'),
            else_='unknown'
        ).label("asset_type"),

        # ✅ BRAND
        case(
            (Laptop.asset_id != None, Laptop.cpu_processor),
            (Desktop.asset_id != None, Desktop.cpu_processor),
            (Keyboard.asset_id != None, Keyboard.brand),
            (Mouse.asset_id != None, Mouse.brand),
            (Monitor.asset_id != None, Monitor.resolution),
            (Printer.asset_id != None, Printer.vendor),
            (Server.asset_id != None, Server.hostname),
            (Router.asset_id != None, Router.hostname),
            (Os.asset_id != None, Os.name),
            (License.asset_id != None, License.software_name),
            (LaptopCharger.asset_id != None, LaptopCharger.brand),
            (LaptopStand.asset_id != None, LaptopStand.brand),
            (NetworkCables.asset_id != None, NetworkCables.cable_type),
            (NetworkSwitch.asset_id != None, NetworkSwitch.hostname),
            else_=None
        ).label("brand")

        
        # case(
        #     (Laptop.asset_id != None, Laptop.name),
        #     (Desktop.asset_id != None, Desktop.name),
        #     (Keyboard.asset_id != None, Keyboard.name),
        #     (Mouse.asset_id != None, Mouse.name),
        #     (Monitor.asset_id != None, Monitor.name),
        #     (Printer.asset_id != None, Printer.name),
        #     (Server.asset_id != None, Server.name),
        #     (Router.asset_id != None, Router.name),
        #     (Os.asset_id != None, Os.name),
        #     (License.asset_id != None, License.name),
        #     (LaptopCharger.asset_id != None, LaptopCharger.name),
        #     (LaptopStand.asset_id != None, LaptopStand.name),
        #     (NetworkCables.asset_id != None, NetworkCables.name),
        #     (NetworkSwitch.asset_id != None, NetworkSwitch.name),
        #     else_=None
        # ).label("asset_name")
    )

    # ✅ JOINS
    query = query.join(
    Assets, am_alias.asset_id == Assets.asset_id
    ).join(
    User, am_alias.user_id == User.id
    ).outerjoin(
        Laptop, Laptop.asset_id == Assets.model_id
    ).outerjoin(
        Desktop, Desktop.asset_id == Assets.model_id
    ).outerjoin(
        Keyboard, Keyboard.asset_id == Assets.model_id
    ).outerjoin(
        Mouse, Mouse.asset_id == Assets.model_id
    ).outerjoin(
        Monitor, Monitor.asset_id == Assets.model_id
    ).outerjoin(
        Printer, Printer.asset_id == Assets.model_id
    ).outerjoin(
        Server, Server.asset_id == Assets.model_id
    ).outerjoin(
        Router, Router.asset_id == Assets.model_id
    ).outerjoin(
        Os, Os.asset_id == Assets.model_id
    ).outerjoin(
        License, License.asset_id == Assets.model_id
    ).outerjoin(
        LaptopCharger, LaptopCharger.asset_id == Assets.model_id
    ).outerjoin(
        LaptopStand, LaptopStand.asset_id == Assets.model_id
    ).outerjoin(
        NetworkCables, NetworkCables.asset_id == Assets.model_id
    ).outerjoin(
        NetworkSwitch, NetworkSwitch.asset_id == Assets.model_id
    )

    query = query.filter(subquery.c.rn == 1)
    query = query.filter(am_alias.action_type == "assigned")
    if current_user.is_super_user:
        logs = query.all()
    else:
        logs = query.filter(
            Assets.org_id == current_user.organization_id
        ).all()

    
    result = []

    for row in logs:
        log = row[0]

        result.append({
            # "id": log.id,
            "asset_id": log.asset_id,
            "user_name": f"{row.first_name} {row.last_name}",
            "asset_type": row.asset_type,
            # "asset_name": row.asset_name,
            "brand": row.brand,
            "asset_status": log.action_type,
            "action_date": log.action_date
        })

    return result


@router.get("/logs/{log_id}", response_model=AssetManagementRead)
def get_log(
    log_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    log = db.query(AssetManagement).filter(
        AssetManagement.log_id == log_id
    ).first()

    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    return log



@router.patch("/logs/{log_id}", response_model=AssetManagementRead)
def update_log(
    log_id: int,
    data: AssetManagementUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    log = db.query(AssetManagement).filter(
        AssetManagement.log_id == log_id
    ).first()

    if not log:
        raise HTTPException(status_code=404, detail="Log not found")

    for key, value in data.dict(exclude_unset=True).items():
        setattr(log, key, value)

    db.commit()
    db.refresh(log)

    return log

@router.get("/details/{asset_type}")
def get_asset_details(
    asset_type: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    model = MODEL_MAP.get(asset_type)

    if not model:
        raise HTTPException(status_code=400, detail="Invalid asset type")

    objects = db.query(model).all()

    if not objects:
        raise HTTPException(status_code=404, detail=f"No {asset_type} details found")

    return objects
SCHEMA_MAP = {
    "desktop": DesktopUpdate,
    "monitor": MonitorUpdate,
    "laptop": LaptopUpdate,
    "mouse": MouseUpdate,
    "keyboard": KeyboardUpdate,
    "printer": PrinterUpdate,
    "router": RouterUpdate,
    "server": ServerUpdate,
    "wifi": WifiUpdate,
    "network_cable": NetworkCableUpdate,
    "network_switch": NetworkSwitchUpdate,
    "laptop_charger": LaptopChargerUpdate,
    "laptop_stand": LaptopStandUpdate,
    "os": OSUpdate,
    "license": LicenseUpdate
}
@router.get("/types")
def get_asset_types():
    return {
        "types": list(MODEL_MAP.keys())
    }
@router.get("/sample/{asset_type}")
def get_sample_request_body(asset_type: str):
    model = SCHEMA_MAP.get(asset_type)

    if not model:
        raise HTTPException(status_code=400, detail="Invalid asset type")

    # Generate sample body from schema
    fields = model.schema()["properties"]
    sample = {}
    
    for field, meta in fields.items():
        field_type = meta.get("type", "string")
        if field_type == "integer":
            sample[field] = 0
        elif field_type == "number":
            sample[field] = 0.0
        elif field_type == "boolean":
            sample[field] = True
        else:
            sample[field] = "string"   # default to string

    return sample
@router.post("/details1")
def add_asset_details(
    data: UpdateModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    if data.type not in SCHEMA_MAP:
        raise HTTPException(status_code=400, detail=f"'{data.type}' is not a supported asset type")
    #print("data received:", data)
    # Step 1 — get correct model
    model = MODEL_MAP.get(data.type)
    if not model:
        raise HTTPException(status_code=400, detail="Invalid asset type")
    #print(model,"at the correct")
    # Step 2 — check asset exists
    asset = db.query(Assets).filter(
        Assets.model_id == data.asset_id
    ).first()
    #print("Asset:", asset)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
      
    # Step 3 — save to correct table
    
    # obj = model(**data.dict(exclude={"type", "asset_id"}))
    # obj.asset_id = asset.model_id
    # #print('data.asset_id after assignment:',Assets.model_id, data.asset_id)
    # db.add(obj)
    # db.commit()
    # print(obj,"at the add asset details")
    # return {
    #     "message": f"{data.type} details added successfully"
    # }
     # Step 3 — save to correct table

# Get org_id from org_name if provided
    org_id = None
    if hasattr(data, 'org_name') and data.org_name:
        org = db.query(Organization).filter(Organization.name == data.org_name).first()
        if not org:
            raise HTTPException(status_code=404, detail=f"Organization '{data.org_name}' not found")
        org_id = org.id
 
# Exclude org_name (and type, asset_id) from the type-specific model
    obj = model(**data.dict(exclude={"type", "asset_id", "org_name"}))
    obj.asset_id = asset.model_id
    #print("Assigned asset_id:", obj.asset_id)
    db.add(obj)
    db.commit()

# Step 4 — update org_id on the Assets row if org was provided
    if org_id:
      asset.org_id = org_id
    db.commit()
    print(obj, "at the add asset details")
    return {
        "message": f"{data.type} details added successfully"
    }
# @router.post("/bulk-upload/{asset_type}")
# def bulk_upload(
#     asset_type: str,
#     file: UploadFile = File(...),
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):
#     schema = SCHEMA_MAP.get(asset_type)
#     model = MODEL_MAP.get(asset_type)

#     if not schema or not model:
#         raise HTTPException(status_code=400, detail="Invalid asset type")

#     contents = file.file.read()
#     df = pd.read_excel(bytes(contents))
#     df = df.where(pd.notnull(df), None)

#     success = 0
#     errors = []

#     for idx, row in df.iterrows():
#         try:
#             row_dict = row.to_dict()

#             # 🔥 Validate using schema of that type
#             data = schema(**row_dict)

#             # 🔥 Now reuse your logic manually
#             asset = db.query(Assets).filter(
#                 Assets.model_id == data.asset_id
#             ).first()

#             if not asset:
#                 raise Exception(f"Asset not found: {data.asset_id}")

#             org_id = None
#             if hasattr(data, "org_name") and data.org_name:
#                 org = db.query(Organization).filter(
#                     Organization.name == data.org_name
#                 ).first()

#                 if not org:
#                     raise Exception(f"Org not found: {data.org_name}")

#                 org_id = org.id

#             obj = model(**data.dict(exclude={"asset_id", "org_name"}))
#             obj.asset_id = asset.model_id

#             db.add(obj)

#             if org_id:
#                 asset.org_id = org_id

#             success += 1

#         except Exception as e:
#             errors.append({
#                 "row": idx + 1,
#                 "error": str(e)
#             })

#     db.commit()

#     return {
#         "type": asset_type,
#         "inserted": success,
#         "errors": errors
#     }
@router.get("/lists")
def get_assets(type: str = Query(None), db: Session = Depends(get_db)):
    try:
        # ───── GET BY TYPE ─────
        if type:
            model = MODEL_MAP.get(type.lower())

            if not model:
                raise HTTPException(status_code=400, detail="Invalid asset type")

            rows = db.query(model).all()

            data = []
            for row in rows:
                obj = row.__dict__.copy()
                obj.pop("_sa_instance_state", None)  # remove SQLAlchemy internal
                data.append(obj)

            return {
                "type": type,
                "count": len(data),
                "assets": data
            }

        # ───── GET ALL TYPES ─────
        all_data = []

        for t, model in MODEL_MAP.items():
            rows = db.query(model).all()

            for row in rows:
                obj = row.__dict__.copy()
                obj.pop("_sa_instance_state", None)
                obj["asset_type"] = t  # add type info
                all_data.append(obj)

        return {
            "count": len(all_data),
            "assets": all_data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
