from typing import Optional, Union, Literal,List
from pydantic import BaseModel, Field,BaseModel
import datetime
from uuid import UUID
from datetime import date
from models.inventory import Assets
from pydantic.config import ConfigDict


class UpdateBase(BaseModel):
    asset_id: int
    type: str
#Common reusable Bases

class BrandMixin(BaseModel):
    brand: str

class ConnectionMixin(BaseModel):
    connection_type: str

class HardwareSpecsMixin(BaseModel):
    cpu_processor: str
    ram_gb: str
    storage_size: str
    gpu_model: str
    brand:str

class NetworkDeviceMixin(BaseModel):
    hostname: str
    ip_address: str
    firmware_version: str
    mac_address: str
    ports_count: int
    brand:str

#Device Update

class MouseUpdate(UpdateBase, BrandMixin, ConnectionMixin):
    type: Literal["mouse"]


class KeyboardUpdate(UpdateBase, BrandMixin, ConnectionMixin):
    type: Literal["keyboard"]
    material: str


class DesktopUpdate(UpdateBase, HardwareSpecsMixin):
    type: Literal["desktop"]
    mac_address: str


class LaptopUpdate(UpdateBase, HardwareSpecsMixin):
    type: Literal["laptop"]


class LaptopChargerUpdate(UpdateBase, BrandMixin, ConnectionMixin):
    type: Literal["laptop_charger"]
    model: str
    wattage: str
    cable_type: str
    length_meters: float
    compatibility_size: int
    material: str


class LaptopStandUpdate(UpdateBase, BrandMixin):
    type: Literal["laptop_stand"]
    compatibility_size: int
    material: str


class NetworkCableUpdate(UpdateBase):
    type: Literal["network_cable"]
    wattage: str
    cable_type: str
    length_meters: float


class NetworkSwitchUpdate(UpdateBase, NetworkDeviceMixin):
    type: Literal["network_switch"]
    location_room: str


class RouterUpdate(UpdateBase, NetworkDeviceMixin):
    type: Literal["router"]
    location_room: str


class ServerUpdate(UpdateBase, NetworkDeviceMixin):
    type: Literal["server"]


class WifiUpdate(UpdateBase, NetworkDeviceMixin):
    type: Literal["wifi"]
    location_room: str


class PrinterUpdate(UpdateBase):
    type: Literal["printer"]
    vendor: str
    ip_address: str


class MonitorUpdate(UpdateBase):
    type: Literal["monitor"]
    size: int
    resolution: str
    brand:str


class OSUpdate(UpdateBase):
    type: Literal["os"]
    name: str
    # asset_id:int
    license_type: str
    license_key: str
    installed_on: str


class LicenseUpdate(UpdateBase):
    type: Literal["license"]
    #license_id: int
    license_key: str
    software_name: str
    version: float
    



UpdateModel = Union[
    MouseUpdate,
    KeyboardUpdate,
    DesktopUpdate,
    LaptopUpdate,
    LaptopChargerUpdate,
    LaptopStandUpdate,
    NetworkCableUpdate,
    NetworkSwitchUpdate,
    RouterUpdate,
    ServerUpdate,
    WifiUpdate,
    PrinterUpdate,
    MonitorUpdate,
    OSUpdate,
    LicenseUpdate
]


# ASSET MODELS


class AssetBase(BaseModel):
    model_id: int
    serial_number: str
    purchase_date: date
    warranty_expiry: date
    current_status: str
    asset_type: str
    # asset_id:int
    # model_id: int
    # serial_number: Optional[str] = None
    # purchase_date: Optional[datetime.date] = None
    # warranty_expiry: Optional[datetime.date] = None
    # current_status: str
    org_name:str 
    #organization_name: Optional[str] 


class AssetUpdate(BaseModel):
    model_id: Optional[int] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[datetime.date] = None
    warranty_expiry: Optional[datetime.date] = None
    current_status: Optional[str] = None
    asset_status: Optional[str] = None 


class AssetOut(AssetBase):
    asset_id: int
    org_id: Optional[str]
    org_name: Optional[str] = None
    organization_name: Optional[str] = None  # derived from relationship

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_orm_with_org(cls, asset: Assets):
        data = cls.model_validate(asset)
        org_name = asset.organization.name if asset.organization else None
        data.org_name = org_name
        data.organization_name = org_name
        return data
        # class Config:
        #    from_attributes = True


# ASSET MANAGEMENT LOG


class AssetManagementBase(BaseModel):
    asset_id: int
    user_id: UUID
    
    action_type: Optional[str] = None
    assigned_date: Optional[datetime.datetime] = None
    return_date: Optional[datetime.datetime] = None
    notes: Optional[str] = None


class AssetManagementCreate(AssetManagementBase):
    pass


class AssetManagementUpdate(BaseModel):
    user_id: Optional[UUID] = None
    action_type: Optional[str] = None
    assigned_date: Optional[datetime.datetime] = None
    return_date: Optional[datetime.datetime] = None
    notes: Optional[str] = None


class AssetManagementRead(AssetManagementBase):
    log_id: int
    action_date: datetime.datetime

    class Config:
        from_attributes = True


class AssetOutput(BaseModel):
    asset_id: int
    model_id: Optional[int]
    serial_number: Optional[str]
    purchase_date: Optional[date]
    warranty_expiry: Optional[date]
    current_status: Optional[str]

    class Config:
        from_attributes = True

class UserWithAssetsOut(BaseModel):
    id: int
    username: str
    email: str
    assets: List[AssetOut] = []

    class Config:
        from_attributes = True

class AssignAssetToUserSchema(BaseModel):
    asset_id: int
    user_id: str
    
