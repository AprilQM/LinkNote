from pydantic import BaseModel


class createRequest(BaseModel):
    content: str
    post_id: int
    parent_id: int
    target_id: int


class deleteRequest(BaseModel):
    comment_id: int
