from constants.enums import StatusType
from pydantic import BaseModel
import uuid
# from datetime import datetime

from typing import Union, List, TypeVar, Generic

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
