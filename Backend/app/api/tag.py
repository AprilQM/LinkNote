from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import StreamingResponse, FileResponse

from sqlalchemy.orm import Session

from app.cores.auth import get_current_user
from app.database import get_db

from app.cores.log import LoggedRoute
from app.cores.notification_service import notification_service

from app.repositories import tag_repo, group_repo, user_repo

from app.models.users import User

from app.schemas import tag


import os

router = APIRouter(prefix="/api/tag", tags=["tag"], route_class=LoggedRoute)


@router.get("/user_list")
def get_user_tag_list(user_id: int, db: Session = Depends(get_db)):
    """
        获取用户标签列表
    """
    tags = tag_repo.get_tag_objects_by_user(db, user_id)
    # 去除隐私数据
    for i in tags:
        del i.created_at
        del i.id

    return {
        "message": "success",
        "data": {
            "tags": tags
        },
    }


@router.get("/tag_list")
def get_tag_list(tag_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        获取标签的所有用户
    """
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    users = tag_repo.get_users_by_tag(db, tag_id)

    response = []

    for user in users:
        user_info = user_repo.get_user_by_id(db, user.user_id)
        _avatar = "/api/file/default_avatar"
        if user_info.avatar:
            _avatar = "/api/file/compressed/" + user_info.avatar + "?max_size_kb=64"

        item = {
            "id": user_info.id,
            "username": user_info.username,
            "avatar": _avatar
        }

        response.append(item)

    return {
        "message": "success",
        "data": {
            "users": response
        },
    }


@router.get("/list")
def get_tag_list(skip: int = 0, limit: int = 40,db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        获取所有标签
    """
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    tags = tag_repo.get_all_tags(db, skip, limit)

    return {
        "message": "success",
        "data": {
            "tags": tags
        },
    }


@router.post("/create")
def create_tag(request: tag.CreateTagRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        创建标签
    """
    tag_name = request.tag_name
    tag_color = request.tag_color
    description = request.description

    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if tag_repo.get_tag_by_name(db, tag_name):
        raise HTTPException(status_code=400, detail="标签已存在")

    tag_repo.create_tag(db, tag_name, tag_color, description)
    return {
        "message": "success"
    }


@router.post("/join")
def join_tag(request: tag.TagUserRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        加入标签
    """
    tag_id = request.tag_id
    user_id = request.user_id
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if tag_repo.add_user_to_tag(db, tag_id, user_id):
        # 添加通知
        tag = tag_repo.get_tag_by_id(db, tag_id)
        notification_service.create_notification(
            db=db,
            user_id=user_id,
            title="分配了新标签",
            content=f"你被分配了标签: <jump url='/tag/{tag_id}'>{tag.tag_name if tag else '未知标签'}</jump>",
            priority=1
        )

        return {
            "message": "success"
        }
    else:
        raise HTTPException(status_code=400, detail="加入失败")


@router.delete("/delete")
def delete_tag(request: tag.DeleteTagRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        删除标签
    """
    tag_id = request.tag_id
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if tag_repo.delete_tag(db, tag_id):
        return {
            "message": "success"
        }
    else:
        raise HTTPException(status_code=400, detail="删除失败")


@router.delete("/leave")
def leave_tag(request: tag.TagUserRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        退出标签
    """
    tag_id = request.tag_id
    user_id = request.user_id
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if tag_repo.remove_user_from_tag(db, tag_id, user_id):
        return {
            "message": "success"
        }
    else:
        raise HTTPException(status_code=400, detail="退出失败")


