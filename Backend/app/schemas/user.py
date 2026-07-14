from pydantic import BaseModel
from typing import Literal, Optional


class UpdateRequest(BaseModel):
    image_type: Literal['avatar', 'background']
    web_id: Optional[str]


class UpdatePasswordRequest(BaseModel):
    old_password: str
    new_password: str
    identification: str
    identification_new: str


class UpdateUsernameRequest(BaseModel):
    username: str


class UpdateSloganRequest(BaseModel):
    slogan: str


class UpdateUserAdminBasic(BaseModel):
    """管理员修改用户普通参数"""
    user_id: int
    username: Optional[str] = None
    register_type: Optional[str] = None
    register_value: Optional[str] = None
    last_check_in: Optional[int] = None
    experience: Optional[int] = None
    login_at: Optional[int] = None
    slogan: Optional[str] = None


class ResetUserAdminFields(BaseModel):
    """管理员重置用户特定字段为默认值"""
    user_id: int
    reset_avatar: Optional[bool] = False
    reset_background: Optional[bool] = False
    reset_password: Optional[bool] = False
