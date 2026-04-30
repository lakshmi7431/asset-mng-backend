from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from sqlalchemy.orm import Session
import datetime
from pathlib import Path
from typing import List, Optional
import io
import pandas as pd
from pydantic import ValidationError,BaseModel
from datetime import datetime
from .schemas import MonitorUpdate, OSUpdate, DesktopUpdate,LicenseUpdate, MonitorUpdate, LaptopUpdate, MouseUpdate, KeyboardUpdate, PrinterUpdate, RouterUpdate, ServerUpdate, WifiUpdate, NetworkCableUpdate, NetworkSwitchUpdate, LaptopChargerUpdate, LaptopStandUpdate
from sqlalchemy import text, case, or_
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
from sqlalchemy import func, distinct
from sqlalchemy.orm import aliased
from sqlalchemy.orm import joinedload
import io
from pathlib import Path

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import ValidationError
from sqlalchemy.orm import Session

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


# def _build_asset_payload(row: dict) -> dict:
#     return {
#         "model_id": _normalize_excel_value(row.get("model_id")),
#         "serial_number": _normalize_excel_value(row.get("serial_number")),
#         "purchase_date": _normalize_excel_value(row.get("purchase_date")),
#         "warranty_expiry": _normalize_excel_value(row.get("warranty_expiry")),
#         "current_status": _normalize_excel_value(row.get("current_status")),
#         "org_name": _normalize_excel_value(
#             row.get("org_name", row.get("organization_name"))
#         ),
#     }
class SendToRepairSchema(BaseModel):
    notes: Optional[str] = None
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


# @router.post("/bulk-upload")
# async def bulk_upload_assets(file: UploadFile = File(...), db: Session = Depends(get_db)):
#     allowed_extensions = {".xlsx", ".xls"}
#     file_extension = Path(file.filename or "").suffix.lower()

#     if file_extension not in allowed_extensions:
#         raise HTTPException(
#             status_code=400,
#             detail="Only .xlsx or .xls files are supported",
#         )
    
#     try:
#         contents = await file.read()          # ✅ async read
#         df = pd.read_excel(io.BytesIO(contents))
#     except Exception as exc:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Unable to read Excel file: {exc}",
#         ) from exc

#     if df.empty:
#         raise HTTPException(status_code=400, detail="The uploaded Excel file is empty")

#     df.columns = [str(column).strip().lower() for column in df.columns]
#     available_columns = set(df.columns)
#     missing_columns = sorted(REQUIRED_BULK_UPLOAD_COLUMNS - available_columns)

#     if "org_name" not in available_columns and "organization_name" not in available_columns:
#         missing_columns.append("org_name")

#     if missing_columns:
#         raise HTTPException(
#             status_code=400,
#             detail={
#                 "message": "Missing required columns in Excel file",
#                 "missing_columns": missing_columns,
#                 "required_columns": sorted(REQUIRED_BULK_UPLOAD_COLUMNS | {"org_name"}),
#             },
#         )

#     inserted = 0
#     errors = []

#     for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
#         payload = _build_asset_payload(row)

#         try:
#             validated_payload = AssetBase.model_validate(payload)
#         except ValidationError as exc:
#             errors.append(
#                 {
#                     "row": row_number,
#                     "serial_number": payload.get("serial_number"),
#                     "error": "Invalid row data",
#                     "details": exc.errors(),
#                 }
#             )
#             continue

#         org = (
#             db.query(Organization)
#             .filter(
#                 Organization.name == validated_payload.org_name,
#                 Organization.is_removed == False,
#             )
#             .first()
#         )
#         if not org:
#             errors.append(
#                 {
#                     "row": row_number,
#                     "serial_number": validated_payload.serial_number,
#                     "error": f"Organization '{validated_payload.org_name}' not found",
#                 }
#             )
#             continue

#         existing_asset = (
#             db.query(Assets)
#             .filter(Assets.serial_number == validated_payload.serial_number)
#             .first()
#         )
#         if existing_asset:
#             errors.append(
#                 {
#                     "row": row_number,
#                     "serial_number": validated_payload.serial_number,
#                     "error": "Asset with this serial number already exists",
#                 }
#             )
#             continue

#         asset_data = validated_payload.model_dump(exclude={"org_name"})
#         asset_data["org_id"] = org.id

#         asset = Assets(**asset_data)
#         db.add(asset)
#         inserted += 1

#     if inserted:
#         db.commit()
#     else:
#         db.rollback()

