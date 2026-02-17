# -------------------------------- Python imports --------------------------
import uuid
from datetime import datetime
from typing import Union, Any, List, TypeVar, Generic

# -------------------------------- Pydantic imports -----------------------
from pydantic import BaseModel

# -------------------------------- constants imports -------------------------
from constants.enums import StatusType

# ---------------------------- Generic Type Variable -----------------------
T = TypeVar("T") 

# ---------------------------- Base Response Schema ------------------------
class BaseResponseSchema(BaseModel, Generic[T]):
    status: StatusType
    message: str
    data: Union[T, None] = None

    class Config:
        from_attributes = True


# ---------------------------- List Response Schema ------------------------
class BaseResponseListSchema(BaseModel, Generic[T]):
    status: StatusType
    message: str
    data: Union[List[T], None] = None

    class Config:
        from_attributes = True


# ---------------------------- Base ID Schema ------------------------------
class BaseIDSchema(BaseModel):
    id: uuid.UUID = None
