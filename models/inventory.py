# from typing import Optional
# import datetime
# import decimal
# #from schema import Employee
# from .users import User
# from .base import Base
# #import users
# from sqlalchemy import ForeignKey
# from sqlalchemy import DECIMAL, Date, ForeignKeyConstraint, Index, Integer, String, TIMESTAMP, Text, text
# from sqlalchemy.dialects.mysql import BIGINT
# from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# # class Base(DeclarativeBase):
# #     pass


# class Assets(Base):
#     __tablename__ = 'assets'
#     __table_args__ = (
#         Index('asset_id', 'asset_id', unique=True),
#         Index('serial_number', 'serial_number', unique=True)
#     )

#     asset_id: Mapped[int] = mapped_column(BIGINT, primary_key=True)
#     model_id: Mapped[int] = mapped_column(Integer, nullable=False)
#     serial_number: Mapped[Optional[str]] = mapped_column(String(100))
#     purchase_date: Mapped[Optional[datetime.date]] = mapped_column(Date)
#     warranty_expiry: Mapped[Optional[datetime.date]] = mapped_column(Date)
#     current_status: Mapped[Optional[str]] = mapped_column(String(20), server_default=text("'Available'"))

#     asset_management: Mapped[list['AssetManagement']] = relationship('AssetManagement', back_populates='asset')


# class Desktop(Base):
#     __tablename__ = 'desktop'
#     __table_args__ = (
#         Index('mac_address', 'mac_address', unique=True),
#     )

#     #asset_id: Mapped[int] = mapped_column(Integer, primary_key=True)
  

#     asset_id: Mapped[int] = mapped_column(
#         ForeignKey("assets.asset_id", ondelete="CASCADE"),
#         primary_key=True
#     )

#     #
#     cpu_processor: Mapped[Optional[str]] = mapped_column(String(100))
#     ram_gb: Mapped[Optional[str]] = mapped_column(String(20))
#     storage_size: Mapped[Optional[str]] = mapped_column(String(50))
#     gpu_model: Mapped[Optional[str]] = mapped_column(String(100))
#     mac_address: Mapped[Optional[str]] = mapped_column(String(17))


# class Keyboard(Base):
#     __tablename__ = 'keyboard'
    
#     asset_id: Mapped[int] = mapped_column(
#         ForeignKey("assets.asset_id", ondelete="CASCADE"),
#         primary_key=True
#     )
#     #asset_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     connection_type: Mapped[Optional[str]] = mapped_column(String(20))
#     brand: Mapped[Optional[str]] = mapped_column(String(30))
#     material: Mapped[Optional[str]] = mapped_column(String(50))


# class Laptop(Base):
#     __tablename__ = 'laptop'

#     asset_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     cpu_processor: Mapped[Optional[str]] = mapped_column(String(100))
#     ram_gb: Mapped[Optional[str]] = mapped_column(String(20))
#     storage_size: Mapped[Optional[str]] = mapped_column(String(50))
#     gpu_model: Mapped[Optional[str]] = mapped_column(String(100))


# class LaptopCharger(Base):
#     __tablename__ = 'laptop_charger'
    
#     asset_id: Mapped[int] = mapped_column(
#         ForeignKey("assets.asset_id", ondelete="CASCADE"),
#         primary_key=True
#     )
#     #charger_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     connection_type: Mapped[str] = mapped_column(String(20), nullable=False)
#     brand: Mapped[str] = mapped_column(String(20), nullable=False)
#     model: Mapped[str] = mapped_column(String(20), nullable=False)
#     wattage: Mapped[Optional[str]] = mapped_column(String(10))
#     cable_type: Mapped[Optional[str]] = mapped_column(String(20))
#     length_meters: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(5, 2))
#     compatibility_size: Mapped[Optional[int]] = mapped_column(Integer)
#     material: Mapped[Optional[str]] = mapped_column(String(15))


# class LaptopStand(Base):
#     __tablename__ = 'laptop_stand'

