from pydantic import BaseModel
from typing import Literal


class CreateGroup(BaseModel):
    name: str
    slug: str
    description: str
    owner_id: int


class UpdateGroup(BaseModel):
    group_id: int
    new_info: dict


class JoinGroup(BaseModel):
    user_ids: list
    group_id: int
    user_power: Literal[0, 1] = 0 


class LeaveGroup(BaseModel):
    user_ids: list
    group_id: int


class UpdateUserPower(BaseModel):
    group_id: int
    user_id: int
    user_power: Literal[0, 1] = 0


class GroupOperationRequest(BaseModel):
    operation: str
    group_id: int
    user_ids: list[int] = []
    params: dict = {}
