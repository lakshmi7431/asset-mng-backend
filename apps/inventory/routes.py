import io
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
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File,Query
from typing import Optional
from pydantic import BaseModel, ValidationError
from datetime import datetime
from .schemas import MonitorUpdate, OSUpdate, DesktopUpdate,LicenseUpdate, LaptopUpdate, MouseUpdate, KeyboardUpdate, PrinterUpdate, RouterUpdate, ServerUpdate, WifiUpdate, NetworkCableUpdate, NetworkSwitchUpdate, LaptopChargerUpdate, LaptopStandUpdate
from sqlalchemy import text, case, or_
from settings.db import get_db
from apps.users.dependencies import admin_only,admin_or_superadmin_required
from models.users import User
from sqlalchemy.orm import Session
from models.organizations import Organization
from sqlalchemy import func
from sqlalchemy.orm import aliased
from sqlalchemy.orm import joinedload

from pathlib import Path

import pandas as pd

router = APIRouter()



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

MODEL_REQUIRED_COLUMNS = {
    "mouse": REQUIRED_BULK_UPLOAD_COLUMNS,
    "keyboard": REQUIRED_BULK_UPLOAD_COLUMNS,
    "desktop": REQUIRED_BULK_UPLOAD_COLUMNS,
    "laptop": REQUIRED_BULK_UPLOAD_COLUMNS,
    "monitor": REQUIRED_BULK_UPLOAD_COLUMNS,
    "printer": REQUIRED_BULK_UPLOAD_COLUMNS,
    "router": REQUIRED_BULK_UPLOAD_COLUMNS,
    "server": REQUIRED_BULK_UPLOAD_COLUMNS,
    "wifi": REQUIRED_BULK_UPLOAD_COLUMNS,
    "network_cable": REQUIRED_BULK_UPLOAD_COLUMNS,
    "network_switch": REQUIRED_BULK_UPLOAD_COLUMNS,
    "laptop_charger": REQUIRED_BULK_UPLOAD_COLUMNS,
    "laptop_stand": REQUIRED_BULK_UPLOAD_COLUMNS,
    "os": REQUIRED_BULK_UPLOAD_COLUMNS,
    "license": REQUIRED_BULK_UPLOAD_COLUMNS
}


def _normalize_excel_value(value):
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.date()
    return value


class RepairCompleteSchema(BaseModel):
    notes: Optional[str] = None  # admin comment about the repair
    repair_start_date: Optional[str] = None  # when repair started

def _build_asset_payload(row):
    for date_col in ["purchase_date", "warranty_expiry"]:
        if date_col in row and isinstance(row[date_col], str):
            try:
                row[date_col] = datetime.strptime(row[date_col], "%d/%m/%Y").date()
            except ValueError:
                pass
    return row


def _normalize_excel_value(value):
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass  # value is not scalar, skip isna check
    if isinstance(value, float) and (value != value):  # NaN check
        return None
    import math
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    if isinstance(value, pd.Timestamp):
        return value.date()
    return value





