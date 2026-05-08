from typing import Optional, List, TYPE_CHECKING
import datetime
import decimal


from sqlalchemy import (
    ForeignKey,
    DECIMAL,
    Date,
    Integer,
    String,
    TIMESTAMP,DateTime,
    Text,
    text,Column
)

from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import func
from .base import Base

if TYPE_CHECKING:
    from .organizations import Organization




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


class Monitor(Base):
    __tablename__ = 'monitor'
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )
    brand: Mapped[Optional[str]] = mapped_column(String(30))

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






class License(Base):
    __tablename__ = "license"
    __table_args__ = {"schema": "assetm"}
    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        primary_key=True,
        autoincrement=True   # ✅ its own PK, no FK
    )


    license_key: Mapped[str] = mapped_column(String(50), nullable=False)
    software_name: Mapped[Optional[str]] = mapped_column(String(50))
    version: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(10, 2))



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

    wattage: Mapped[Optional[str]] = mapped_column(String(20))
    cable_type: Mapped[Optional[str]] = mapped_column(String(20))
    length_meters: Mapped[Optional[decimal.Decimal]] = mapped_column(DECIMAL(5, 2))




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





class AssetManagement(Base):
    __tablename__ = "asset_management"
    __table_args__={"schema":"assetm"}
    log_id: Mapped[int] = mapped_column(BIGINT, primary_key=True, autoincrement=True)

    asset_id: Mapped[int] = mapped_column(
        BIGINT,
        ForeignKey("assetm.assets.asset_id", ondelete="CASCADE"),
        nullable=False
    )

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