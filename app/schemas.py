# Validatiion of the input from the frontend

from uuid import UUID
from pydantic import BaseModel, ConfigDict
from datetime import datetime

class UserCreate(BaseModel):
    email: str
    name: str
    password: str

class UserResponse(BaseModel):
    name: str
    email: str
    model_config = ConfigDict(from_attributes=True) # allow us to create a pydantic model from a sqlalchemy model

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