#     stand_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     brand: Mapped[Optional[str]] = mapped_column(String(30))
#     compatibility_size: Mapped[Optional[int]] = mapped_column(Integer)
#     material: Mapped[Optional[str]] = mapped_column(String(50))


# class License(Base):
#     __tablename__ = 'license'

#     license_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     license_Key: Mapped[str] = mapped_column(String(50), nullable=False)
#     software_name: Mapped[Optional[str]] = mapped_column(String(50))
#     version: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(10, 2))
#     seats_used: Mapped[Optional[int]] = mapped_column(Integer)


# class Monitor(Base):
#     __tablename__ = 'monitor'

#     monitor_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     size: Mapped[Optional[int]] = mapped_column(Integer)
#     resolution: Mapped[Optional[str]] = mapped_column(Text)


# class Mouse(Base):
#     __tablename__ = 'mouse'

#     mouse_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     connection_type: Mapped[Optional[str]] = mapped_column(String(20))
#     brand: Mapped[Optional[str]] = mapped_column(String(30))


# class NetworkCables(Base):
#     __tablename__ = 'network_cables'

#     cable_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     wattage: Mapped[Optional[str]] = mapped_column(String(20))
#     cable_type: Mapped[Optional[str]] = mapped_column(String(20))
#     length_meters: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(5, 2))


# class NetworkSwitch(Base):
#     __tablename__ = 'network_switch'

#     switch_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     hostname: Mapped[Optional[str]] = mapped_column(String(100))
#     ip_address: Mapped[Optional[str]] = mapped_column(String(45))
#     firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
#     mac_address: Mapped[Optional[str]] = mapped_column(String(17))
#     ports_count: Mapped[Optional[int]] = mapped_column(Integer)
#     location_room: Mapped[Optional[str]] = mapped_column(String(100))


# class Os(Base):
#     __tablename__ = 'os'

#     os_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     name: Mapped[str] = mapped_column(String(20), nullable=False)
#     license_type: Mapped[str] = mapped_column(String(20), nullable=False)
#     license_key: Mapped[str] = mapped_column(String(30), nullable=False)
#     installed_on: Mapped[str] = mapped_column(String(50), nullable=False)


# class Printer(Base):
#     __tablename__ = 'printer'

#     printer_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     vendor: Mapped[Optional[str]] = mapped_column(String(30))
#     ip_address: Mapped[Optional[str]] = mapped_column(String(45))


# class Router(Base):
#     __tablename__ = 'router'

#     router_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     hostname: Mapped[Optional[str]] = mapped_column(String(100))
#     ip_address: Mapped[Optional[str]] = mapped_column(String(45))
#     firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
#     mac_address: Mapped[Optional[str]] = mapped_column(String(17))
#     ports_count: Mapped[Optional[int]] = mapped_column(Integer)
#     location_room: Mapped[Optional[str]] = mapped_column(String(100))


# class Server(Base):
#     __tablename__ = 'server'

#     server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     hostname: Mapped[Optional[str]] = mapped_column(String(100))
#     ip_address: Mapped[Optional[str]] = mapped_column(String(45))
#     firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
#     mac_address: Mapped[Optional[str]] = mapped_column(String(17))
#     ports_count: Mapped[Optional[int]] = mapped_column(Integer)


# class Wifi(Base):
#     __tablename__ = 'wifi'

#     ap_id: Mapped[int] = mapped_column(Integer, primary_key=True)
#     hostname: Mapped[Optional[str]] = mapped_column(String(100))
#     ip_address: Mapped[Optional[str]] = mapped_column(String(45))
#     firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
#     mac_address: Mapped[Optional[str]] = mapped_column(String(17))
#     ports_count: Mapped[Optional[int]] = mapped_column(Integer)
#     location_room: Mapped[Optional[str]] = mapped_column(String(100))


# class AssetManagement(Base):
#     __tablename__ = 'asset_management'
#     __table_args__ = (
#         ForeignKeyConstraint(['asset_id'], ['assets.asset_id'], ondelete='CASCADE', name='fk_asset_history'),
#         Index('fk_asset_history', 'asset_id')
#     )

