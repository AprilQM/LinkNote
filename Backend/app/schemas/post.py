from pydantic import BaseModel


class createRequest(BaseModel):
    content: dict


class updatePostRequest(BaseModel):
    content: dict


class createRelationRequest(BaseModel):
    post_id: int
    relation_type: int


class updatePostStatusRequest(BaseModel):
    post_id: int
    status: int
    reason: str =  ""


class setTopRequest(BaseModel):
    post_id: int
    is_set_top: bool

