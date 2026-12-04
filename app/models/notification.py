from pydantic import BaseModel , Field
from enum import Enum
from typing import Literal , Any


class DeviceRegistration(BaseModel):
    fcm_token: str
    device_id: str
    platform: Literal["android", "ios"]

class NotificationType(str, Enum):
    REWARD = "reward"
    PICKUP = "pickup"
    REQUEST = "request"
    SYSTEM = "system"


class NotificationLanguage(BaseModel):
    title: str
    description: str


class NotificationCreate(BaseModel):
    type: NotificationType
    language: dict[str, NotificationLanguage]
    metadata: dict[str, Any] = Field(default_factory=dict)


class NotificationRecord(NotificationCreate):
    created_at: int
