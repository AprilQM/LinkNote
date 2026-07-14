from pydantic import BaseModel


class MarkAsReadRequest(BaseModel):
    notification_id: int


class MarkAllAsReadRequest(BaseModel):
    pass


class DeleteNotificationRequest(BaseModel):
    notification_id: int
