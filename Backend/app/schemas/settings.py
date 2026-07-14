from pydantic import BaseModel
from typing import Optional


class NotificationSettings(BaseModel):
    matter_show: Optional[bool] = True
    matter_duration: Optional[int] = 0
    usual_show: Optional[bool] = True
    usual_duration: Optional[int] = 10
    ignore_show: Optional[bool] = True
    ignore_duration: Optional[int] = 5


class UserSettings(BaseModel):
    notification_settings: Optional[NotificationSettings] = None