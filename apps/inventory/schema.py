from typing import Optional
from pydantic import BaseModel,Field
from typing import Literal,Union
import datetime

class BaseUpdate(BaseModel):
    type:str=Field(...,description="type of update we required")
    
class UpdateMouse(BaseUpdate):
    type:Literal["mouseupdate"]="mouseupdate"
    asset_id:int
    connection_type:str
    brand:str
class UpdateKeyboard(BaseUpdate):
    type:Literal["keyboardupdate"]="keyboardupdate"
    asset_id:int
    connection_type:str
    brand:str
    material:str
class UpdateDesktop(BaseUpdate):
    type:Literal["desktopupdate"]="desktopupdate"
    asset_id:int
    cpu_processor:str
    ram_gb:str
    storage_size:str
    gpu_model:str
    mac_address:str
class UpdateLaptop(BaseUpdate):
    type:Literal["laptopupdate"]="laptopupdate"
    asset_id:int
    cpu_processor:str
    ram_gb:str
    storage_size:str
    gpu_model:str
class LaptopCharger(BaseUpdate):
    type:Literal["laptopcharger"]="laptopcharger"
    asset_id:int
    connection_type:str
    brand:str
    model:str
    wattage:str
    cable_type:str
    length_meters:float
    compatibility_size:int
    material:str
class laptop_stand(BaseUpdate):
     type:Literal["laptop_stand"]="laptop_stand"
     asset_id:int
     brand:str
     compatibility_size:int
     material:str
class network_cables(BaseUpdate):
    type:Literal["network_cables"]="network_cables"
    asset_id:int
    wattage:str
    cable_type:str
    length_meters:float
class network_switch(BaseUpdate):
    type:Literal["network_switch"]="network_switch"
    asset_id:int
    hostname:str
    ip_address:str
    firmware_version:str
    mac_address:str
    ports_count:int
    location_room:str
class printer(BaseUpdate):
    type:Literal["printer"]="printer"
    asset_id:int
    vendor:str
    ip_address:str
class route(BaseUpdate):
    type:Literal["route"]="route"
    asset_id:int
    hostname:str
    ip_address:str
    firmware_version:str
    mac_address:str
    ports_count:int
    location_room:str
class server(BaseUpdate):
    type:Literal["server"]="server"
    asset_id:int
    hostname:str
    ip_address:str
    firmware_version:str
    mac_address:str
    ports_count:int
class wifi(BaseUpdate):
    type:Literal["wifi"]="wifi"
    asset_id:int
    hostname:str
    ip_address:str
    firmware_version:str
    mac_address:str
    ports_count:int
    location_room:str
class monitor(BaseUpdate):
    type:Literal["monitor"]="monitor"
    asset_id:int
    size:int
    resoltion:str
class os(BaseUpdate):
    type:Literal["os"]="os"
    asset_id:int
    name:str
    license_type:str
    license_key:str
    installed_on:str
class license(BaseUpdate):
    type:Literal["license"]="license"
    asset_id:int
    #license_id:int
    license_key:str
    softeware_name:str
    version:float
    seats_used:int
class Updateasset(BaseModel):
    model_id: Optional[int] = None
    serial_number: Optional[str] = None
    purchase_date: Optional[datetime.date] = None
    warranty_expiry: Optional[datetime.date] = None
    current_status: Optional[str] = None
class AssetBase(BaseModel):
    model_id: int
    serial_number: Optional[str]
    purchase_date: Optional[datetime.date]
    warranty_expiry: Optional[datetime.date]
    current_status: str


class AssetOut(AssetBase):
    asset_id: int

    class Config:
        from_attributes = True  
    
UpdateModel=Union[UpdateMouse,UpdateDesktop,UpdateKeyboard,UpdateLaptop,laptop_stand,LaptopCharger,network_cables,network_switch,os,printer,route,license,monitor,wifi,]

class AssetManagementBase(BaseModel):
    asset_id: int
    employee_id: int
    action_type: Optional[str] = None
    assigned_date: Optional[datetime.datetime] = None
    return_date: Optional[datetime.datetime] = None
    notes: Optional[str] = None


class AssetManagementCreate(AssetManagementBase):
    pass



class AssetManagementUpdate(BaseModel):
    employee_id: Optional[int] = None
    action_type: Optional[str] = None
    assigned_date: Optional[datetime.datetime] = None
    return_date: Optional[datetime.datetime] = None
    notes: Optional[str] = None


class AssetManagementRead(AssetManagementBase):
    log_id: int
    return_date: datetime.datetime

    class Config:
        from_attributes = True