@router.post("/bulk-upload")
async def bulk_upload_assets(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
   
    allowed_extensions = {".xlsx", ".xls"}
    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only .xlsx or .xls files are supported",
        )

    try:
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        df = df.dropna(how="all")                      # drop fully-empty rows
        df = df.where(pd.notnull(df), None)            # NaN → None (safe JSON)
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to read Excel file: {exc}",
        ) from exc

    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="The uploaded Excel file is empty",
        )


    df.columns = [str(c).strip().lower() for c in df.columns]
    available_columns = set(df.columns)

   
    if "organization_name" in available_columns and "org_name" not in available_columns:
        df.rename(columns={"organization_name": "org_name"}, inplace=True)
        available_columns = set(df.columns)

    required_with_org = REQUIRED_BULK_UPLOAD_COLUMNS | {"org_name"}
    missing_columns = sorted(required_with_org - available_columns)

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Missing required columns in Excel file",
                "missing_columns": missing_columns,
                "required_columns": sorted(required_with_org),
            },
        )

  
    if "asset_type" in df.columns:
        df["asset_type"] = df["asset_type"].apply(
            lambda v: v.strip().lower() if isinstance(v, str) else v
        )

 
    inserted = 0
    errors = []

    for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
        payload = _build_asset_payload(row)

     
        try:
            validated_payload = AssetBase.model_validate(payload)
        except ValidationError as exc:
            errors.append({
                "row": row_number,
                "serial_number": payload.get("serial_number"),
                "error": "Invalid row data",
                "details": exc.errors(),
            })
            continue

     
        asset_type = (
            validated_payload.asset_type.strip().lower()
            if validated_payload.asset_type
            else None
        )

        if not asset_type:
            errors.append({
                "row": row_number,
                "serial_number": validated_payload.serial_number,
                "error": "asset_type is missing or empty",
            })
            continue

        if asset_type not in MODEL_MAP:
            errors.append({
                "row": row_number,
                "serial_number": validated_payload.serial_number,
                "error": (
                    f"Unsupported asset_type '{asset_type}'. "
                    f"Allowed types: {sorted(MODEL_MAP.keys())}"
                ),
            })
            continue

        inventory_model = MODEL_MAP[asset_type]
        model_obj = (
            db.query(inventory_model)
            .filter(inventory_model.asset_id == validated_payload.model_id)
            .first()
        )
        if not model_obj:
            errors.append({
                "row": row_number,
                "serial_number": validated_payload.serial_number,
                "error": (
                    f"No {asset_type} spec found with model_id "
                    f"'{validated_payload.model_id}'. "
                    f"Create the model first before uploading assets."
                ),
            })
            continue

        org = (
            db.query(Organization)
            .filter(
                Organization.name == validated_payload.org_name,
                Organization.is_removed.is_(False) ,
            )
            .first()
        )
        if not org:
            errors.append({
                "row": row_number,
                "serial_number": validated_payload.serial_number,
                "error": f"Organization '{validated_payload.org_name}' not found",
            })
            continue

        existing_asset = (
            db.query(Assets)
            .filter(Assets.serial_number == validated_payload.serial_number)
            .first()
        )
        if existing_asset:
            errors.append({
                "row": row_number,
                "serial_number": validated_payload.serial_number,
                "error": "Asset with this serial number already exists",
            })
            continue

        asset_data = validated_payload.model_dump(exclude={"org_name"})
        asset_data["org_id"] = org.id
        asset_data["asset_type"] = asset_type          # store normalized value

        db.add(Assets(**asset_data))
        inserted += 1

 
    if inserted:
        db.commit()
    else:
        db.rollback()

    return {
        "message": "Asset bulk upload processed",
        "file_name": file.filename,
        "total_rows": len(df),
        "inserted": inserted,
        "failed": len(errors),
        "errors": errors,
        "required_columns": sorted(required_with_org),
    }
@router.post("/", response_model=AssetOut)
def create_asset(payload: AssetBase, db: Session = Depends(get_db)):


    if payload.asset_type not in MODEL_MAP:
        raise HTTPException(status_code=400, detail=f"Invalid asset_type '{payload.asset_type}'")


    inventory_model = MODEL_MAP[payload.asset_type]
    model_obj = db.query(inventory_model).filter(
        inventory_model.asset_id == payload.model_id  # ✅ now works because inventory is standalone
    ).first()
    if not model_obj:
        raise HTTPException(
            status_code=404,
            detail=f"No {payload.asset_type} spec found with id {payload.model_id}. Create spec first via POST /details1"
        )


    org = db.query(Organization).filter(Organization.name == payload.org_name).first()
    if not org:
        raise HTTPException(status_code=404, detail=f"Organization '{payload.org_name}' not found")


    try:
        asset = Assets(
            model_id=payload.model_id,
            serial_number=payload.serial_number,
            purchase_date=payload.purchase_date,
            warranty_expiry=payload.warranty_expiry,
            current_status=payload.current_status,
            asset_type=payload.asset_type,
            org_id=org.id
        )
        db.add(asset)
        db.commit()
        db.refresh(asset)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


    asset = (
        db.query(Assets)
        .options(joinedload(Assets.organization))
        .filter(Assets.asset_id == asset.asset_id)
        .first()
    )

    return AssetOut.from_orm_with_org(asset)
