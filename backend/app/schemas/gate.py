import uuid

from pydantic import BaseModel, ConfigDict


class GateBase(BaseModel):
    code: str
    concourse: str = "A"
    supports_international: bool = True
    is_active: bool = True


class GateCreate(GateBase):
    pass


class GateOut(GateBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