#     log_id: Mapped[int] = mapped_column(BIGINT, primary_key=True)
#     asset_id: Mapped[int] = mapped_column(BIGINT, nullable=False)
#     employee_id: Mapped[int] = mapped_column(Integer, nullable=False)
#     #user_id: Mapped[str] = mapped_column(ForeignKey("users".id), nullable=False)

#     #user: Mapped["User"] = relationship("users")
#     action_type: Mapped[Optional[str]] = mapped_column(String(20))
#     assigned_date: Mapped[Optional[datetime.datetime]] = mapped_column(TIMESTAMP)
#     return_date: Mapped[Optional[datetime.datetime]] = mapped_column(TIMESTAMP)
#     action_date: Mapped[Optional[datetime.datetime]] = mapped_column(TIMESTAMP, server_default=text('CURRENT_TIMESTAMP'))
#     notes: Mapped[Optional[str]] = mapped_column(Text)

#     asset: Mapped['Assets'] = relationship('Assets', back_populates='asset_management')

from typing import Optional, List
import datetime
import decimal
from datetime import timezone

from sqlalchemy import (
    ForeignKey,
    DECIMAL,
    Date,
    Index,
    Integer,
    String,
    TIMESTAMP,DateTime,
    Text,
    text,Column
)

from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import func
from uuid import UUID
from .base import Base
from .users import User
from .organizations import Organization

from sqlalchemy.dialects.mysql import BINARY


# class Assets(Base):
#     __tablename__ = "assets"
#     __table_args__ = {"schema": "assetm"}
#     __table_args__ = (
#         #Index("ix_assets_asset_id", "asset_id", unique=True),
#         Index("ix_assets_serial_number", "serial_number", unique=True),
#     )

#     asset_id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
#     # asset_id: Mapped[int] = mapped_column(
#     #     BIGINT,
#     #     ForeignKey("assets.asset_id", ondelete="CASCADE"),
#     #     nullable=False
#     # )
#     model_id: Mapped[int] = mapped_column(Integer, nullable=False)
#     serial_number: Mapped[Optional[str]] = mapped_column(String(100))
#     purchase_date: Mapped[Optional[datetime.date]] = mapped_column(Date)
#     warranty_expiry: Mapped[Optional[datetime.date]] = mapped_column(Date)
#     current_status: Mapped[str] = mapped_column(
#         String(20),
#         server_default=text("' Available '")
   
#     )

#     # relationships
#     history: Mapped[List["AssetManagement"]] = relationship(
#         back_populates="asset",
#         cascade="all, delete"
#     )
# class Assets(Base):
#     __tablename__ = "assets"
#     __table_args__ = {"schema": "assetm"}

#     asset_id: Mapped[int] = mapped_column(
#         BIGINT,
#         primary_key=True,
#         autoincrement=True
#     )

#     model_id: Mapped[int] = mapped_column(Integer, nullable=False)

#     serial_number: Mapped[Optional[str]] = mapped_column(
#         String(100),
#         unique=True
#     )
#     org_id: Mapped[Optional[str]] = mapped_column(
#     String(36),
#     ForeignKey("assetm.organizations.id"),  # ← expects the org's ID
# )
#     purchase_date: Mapped[Optional[datetime.date]] = mapped_column(Date)

#     warranty_expiry: Mapped[Optional[datetime.date]] = mapped_column(Date)
#     asset_type: Mapped[Optional[str]] = mapped_column(String(50)) 
#     current_status: Mapped[str] = mapped_column(
#         String(20),
#         server_default=text("'Available'")
#     )
#     organization: Mapped[Optional["Organization"]] = relationship(
#         "Organization", back_populates="assets"
#     )


    # history: Mapped[List["AssetManagement"]] = relationship(
    #     back_populates="asset",
    #     cascade="all, delete"
    # )