@router.get("")
async def get_assets(db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())):
    

    if current_user.role.name.lower() == "superadmin":

        org_filter = ""
        params = {"organization_id": None}
    else:

        org_filter = "AND a.org_id = :organization_id"
        params = {"organization_id": current_user.organization_id}


        query = text(f"""
    SELECT 
        a.asset_id,
        a.model_id,
        a.serial_number,
        a.purchase_date,
        a.warranty_expiry,
        a.current_status,
        o.name AS organization_name,
        COALESCE(am_latest.action_type, 'available') AS asset_status,
        a.asset_type,

        CASE 
            WHEN a.asset_type = 'laptop' THEN l.brand
            WHEN a.asset_type = 'printer' THEN p.vendor
            WHEN a.asset_type = 'router' THEN r.brand
            WHEN a.asset_type = 'server' THEN s.brand
            WHEN a.asset_type = 'desktop' THEN d.brand
            WHEN a.asset_type = 'monitor' THEN m.brand
            WHEN a.asset_type = 'keyboard' THEN k.brand
            WHEN a.asset_type = 'mouse' THEN mo.brand
            WHEN a.asset_type = 'os' THEN os.name
            WHEN a.asset_type = 'license' THEN li.software_name
            WHEN a.asset_type = 'laptop_charger' THEN lc.brand
            WHEN a.asset_type = 'laptop_stand' THEN ls.brand
            WHEN a.asset_type = 'network_cable' THEN network_cables.cable_type
            WHEN a.asset_type = 'network_switch' THEN network_switch.brand
            WHEN a.asset_type = 'wifi' THEN wifi.brand
            ELSE NULL
        END AS brand

    FROM assets a                                          
    LEFT JOIN organizations o ON a.org_id = o.id  

    LEFT JOIN laptop l ON l.asset_id = a.model_id
    LEFT JOIN printer p ON p.asset_id = a.model_id
    LEFT JOIN router r ON r.asset_id = a.model_id
    LEFT JOIN server s ON s.asset_id = a.model_id
    LEFT JOIN desktop d ON d.asset_id = a.model_id
    LEFT JOIN monitor m ON m.asset_id = a.model_id
    LEFT JOIN keyboard k ON k.asset_id = a.model_id
    LEFT JOIN mouse mo ON mo.asset_id = a.model_id
    LEFT JOIN os os ON os.asset_id = a.model_id
    LEFT JOIN license li ON li.asset_id = a.model_id
    LEFT JOIN laptop_charger lc ON lc.asset_id = a.model_id
    LEFT JOIN laptop_stand ls ON ls.asset_id = a.model_id
    LEFT JOIN network_cables ON network_cables.asset_id = a.model_id
    LEFT JOIN network_switch ON network_switch.asset_id = a.model_id
    LEFT JOIN wifi ON wifi.asset_id = a.model_id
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
            FROM asset_management am
        ) ranked
        WHERE rn = 1
    ) am_latest ON am_latest.asset_id = a.asset_id

    WHERE (1=1) {org_filter}
    ORDER BY a.purchase_date DESC
""")
    
        result = db.execute(query, params).fetchall()
    return [dict(row._mapping) for row in result]