#     return {
#         "message": "Asset bulk upload processed",
#         "file_name": file.filename,
#         "inserted": inserted,
#         "failed": len(errors),
#         "errors": errors,
#         "required_columns": sorted(REQUIRED_BULK_UPLOAD_COLUMNS | {"org_name"}),
#     }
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
    # ─────────────────────────────────────────────
    # STEP 1 — Validate file extension
    # ─────────────────────────────────────────────
    allowed_extensions = {".xlsx", ".xls"}
    file_extension = Path(file.filename or "").suffix.lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only .xlsx or .xls files are supported",
        )

    # ─────────────────────────────────────────────
    # STEP 2 — Read Excel into DataFrame
    # ─────────────────────────────────────────────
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

    # ─────────────────────────────────────────────
    # STEP 3 — Normalize column names
    # ─────────────────────────────────────────────
    df.columns = [str(c).strip().lower() for c in df.columns]
    available_columns = set(df.columns)

    # ─────────────────────────────────────────────
    # STEP 4 — Handle org_name / organization_name alias
    # ─────────────────────────────────────────────
    if "organization_name" in available_columns and "org_name" not in available_columns:
        df.rename(columns={"organization_name": "org_name"}, inplace=True)
        available_columns = set(df.columns)

    # ─────────────────────────────────────────────
    # STEP 5 — Validate required columns
    # ─────────────────────────────────────────────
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

    # ─────────────────────────────────────────────
    # STEP 6 — Normalize asset_type column values
    #           (fixes case-mismatch: "Desktop" → "desktop")
    # ─────────────────────────────────────────────
    if "asset_type" in df.columns:
        df["asset_type"] = df["asset_type"].apply(
            lambda v: v.strip().lower() if isinstance(v, str) else v
        )

    # ─────────────────────────────────────────────
    # STEP 7 — Row-by-row processing
    # ─────────────────────────────────────────────
    inserted = 0
    errors = []

    for row_number, row in enumerate(df.to_dict(orient="records"), start=2):
        payload = _build_asset_payload(row)

        # 7a — Pydantic validation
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

        # 7b — asset_type must be present and known
        #       (was silently skipped before → root cause of the bug)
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

        # 7c — model_id must exist in the correct inventory table
        #       (was only checked when asset_type was in MODEL_MAP — now guaranteed)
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

        # 7d — Organization must exist and be active
        org = (
            db.query(Organization)
            .filter(
                Organization.name == validated_payload.org_name,
                Organization.is_removed == False,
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

        # 7e — Duplicate serial number check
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

        # 7f — All checks passed → stage for insert
        asset_data = validated_payload.model_dump(exclude={"org_name"})
        asset_data["org_id"] = org.id
        asset_data["asset_type"] = asset_type          # store normalized value

        db.add(Assets(**asset_data))
        inserted += 1

    # ─────────────────────────────────────────────
    # STEP 8 — Commit or rollback
    # ─────────────────────────────────────────────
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

    # Step 1 — Validate asset_type
    if payload.asset_type not in MODEL_MAP:
        raise HTTPException(status_code=400, detail=f"Invalid asset_type '{payload.asset_type}'")

    # Step 2 — Validate model_id exists in the correct inventory table
    inventory_model = MODEL_MAP[payload.asset_type]
    model_obj = db.query(inventory_model).filter(
        inventory_model.asset_id == payload.model_id  # ✅ now works because inventory is standalone
    ).first()
    if not model_obj:
        raise HTTPException(
            status_code=404,
            detail=f"No {payload.asset_type} spec found with id {payload.model_id}. Create spec first via POST /details1"
        )

    # Step 3 — Look up org
    org = db.query(Organization).filter(Organization.name == payload.org_name).first()
    if not org:
        raise HTTPException(status_code=404, detail=f"Organization '{payload.org_name}' not found")

    # Step 4 — Create asset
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

    # Step 5 — Reload with relationship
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
    
    # 1. Determine the filter based on role
    if current_user.role.name.lower() == "superadmin":
        # Superadmin: No filter needed
        org_filter = ""
        params = {"organization_id": None}
    else:
        # Regular Admin: Force the organization filter
        org_filter = "AND a.org_id = :organization_id"
        params = {"organization_id": current_user.organization_id}

    # 2. Use an f-string (note the 'f' before the triple quotes) to inject org_filter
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
            action_date=datetime.now()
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
    if asset.current_status == " In repair":
        raise HTTPException(
            status_code=400,
            detail="Asset is currently under maintenance/repair and cannot be assigned. Admin must change status to 'active' first."
        )
    assignment = AssetManagement(
        user_id=data.user_id,
        asset_id=data.asset_id,
        action_type="assigned",
          # 🔥 capture asset type at assignment time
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

    # Only allow transitioning from repair → active
    if asset.current_status != "In repair":
        raise HTTPException(
            status_code=400,
            detail=f"Asset status is '{asset.current_status}'. Only 'repair' assets can be changed to 'active'."
        )

    # Update status
    asset.current_status = "active"

    # Log in asset_management table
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

    # Create an unassignment record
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
    # print(log,"at the logs path")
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

# @router.get("/logs")
# def get_logs(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     subquery = db.query(
#     AssetManagement,
#         func.row_number().over(
#             partition_by=AssetManagement.asset_id,
#             order_by=[AssetManagement.action_date.desc(),
#                      AssetManagement.log_id.desc()]
#         ).label("rn")
#     ).subquery()

#     am_alias = aliased(AssetManagement, subquery)
#     query = db.query(
#         am_alias,

#         # ✅ USER NAME
#         User.first_name,
#         User.last_name,

#         # ✅ ASSET TYPE
#         case(
#             (Laptop.asset_id != None, 'laptop'),
#             (Desktop.asset_id != None, 'desktop'),
#             (Keyboard.asset_id != None, 'keyboard'),
#             (Mouse.asset_id != None, 'mouse'),
#             (Monitor.asset_id != None, 'monitor'),
#             (Printer.asset_id != None, 'printer'),
#             (Server.asset_id != None, 'server'),
#             (Router.asset_id != None, 'router'),
#             (Os.asset_id != None, 'os'),
#             (License.asset_id != None, 'license'),
#             (LaptopCharger.asset_id != None, 'laptop_charger'),
#             (LaptopStand.asset_id != None, 'laptop_stand'),
#             (NetworkCables.asset_id != None, 'network_cables'),
#             (NetworkSwitch.asset_id != None, 'network_switch'),
#             else_='unknown'
#         ).label("asset_type"),

#         # ✅ BRAND
#         case(
#             (Laptop.asset_id != None, Laptop.brand),
#             (Desktop.asset_id != None, Desktop.brand),
#             (Keyboard.asset_id != None, Keyboard.brand),
#             (Mouse.asset_id != None, Mouse.brand),
#             (Monitor.asset_id != None, Monitor.resolution),
#             (Printer.asset_id != None, Printer.vendor),
#             (Server.asset_id != None, Server.hostname),
#             (Router.asset_id != None, Router.hostname),
#             (Os.asset_id != None, Os.name),
#             (License.asset_id != None, License.software_name),
#             (LaptopCharger.asset_id != None, LaptopCharger.brand),
#             (LaptopStand.asset_id != None, LaptopStand.brand),
#             (NetworkCables.asset_id != None, NetworkCables.cable_type),
#             (NetworkSwitch.asset_id != None, NetworkSwitch.hostname),
#             else_=None
#         ).label("brand")
#     )

#     # ✅ JOINS
#     query = query.join(
#     Assets, am_alias.asset_id == Assets.asset_id
#     ).join(
#     User, am_alias.user_id == User.id
#     ).outerjoin(
#         Laptop, Laptop.asset_id == Assets.model_id
#     ).outerjoin(
#         Desktop, Desktop.asset_id == Assets.model_id
#     ).outerjoin(
#         Keyboard, Keyboard.asset_id == Assets.model_id
#     ).outerjoin(
#         Mouse, Mouse.asset_id == Assets.model_id
#     ).outerjoin(
#         Monitor, Monitor.asset_id == Assets.model_id
#     ).outerjoin(
#         Printer, Printer.asset_id == Assets.model_id
#     ).outerjoin(
#         Server, Server.asset_id == Assets.model_id
#     ).outerjoin(
#         Router, Router.asset_id == Assets.model_id
#     ).outerjoin(
#         Os, Os.asset_id == Assets.model_id
#     ).outerjoin(
#         License, License.asset_id == Assets.model_id
#     ).outerjoin(
#         LaptopCharger, LaptopCharger.asset_id == Assets.model_id
#     ).outerjoin(
#         LaptopStand, LaptopStand.asset_id == Assets.model_id
#     ).outerjoin(
#         NetworkCables, NetworkCables.asset_id == Assets.model_id
#     ).outerjoin(
#         NetworkSwitch, NetworkSwitch.asset_id == Assets.model_id
#     )

#     query = query.filter(subquery.c.rn == 1)
#     query = query.filter(am_alias.action_type == "assigned")
#     if current_user.is_super_user:
#         logs = query.all()
#     else:
#         logs = query.filter(
#             Assets.org_id == current_user.organization_id
#         ).all()

    
#     result = []

#     for row in logs:
#         log = row[0]

#         result.append({
#             # "id": log.id,
#             "asset_id": log.asset_id,
#             "user_name": f"{row.first_name} {row.last_name}",
#             "asset_type": row.asset_type,
#             # "asset_name": row.asset_name,
#             "brand": row.brand,
#             "asset_status": log.action_type,
#             "action_date": log.action_date
#         })

#     return result
# @router.get("/logs")
# def get_logs(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):

#     subquery = db.query(
#         AssetManagement,
#         func.row_number().over(
#             partition_by=AssetManagement.asset_id,
#             order_by=[
#                 AssetManagement.action_date.desc(),
#                 AssetManagement.log_id.desc()
#             ]
#         ).label("rn")
#     ).subquery()

#     am_alias = aliased(AssetManagement, subquery)

#     query = db.query(
#         am_alias,
#         User.first_name,
#         User.last_name,
#         Assets.brand.label("brand") ,
#         Assets.asset_type.label("asset_type")   # ✅ DIRECT SOURCE
#     ).join(
#         Assets, am_alias.asset_id == Assets.asset_id
#     ).join(
#         User, am_alias.user_id == User.id
#     )

#     query = query.filter(subquery.c.rn == 1)
#     query = query.filter(am_alias.action_type == "assigned")

#     if not current_user.is_super_user:
#         query = query.filter(
#             Assets.org_id == current_user.organization_id,
#             User.organization_id == current_user.organization_id
#         )

#     logs = query.all()

#     result = []

#     for row in logs:
#         log = row[0]
        
#         result.append({
#             "asset_id": log.asset_id,
#             "user_name": f"{row.first_name} {row.last_name}",
#             "asset_type": row.asset_type,   # ✅ FROM Assets
#             "asset_status": log.action_type,
#             "brand": row.brand,
#          # ✅ brand is now action_type due to the way we structured the query
#             "action_date": log.action_date
#         })

#     return result
# @router.get("/logs")
# def get_logs(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_or_superadmin_required())
# ):
#     subquery = db.query(
#         AssetManagement,
#         func.row_number().over(
#             partition_by=AssetManagement.asset_id,
#             order_by=[
#                 AssetManagement.action_date.desc(),
#                 AssetManagement.log_id.desc()
#             ]
#         ).label("rn")
#     ).subquery()
#     # print(Keyboard.brand,'at the logs path')
#     am_alias = aliased(AssetManagement, subquery)

#     query = db.query(
#         am_alias,
#         User.first_name,
#         User.last_name,
#         Assets.asset_type.label("asset_type"),

#         # ✅ Pick brand from whichever individual table matched
#         case(
            
#     (Assets.asset_type == "keyboard", Keyboard.brand),
#     (Assets.asset_type == "laptop", Laptop.brand),
#     (Assets.asset_type == "desktop", Desktop.brand),
#     (Assets.asset_type == "mouse", Mouse.brand),
#     (Assets.asset_type == "monitor", Monitor.brand),    
#     (Assets.asset_type == "printer", Printer.vendor), 
#     (Assets.asset_type == "server", Server.hostname),
#     (Assets.asset_type == "router", Router.hostname),
#     (Assets.asset_type == "os", Os.name),
#     (Assets.asset_type == "license", License.software_name),
#     (Assets.asset_type == "laptop_charger", LaptopCharger.brand),
#     (Assets.asset_type == "laptop_stand", LaptopStand.brand),
#     (Assets.asset_type == "network_cables", NetworkCables.cable_type),
#     (Assets.asset_type == "network_switch", NetworkSwitch.brand),    
#         (Assets.asset_type == "wifi", Wifi.brand),    
#                 else_=None  
#      # printer uses 'vendor' instead of 'brand'
#         ).label("brand")

#     ).join(
#         Assets, am_alias.asset_id == Assets.asset_id
#     ).join(
#         User, am_alias.user_id == User.id

#     # ✅ Join each table on Assets.asset_id to get the right unique row
#     ).outerjoin(Keyboard,      Keyboard.asset_id == am_alias.asset_id
#     ).outerjoin(Mouse,         Mouse.asset_id    == am_alias.asset_id
#     ).outerjoin(Laptop,        Laptop.asset_id   == am_alias.asset_id
#     ).outerjoin(Desktop,       Desktop.asset_id  == am_alias.asset_id
#     ).outerjoin(Monitor,       Monitor.asset_id  == am_alias.asset_id
#     ).outerjoin(Printer,       Printer.asset_id  == am_alias.asset_id
#     ).outerjoin(Server,        Server.asset_id   == am_alias.asset_id
#     ).outerjoin(Router,        Router.asset_id   == am_alias.asset_id
#     ).outerjoin(Os,            Os.asset_id       == am_alias.asset_id
#     ).outerjoin(License,       License.asset_id  == am_alias.asset_id
#     ).outerjoin(LaptopCharger, LaptopCharger.asset_id == am_alias.asset_id
#     ).outerjoin(LaptopStand,   LaptopStand.asset_id   == am_alias.asset_id
#     ).outerjoin(NetworkCables, NetworkCables.asset_id == am_alias.asset_id
#     ).outerjoin(NetworkSwitch, NetworkSwitch.asset_id == am_alias.asset_id
#     ).outerjoin(Wifi,          Wifi.asset_id          == am_alias.asset_id  # ← also add this
#     )

#     query = query.filter(subquery.c.rn == 1)
#     query = query.filter(am_alias.action_type == "assigned")

#     if not current_user.is_super_user:
#         query = query.filter(
#             Assets.org_id == current_user.organization_id,
#             User.organization_id == current_user.organization_id
#         )

#     logs = query.all()

#     result = []
#     for row in logs:
#         print(ro)
#         log = row[0]
#         result.append({
#             "asset_id": log.asset_id,
#             "user_name": f"{row.first_name} {row.last_name}",
#             "asset_type": row.asset_type,
#             "brand": row.brand,             # ✅ now populated
#             "asset_status": log.action_type,
#             "action_date": log.action_date
#         })

#     return result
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

    # ✅ Using subquery.c.asset_id to avoid aliasing ambiguity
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

    # 🔍 Debug: print raw SQL to verify join ON clauses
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
class SendToRepairSchema(BaseModel):
    notes: Optional[str] = None

# @router.patch("/{asset_id}/repair")
# def send_asset_to_repair(
#     asset_id: int,
#     data: SendToRepairSchema,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(admin_only())
# ):
#     """Admin-only: Mark an active asset as In repair"""

#     asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
#     if not asset:
#         raise HTTPException(status_code=404, detail="Asset not found")

#     if asset.current_status != "active":
#         raise HTTPException(
#             status_code=400,
#             detail=f"Only active assets can be sent to repair. Current status: '{asset.current_status}'"
#         )

#     # Update status
#     asset.current_status = "In repair"

#     # Log it with reason
#     log = AssetManagement(
#         asset_id=asset.asset_id,
#         user_id=current_user.id,
#         action_type="repair",
#         action_date=datetime.now(),
#         notes=f"Reason: {data.notes}" if data.notes else "Sent to repair by admin."
#     )
#     db.add(log)
#     db.commit()
#     db.refresh(asset)

#     return {
#         "message": f"Asset {asset_id} marked as In repair",
#         "asset_id": asset_id,
#         "current_status": asset.current_status
#     }
@router.post("/details1")
def add_asset_details(
    data: UpdateModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    # Step 1 — Validate type
    if data.type not in SCHEMA_MAP:
        raise HTTPException(status_code=400, detail=f"'{data.type}' is not a supported asset type")

    # Step 2 — Get model
    model = MODEL_MAP.get(data.type)
    if not model:
        raise HTTPException(status_code=400, detail="Invalid asset type")

    # Step 3 — Check duplicate
    existing = db.query(model).filter(model.asset_id == data.asset_id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"{data.type} spec already exists")

    # Step 4 — Insert into inventory table
    obj = model(**data.dict(exclude={"type", "org_name"}))
    db.add(obj)
    db.commit()
    db.refresh(obj)

    return {
        "message": f"{data.type} spec created successfully",
        "model_id": obj.asset_id   # ✅ return this — frontend uses it to create asset
    }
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
@router.post("/bulk-upload-inventory/{asset_type}")
def bulk_upload_inventory(
    asset_type: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only())
):
    # Step 1 — Validate asset_type
    if asset_type not in MODEL_MAP:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid asset type '{asset_type}'. Valid types: {list(MODEL_MAP.keys())}"
        )

    inventory_model = MODEL_MAP[asset_type]
    required_columns = MODEL_REQUIRED_COLUMNS[asset_type]

    # Step 2 — Validate file
    file_extension = Path(file.filename or "").suffix.lower()
    if file_extension not in {".xlsx", ".xls"}:
        raise HTTPException(
            status_code=400,
            detail="Only .xlsx or .xls files are supported"
        )

    # Step 3 — Read Excel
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

    # Step 4 — Validate columns match this asset type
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

        # Step 5 — Normalize row values
        normalized = {
            col: _normalize_excel_value(row.get(col))
            for col in required_columns
        }

        asset_id = normalized.get("asset_id")

        # Step 6 — Check duplicate in inventory table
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

        # Step 7 — Insert into inventory table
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

    # Step 8 — Commit or rollback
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
# ADD organization filtering to GET /assets endpoint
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
    
    # Filter by organization - users can only see their organization's assets
    if current_user.role.name.lower() != "superadmin":
        # Regular users see only their org's assets
        query = query.filter(Assets.org_id == current_user.organization_id)
    elif organization_id:
        # Super admins can filter by organization
        query = query.filter(Assets.org_id == organization_id)
    
    # Apply other filters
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

# ADD organization filtering to stats endpoint
@router.get("/assets/stats")
async def get_asset_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    """Get asset stats filtered by user's organization"""
    
    try:
        # Apply organization filter
        org_id_filter = None if current_user.role.name.lower() == "superadmin" else current_user.organization_id
        
        # Get all assets with org filter
        assets_query = db.query(Assets)
        if org_id_filter:
            assets_query = assets_query.filter(Assets.org_id == org_id_filter)
        
        assets = assets_query.all()
        total = len(assets)
        
        # Count assigned assets by checking latest action
        assigned = 0
        for asset in assets:
            # Get latest action for this asset
            latest_action = db.query(AssetManagement).filter(
                AssetManagement.asset_id == asset.asset_id
            ).order_by(
                AssetManagement.action_date.desc()
            ).first()
            
            # Asset is assigned if latest action is "assigned"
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
# ADD organization filtering for asset history
@router.get("/assets/{asset_id}/history")
async def get_asset_history(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_superadmin_required())
):
    """Get asset history with assigned user names and action performers"""
    
    # Verify asset belongs to user's organization
    asset = db.query(Assets).filter(Assets.asset_id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    if current_user.role.name.lower() != "superadmin" and asset.org_id != current_user.organization_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get history from AssetManagement table ordered by date
    history = db.query(AssetManagement).filter(
        AssetManagement.asset_id == asset_id
    ).order_by(AssetManagement.action_date.asc()).all()
    
    # Prepare response with user details
    result = []
    
    for record in history:
        assigned_user = None
        action_performer = None

        # For assigned action: get user who received the asset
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

        # For available, repair, repair_completed — get who performed the action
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

        # Base history item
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
        # Add action-specific fields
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
def update_asset_status(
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

    # Calculate repair duration if start date provided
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

    # Build full notes
    full_notes = f"Marked active by admin after repair{duration_note}"
    if data.notes:
        full_notes += f" | Admin comment: {data.notes}"

    # Update status
    asset.current_status = "active"

    # Log in asset_management table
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

    # Update status
    asset.current_status = "In repair"

    # Log it with reason — this is what shows in history
    full_notes = f"Sent to repair by admin."
    if data.notes:
        # print(data.notes, 'data.notes in send_asset_to_repair')
        full_notes = {data.notes}
 
        print(full_notes, 'full_notes in send_asset_to_repair') 
        # print(data.notes, 'data.notes in send_asset_to_repair')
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
    
    # Step 1: Check Keyboard table for asset_id=2
    keyboard_row = db.query(Keyboard).filter(Keyboard.asset_id == 2).first()
    print("Keyboard row:", keyboard_row)
    if keyboard_row:
        print("brand:", keyboard_row.brand)

    # Step 2: Check Assets table
    asset_row = db.query(Assets).filter(Assets.asset_id == 2).first()
    print("Asset row:", asset_row)
    if asset_row:
        print("asset_type:", asset_row.asset_type)

    # Step 3: Check AssetManagement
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