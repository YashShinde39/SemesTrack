# Validatiion of the input from the frontend

from uuid import UUID
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from fastapi_users import schemas

class MaterialRead(BaseModel):
    model_config = ConfigDict(from_attributes=True) # allow us to create a pydantic model from a sqlalchemy model

    id: UUID
    sub_name: str | None
    caption: str
    url: str
    file_type: str
    file_name: str
    created_at: datetime

class MaterialFeed(BaseModel):
    materials: list[MaterialRead]


# fastapi-users already defines id, email, password etc. We only add our own fields
class UserRead(schemas.BaseUser[UUID]):
    pass

class UserCreate(schemas.BaseUserCreate):
    pass

class UserUpdate(schemas.BaseUserUpdate):
    pass

class UserUpdate(schemas.BaseUserUpdate):
    pass