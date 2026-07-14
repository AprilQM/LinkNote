from pydantic import BaseModel


class CreateTagRequest(BaseModel):
    tag_name: str
    tag_color: str
    description: str = ""


class TagUserRequest(BaseModel):
    tag_id: int
    user_id: int


class DeleteTagRequest(BaseModel):
    tag_id: int