@router.patch("/{asset_id}", response_model=AssetOut)
def update_asset(
    asset_id: int,
    data: AssetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    asset = db.query(Assets).filter(
        Assets.asset_id == asset_id
    ).first()

    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    update_data = data.dict(exclude_unset=True)


    for key, value in update_data.items():
        if key != "asset_status":
            setattr(asset, key, value)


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
            action_date=datetime.now()
        )
        db.add(new_log)

    db.commit()
    db.refresh(asset)   # ✅ ensure latest asset state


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
    if asset.current_status == " In repair":
        raise HTTPException(
            status_code=400,
            detail="Asset is currently under maintenance/repair and cannot be assigned. Admin must change status to 'active' first."
        )
    assignment = AssetManagement(
        user_id=data.user_id,
        asset_id=data.asset_id,
        action_type="assigned",

        assigned_date=datetime.utcnow()
    )
    print("Creating assignment record:", assignment)
    db.add(assignment)
    db.commit()

    return {
        "assignment_id": assignment.log_id,
        "assigned_user_id": data.user_id,
        "assigned_asset_id": data.asset_id,
        "asset_type": asset.asset_type,  # 🔥 include asset type in response
        "message": "Asset assigned successfully"
    }
@router.patch("/{asset_id}/status")
def update_asset_status(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    """Admin-only: Change asset status from repair to active"""

    asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")


    if asset.current_status != "In repair":
        raise HTTPException(
            status_code=400,
            detail=f"Asset status is '{asset.current_status}'. Only 'repair' assets can be changed to 'active'."
        )


    asset.current_status = "active"


    log = AssetManagement(
        asset_id=asset.asset_id,
        user_id=current_user.id,
        action_type="available",
        action_date=datetime.now(),
        notes="Status changed from repair to active by admin"
    )
    db.add(log)
    db.commit()
    db.refresh(asset)

    return {
        "message": f"Asset {asset_id} status updated from 'repair' to 'active'",
        "asset_id": asset_id,
        "current_status": asset.current_status
    }

@router.post("/unassign")
def unassign_asset_from_user(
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

    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")


    unassignment = AssetManagement(
        user_id=data.user_id,
        asset_id=data.asset_id,
        action_type="available",
        return_date=datetime.utcnow()
    )

    db.add(unassignment)
    db.commit()

    return {
        "message": "Asset unassigned successfully"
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


@router.get("/logs")
def get_logs(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    subquery = db.query(
        AssetManagement,
        func.row_number().over(
            partition_by=AssetManagement.asset_id,
            order_by=[
                AssetManagement.action_date.desc(),
                AssetManagement.log_id.desc()
            ]
        ).label("rn")
    ).subquery()

    am_alias = aliased(AssetManagement, subquery)

    query = db.query(
        am_alias,
        User.first_name,
        User.last_name,
        Assets.asset_type.label("asset_type"),

        case(
            (Assets.asset_type == "keyboard",       Keyboard.brand),
            (Assets.asset_type == "laptop",         Laptop.brand),
            (Assets.asset_type == "desktop",        Desktop.brand),
            (Assets.asset_type == "mouse",          Mouse.brand),
            (Assets.asset_type == "monitor",        Monitor.brand),
            (Assets.asset_type == "printer",        Printer.vendor),
            (Assets.asset_type == "server",         Server.hostname),
            (Assets.asset_type == "router",         Router.hostname),
            (Assets.asset_type == "os",             Os.name),
            (Assets.asset_type == "license",        License.software_name),
            (Assets.asset_type == "laptop_charger", LaptopCharger.brand),
            (Assets.asset_type == "laptop_stand",   LaptopStand.brand),
            (Assets.asset_type == "network_cable", NetworkCables.cable_type),
            (Assets.asset_type == "network_switch", NetworkSwitch.brand),
            (Assets.asset_type == "wifi",           Wifi.brand),
            else_=None
        ).label("brand")

    ).join(
        Assets, am_alias.asset_id == Assets.asset_id
    ).join(
        User, am_alias.user_id == User.id


    ).outerjoin(Keyboard,      Keyboard.asset_id      == Assets.model_id
    ).outerjoin(Mouse,         Mouse.asset_id         == Assets.model_id
    ).outerjoin(Laptop,        Laptop.asset_id        == Assets.model_id
    ).outerjoin(Desktop,       Desktop.asset_id       == Assets.model_id
    ).outerjoin(Monitor,       Monitor.asset_id       == Assets.model_id
    ).outerjoin(Printer,       Printer.asset_id       == Assets.model_id
    ).outerjoin(Server,        Server.asset_id        == Assets.model_id
    ).outerjoin(Router,        Router.asset_id        == Assets.model_id
    ).outerjoin(Os,            Os.asset_id            == Assets.model_id
    ).outerjoin(License,       License.asset_id       == Assets.model_id
    ).outerjoin(LaptopCharger, LaptopCharger.asset_id == Assets.model_id
    ).outerjoin(LaptopStand,   LaptopStand.asset_id   == Assets.model_id
    ).outerjoin(NetworkCables, NetworkCables.asset_id == Assets.model_id
    ).outerjoin(NetworkSwitch, NetworkSwitch.asset_id == Assets.model_id
    ).outerjoin(Wifi,          Wifi.asset_id          == Assets.model_id
    )

    query = query.filter(subquery.c.rn == 1)
    query = query.filter(am_alias.action_type == "assigned")

    if not current_user.is_super_user:
        query = query.filter(
            Assets.org_id == current_user.organization_id,
            User.organization_id == current_user.organization_id
        )


    from sqlalchemy.dialects import postgresql
    print(
        query.statement.compile(
            dialect=postgresql.dialect(),
            compile_kwargs={"literal_binds": True}
        )
    )

    logs = query.all()

    result = []
    for row in logs:
        print(row, 'at the logs path')
        log = row[0]
        result.append({
            "asset_id":     log.asset_id,
            "user_name":    f"{row.first_name} {row.last_name}",
            "asset_type":   row.asset_type,
            "brand":        row.brand,
            "asset_status": log.action_type,
            "action_date":  log.action_date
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
class SendToRepairSchema(BaseModel):
    notes: Optional[str] = None









































@router.post("/details1")
def add_asset_detail(
    data: UpdateModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    if data.type not in SCHEMA_MAP:
        raise HTTPException(status_code=400, detail=f"'{data.type}' is not a supported asset type")


    model = MODEL_MAP.get(data.type)
    if not model:
        raise HTTPException(status_code=400, detail="Invalid asset type")


    existing = db.query(model).filter(model.asset_id == data.asset_id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"{data.type} spec already exists")


    obj = model(**data.dict(exclude={"type", "org_name"}))
    db.add(obj)
    db.commit()
    db.refresh(obj)

    return {
        "message": f"{data.type} spec created successfully",
        "model_id": obj.asset_id   # ✅ return this — frontend uses it to create asset
    }
@router.get("/lists")
def get_asset(type: str = Query(None), db: Session = Depends(get_db)):
    try:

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
@router.post("/bulk-upload-inventory/{asset_type}")
def bulk_upload_inventory(
    asset_type: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):

    if asset_type not in MODEL_MAP:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid asset type '{asset_type}'. Valid types: {list(MODEL_MAP.keys())}"
        )

    inventory_model = MODEL_MAP[asset_type]
    required_columns = MODEL_REQUIRED_COLUMNS[asset_type]


    file_extension = Path(file.filename or "").suffix.lower()
    if file_extension not in {".xlsx", ".xls"}:
        raise HTTPException(
            status_code=400,
            detail="Only .xlsx or .xls files are supported"
        )


    try:
        contents = file.file.read()          # read raw bytes
        df = pd.read_excel(io.BytesIO(contents))
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to read Excel file: {exc}"
        )

    if df.empty:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")

    df.columns = [str(col).strip() for col in df.columns]


    missing = sorted(required_columns - set(df.columns))
    if missing:
        raise HTTPException(
            status_code=400,
            detail={
                "message": f"Missing required columns for '{asset_type}'",
                "missing_columns": missing,
                "required_columns": sorted(required_columns)
            }
        )

    inserted = 0
    errors = []

    for row_number, row in enumerate(df.to_dict(orient="records"), start=2):


        normalized = {
            col: _normalize_excel_value(row.get(col))
            for col in required_columns
        }

        asset_id = normalized.get("asset_id")


        existing = db.query(inventory_model).filter(
            inventory_model.asset_id == asset_id
        ).first()
        if existing:
            errors.append({
                "row": row_number,
                "asset_id": asset_id,
                "error": f"{asset_type} model with asset_id {asset_id} already exists"
            })
            continue


        try:
            obj = inventory_model(**normalized)
            db.add(obj)
            inserted += 1
        except Exception as e:
            errors.append({
                "row": row_number,
                "asset_id": asset_id,
                "error": str(e)
            })
            continue


    if inserted:
        db.commit()
    else:
        db.rollback()

    return {
        "message": f"Bulk upload for '{asset_type}' inventory processed",
        "asset_type": asset_type,
        "file_name": file.filename,
        "inserted": inserted,
        "failed": len(errors),
        "errors": errors,
        "required_columns": sorted(required_columns)
    }

@router.get("/assets-filtered")
async def get_assets_filtered(
    organization_id: Optional[int] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    """Get assets with organization filtering based on logged-in user"""
    query = db.query(Assets)
    

    if current_user.role.name.lower() != "superadmin":

        query = query.filter(Assets.org_id == current_user.organization_id)
    elif organization_id:

        query = query.filter(Assets.org_id == organization_id)
    

    if status:
        query = query.filter(Assets.current_status == status)
    if search:
        query = query.filter(
            or_(
                Assets.serial_number.ilike(f"%{search}%"),
                Assets.asset_type.ilike(f"%{search}%")
            )
        )
    
    assets = query.all()
    return assets


@router.get("/assets/stats")
async def get_asset_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    """Get asset stats filtered by user's organization"""
    
    try:

        org_id_filter = None if current_user.role.name.lower() == "superadmin" else current_user.organization_id
        

        assets_query = db.query(Assets)
        if org_id_filter:
            assets_query = assets_query.filter(Assets.org_id == org_id_filter)
        
        assets = assets_query.all()
        total = len(assets)
        

        assigned = 0
        for asset in assets:

            latest_action = db.query(AssetManagement).filter(
                AssetManagement.asset_id == asset.asset_id
            ).order_by(
                AssetManagement.action_date.desc()
            ).first()
            

            if latest_action and latest_action.action_type == "assigned":
                assigned += 1
        
        unassigned = total - assigned
        
        return {
            "total": total,
            "assigned": assigned,
            "unassigned": unassigned
        }
        
    except Exception as e:
        print(f"Error in get_asset_stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/assets/{asset_id}/history")
async def get_asset_history(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    """Get asset history with assigned user names and action performers"""
    

    asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    if current_user.role.name.lower() != "superadmin" and asset.org_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="Access denied")
    

    history = db.query(AssetManagement).filter(
        AssetManagement.asset_id == asset_id
    ).order_by(AssetManagement.action_date.asc()).all()
    

    result = []
    
    for record in history:
        assigned_user = None
        action_performer = None


        if record.action_type == "assigned" and record.user_id:
            user = db.query(User).filter(User.id == record.user_id).first()
            if user:
                assigned_user = {
                    "id": user.id,
                    "name": f"{user.first_name} {user.last_name}".strip(),
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name
                }


        if record.action_type in ["available", "repair", "repair_completed"] and record.user_id:
            performer = db.query(User).filter(User.id == record.user_id).first()
            if performer:
                action_performer = {
                    "id": performer.id,
                    "name": f"{performer.first_name} {performer.last_name}".strip(),
                    "email": performer.email,
                    "first_name": performer.first_name,
                    "last_name": performer.last_name
                }


        history_item = {
            "log_id": record.log_id,
            "asset_id": record.asset_id,
            "action_type": record.action_type,
            "action_date": record.action_date,
            "notes": record.notes,
            "assigned_date": record.assigned_date if record.action_type == "assigned" else None,
            "return_date": record.return_date if record.action_type == "available" else None,
            "performed_by": action_performer["name"] if action_performer else None,
            "performed_by_email": action_performer["email"] if action_performer else None,
        }
        print(record.notes, 'record.notes in history')

        if record.action_type == "assigned":
            history_item["assigned_to"] = assigned_user
            history_item["user_name"] = assigned_user["name"] if assigned_user else None
            history_item["user_email"] = assigned_user["email"] if assigned_user else None

        elif record.action_type == "available":
            history_item["unassigned_by"] = action_performer
            history_item["unassigned_by_name"] = action_performer["name"] if action_performer else None
            history_item["assigned_to"] = None

        elif record.action_type == "repair":
            history_item["sent_to_repair_by"] = action_performer
            history_item["sent_to_repair_by_name"] = action_performer["name"] if action_performer else None

        elif record.action_type == "repair_completed":
            history_item["repaired_by"] = action_performer
            history_item["repaired_by_name"] = action_performer["name"] if action_performer else None

        result.append(history_item)
    
    return result


@router.patch("/{asset_id}/status")
def update_asset_statu(
    asset_id: int,
    data: RepairCompleteSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    """Admin-only: Change asset status from repair to active with repair notes"""

    asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")


    if asset.current_status != "In repair":
        raise HTTPException(
            status_code=400,
            detail=f"Asset status is '{asset.current_status}'. Only 'In repair' assets can be changed to active."
        )


    duration_note = ""
    if data.repair_start_date:
        try:
            from datetime import datetime as dt
            start = dt.strptime(data.repair_start_date, "%Y-%m-%d")
            end = dt.now()
            days = (end - start).days
            duration_note = f" | Repair duration: {days} day(s)"
        except Exception:
            pass


    full_notes = f"Marked active by admin after repair{duration_note}"
    if data.notes:
        full_notes += f" | Admin comment: {data.notes}"


    asset.current_status = "active"


    log = AssetManagement(
        asset_id=asset.asset_id,
        user_id=current_user.id,
        action_type="repair_completed",
        action_date=datetime.now(),
        notes=full_notes
    )
    db.add(log)
    db.commit()
    db.refresh(asset)

    return {
        "message": f"Asset {asset_id} marked as active",
        "asset_id": asset_id,
        "current_status": asset.current_status,
        "notes": full_notes
    }
@router.patch("/{asset_id}/repair")
def send_asset_to_repair(
    asset_id: int,
    data: SendToRepairSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    """Admin-only: Mark an active asset as In repair and log reason"""

    asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    if asset.current_status != "active":
        raise HTTPException(
            status_code=400,
            detail=f"Only active assets can be sent to repair. Current status: '{asset.current_status}'"
        )


    asset.current_status = "In repair"


    full_notes = "Sent to repair by admin."
    if data.notes:

        full_notes = {data.notes}
 
        print(full_notes, 'full_notes in send_asset_to_repair') 

        log = AssetManagement(
        asset_id=asset.asset_id,
        user_id=current_user.id,
        action_type="repair",
        action_date=datetime.now(),
        notes=full_notes
    )
    db.add(log)
    db.commit()
    db.refresh(asset)

    return {
        "message": f"Asset {asset_id} marked as In repair",
        "asset_id": asset_id,
        "current_status": asset.current_status
    }

@router.get("/debug-keyboard")
def debug_keyboard(db: Session = Depends(get_db)):
    

    keyboard_row = db.query(Keyboard).filter(Keyboard.asset_id == 2).first()
    print("Keyboard row:", keyboard_row)
    if keyboard_row:
        print("brand:", keyboard_row.brand)


    asset_row = db.query(Assets).filter(Assets.asset_id == 2).first()
    print("Asset row:", asset_row)
    if asset_row:
        print("asset_type:", asset_row.asset_type)


    am_rows = db.query(AssetManagement).filter(AssetManagement.asset_id == 2).all()
    print("AM rows:")
    for r in am_rows:
        print(f"  log_id={r.log_id}, action_type={r.action_type}, action_date={r.action_date}")

    return {
        "keyboard": str(keyboard_row),
        "keyboard_brand": keyboard_row.brand if keyboard_row else "NO ROW FOUND",
        "asset_type": asset_row.asset_type if asset_row else "NO ROW FOUND",
        "am_rows": [
            {"log_id": r.log_id, "action_type": r.action_type}
            for r in am_rows
        ]
    }