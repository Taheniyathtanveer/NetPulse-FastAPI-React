from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DeviceType = Literal["router", "switch", "server"]
DeviceStatus = Literal["online", "offline"]


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    device_type: DeviceType
    ip_address: str = Field(min_length=1, max_length=45)
    status: DeviceStatus = "offline"


class DeviceRead(DeviceCreate):
    model_config = ConfigDict(from_attributes=True)
    device_id: str


class StatusUpdate(BaseModel):
    status: DeviceStatus