class Assets(Base):
    __tablename__ = "assets"
    __table_args__ = {"schema": "assetm"}

    asset_id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)
    model_id: Mapped[int] = mapped_column(Integer, nullable=False)  # ✅ plain int, validated in API
    asset_type: Mapped[Optional[str]] = mapped_column(String(50))
    serial_number: Mapped[Optional[str]] = mapped_column(String(100), unique=True)
    org_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("assetm.organizations.id"))
    purchase_date: Mapped[Optional[datetime.date]] = mapped_column(Date)
    warranty_expiry: Mapped[Optional[datetime.date]] = mapped_column(Date)
    current_status: Mapped[str] = mapped_column(String(20), server_default=text("'Available'"))

    organization: Mapped[Optional["Organization"]] = relationship("Organization", back_populates="assets")
    history: Mapped[List["AssetManagement"]] = relationship(back_populates="asset", cascade="all, delete")
    audit_logs: Mapped[List["AuditLog"]] = relationship(back_populates="asset", cascade="all, delete")


class Laptop(Base):
    __tablename__ = "laptop"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    cpu_processor: Mapped[Optional[str]] = mapped_column(String(100))
    ram_gb: Mapped[Optional[str]] = mapped_column(String(20))
    storage_size: Mapped[Optional[str]] = mapped_column(String(50))
    gpu_model: Mapped[Optional[str]] = mapped_column(String(100))

    #
class Monitor(Base):
    __tablename__ = 'monitor'
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    # monitor_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    size: Mapped[Optional[int]] = mapped_column(Integer)
    resolution: Mapped[Optional[str]] = mapped_column(Text)

class Desktop(Base):
    __tablename__ = "desktop"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )  
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    cpu_processor: Mapped[Optional[str]] = mapped_column(String(100))
    ram_gb: Mapped[Optional[str]] = mapped_column(String(20))
    storage_size: Mapped[Optional[str]] = mapped_column(String(50))
    gpu_model: Mapped[Optional[str]] = mapped_column(String(100))
    mac_address: Mapped[Optional[str]] = mapped_column(String(17), unique=True)

    #


class Keyboard(Base):
    __tablename__ = "keyboard"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )

    connection_type: Mapped[Optional[str]] = mapped_column(String(20))
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    material: Mapped[Optional[str]] = mapped_column(String(50))

    #


class Mouse(Base):
    __tablename__ = "mouse"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )

    connection_type: Mapped[Optional[str]] = mapped_column(String(20))
    brand: Mapped[Optional[str]] = mapped_column(String(30))

    #


class Printer(Base):
    __tablename__ = "printer"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )

    vendor: Mapped[Optional[str]] = mapped_column(String(30))
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))

    #


class Router(Base):
    __tablename__ = "router"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
            BIGINT,
            ForeignKey("assetm.assets.asset_id", ondelete="CASCADE"),
            name="asset_id",
            primary_key=True
        )
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    hostname: Mapped[Optional[str]] = mapped_column(String(100))
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))
    firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
    mac_address: Mapped[Optional[str]] = mapped_column(String(17))
    ports_count: Mapped[Optional[int]] = mapped_column(Integer)
    location_room: Mapped[Optional[str]] = mapped_column(String(100))

    #


class Server(Base):
    __tablename__ = "server"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    hostname: Mapped[Optional[str]] = mapped_column(String(100))
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))
    firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
    mac_address: Mapped[Optional[str]] = mapped_column(String(17))
    ports_count: Mapped[Optional[int]] = mapped_column(Integer)

    #


class Wifi(Base):
    __tablename__ = "wifi"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    hostname: Mapped[Optional[str]] = mapped_column(String(100))
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))
    firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
    mac_address: Mapped[Optional[str]] = mapped_column(String(17))
    ports_count: Mapped[Optional[int]] = mapped_column(Integer)
    location_room: Mapped[Optional[str]] = mapped_column(String(100))

    #




