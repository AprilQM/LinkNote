from pydantic import BaseModel
from typing import Optional, Dict, Any
from app.models.users import User


class RequestRequest(BaseModel):
    target_id: int


class AcceptRequest(BaseModel):
    target_id: int


class RejectRequest(BaseModel):
    target_id: int


class UpdateChatSetting(BaseModel):
    chat_id: int
    is_mute: bool
    is_set_top: bool


class DeleteChatSession(BaseModel):
    chat_id: int


class SendMessage(BaseModel):
    chat_id: int
    content: Dict[str, Any]


class DeleteMessage(BaseModel):
    chat_id: int
    message_id: int


class CreateChatSession(BaseModel):
    usernames: list[str]


class SetMemberRole(BaseModel):
    chat_id: int
    user_id: int
    is_admin: bool


class KickMember(BaseModel):
    chat_id: int
    user_id: int


class UpdateChatName(BaseModel):
    chat_name: str


class InviteMember(BaseModel):
    usernames: list[str]