class LaptopCharger(Base):
    __tablename__ = "laptop_charger"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )

    connection_type: Mapped[str] = mapped_column(String(20))
    brand: Mapped[str] = mapped_column(String(20))
    model: Mapped[str] = mapped_column(String(20))
    wattage: Mapped[Optional[str]] = mapped_column(String(10))
    cable_type: Mapped[Optional[str]] = mapped_column(String(20))
    length_meters: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(5, 2))
    compatibility_size: Mapped[Optional[int]] = mapped_column(Integer)
    material: Mapped[Optional[str]] = mapped_column(String(15))

    #


class LaptopStand(Base):
    __tablename__ = "laptop_stand"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )

    brand: Mapped[Optional[str]] = mapped_column(String(30))
    compatibility_size: Mapped[Optional[int]] = mapped_column(Integer)
    material: Mapped[Optional[str]] = mapped_column(String(50))

    #




class License(Base):
    __tablename__ = "license"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    #vendor: Mapped[Optional[str]] = mapped_column(String(50))
    #license_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    license_key: Mapped[str] = mapped_column(String(50), nullable=False)
    software_name: Mapped[Optional[str]] = mapped_column(String(50))
    version: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(10, 2))
    #seats_used: Mapped[Optional[int]] = mapped_column(Integer)


class Os(Base):
    __tablename__ = "os"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    name: Mapped[str] = mapped_column(String(20))
    license_type: Mapped[str] = mapped_column(String(20))
    license_key: Mapped[str] = mapped_column(String(30))
    installed_on: Mapped[str] = mapped_column(String(50))



class NetworkCables(Base):
    __tablename__ = "network_cables"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    #brand: Mapped[Optional[str]] = mapped_column(String(30))
    wattage: Mapped[Optional[str]] = mapped_column(String(20))
    cable_type: Mapped[Optional[str]] = mapped_column(String(20))
    length_meters: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(5, 2))

    #


class NetworkSwitch(Base):
    __tablename__ = "network_switch"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    brand: Mapped[Optional[str]] = mapped_column(String(30))
    hostname: Mapped[Optional[str]] = mapped_column(String(100))
    ip_address: Mapped[Optional[str]] = mapped_column(String(45))
    firmware_version: Mapped[Optional[str]] = mapped_column(String(50))
    mac_address: Mapped[Optional[str]] = mapped_column(String(17))
    ports_count: Mapped[Optional[int]] = mapped_column(Integer)
    location_room: Mapped[Optional[str]] = mapped_column(String(100))

    # #



class AssetManagement(Base):
    __tablename__ = "asset_management"
    __table_args__={"schema":"assetm"}
    log_id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)

    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        ForeignKey("assetm.assets.asset_id", ondelete="CASCADE"),
        nullable=False
    )
    # employee_id: Mapped[int] = mapped_column(Integer, nullable=False)
    user_id: Mapped[str] = mapped_column(
    String(36),
    ForeignKey("assetm.users.id", ondelete="CASCADE"),
    nullable=False
)
    action_type: Mapped[Optional[str]] = mapped_column(String(20))
    assigned_date: Mapped[Optional[datetime.datetime]] = mapped_column(TIMESTAMP)
    return_date: Mapped[Optional[datetime.datetime]] = mapped_column(TIMESTAMP)
    action_date: Mapped[datetime.datetime] = mapped_column(
        TIMESTAMP,
        server_default=text("CURRENT_TIMESTAMP")
    )
    
    notes: Mapped[Optional[str]] = mapped_column(Text)

    asset: Mapped["Assets"] = relationship(back_populates="history")



class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = {"schema": "assetm"}

    id          = Column(Integer, primary_key=True, index=True)
    asset_id    = Column(BIGINT, ForeignKey("assetm.assets.asset_id"), nullable=False)
    action      = Column(String(50), nullable=False)   # "CREATED" | "UPDATED" | "ASSIGNED"
    changed_by  = Column(String(255), nullable=False)   # username or user_id
    before_data = Column(Text, nullable=True)      # JSON string of old state
    after_data  = Column(Text, nullable=True)      # JSON string of new state
    timestamp   = Column(DateTime, default=func.now())

    asset = relationship("Assets", back_populates="audit_logs")