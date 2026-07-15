from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, Response, Request
from fastapi.responses import StreamingResponse, FileResponse

from sqlalchemy.orm import Session

from app.cores.auth import get_current_user
from app.database import get_db
from app.redis_client import get_redis

from app.cores.log import LoggedRoute
from app.cores import file as file_util
from app.cores.image_compressor import image_compressor
from app.cores.file_reader import file_reader

from app.repositories import file_repo, group_repo, user_repo

from app.models.users import User

from app.schemas import group as group_schemas

from app.cores.group_operations import execute_operation, get_operation_list
import app.cores.group_operation_actions

router = APIRouter(prefix="/api/group", tags=["group"], route_class=LoggedRoute)


@router.get("/group_list")
def get_group_list(skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """获取组列表"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    return group_repo.get_all_groups(db, skip, limit)


@router.get("/user_list")
def get_user_list(group_id: int, skip: int = 0, limit: int = 20, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """获取组成员"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    response = []
    for group_user in group_repo.get_users_by_group_id(db, group_id, skip, limit):
        user = user_repo.get_user_by_id(db, group_user.user_id)
        group_user = group_repo.get_group_user_by_ids(db, group_id, group_user.user_id)
        item = {
            "id": user.id,
            "username": user.username,
            "user_power": group_user.user_power,
            "joined_at": group_user.joined_at
        }
        response.append(item)

    return response


@router.post("/operation")
def execute_group_operation(
    request: group_schemas.GroupOperationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """执行组操作（通过装饰器注册的操作）"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    group = group_repo.get_group_by_id(db, request.group_id)
    if not group:
        raise HTTPException(status_code=404, detail="组不存在")

    # 校验用户是否在组中
    user_ids = request.user_ids
    if not user_ids:
        group_users = group_repo.get_users_by_group_id(db, request.group_id, 0, 10000)
        user_ids = [gu.user_id for gu in group_users]
        if not user_ids:
            user_ids = [current_user.id]

    for user_id in user_ids:
        if not group_repo.get_group_user_by_ids(db, request.group_id, user_id):
            raise HTTPException(status_code=400, detail=f"用户 {user_id} 不在组中")

    try:
        success = execute_operation(
            request.operation,
            db,
            request.group_id,
            user_ids,
            **request.params or {}
        )
        return {
            "message": "success",
            "data": {"success": success}
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/operations")
def list_operations():
    """获取可用的组操作列表"""
    return {
        "message": "success",
        "data": get_operation_list()
    }

@router.get("/{group_id}")
def get_group(group_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    return group_repo.get_group_by_id(db, group_id)


@router.post("/create")
def create_group(request: group_schemas.CreateGroup, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """创建组"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    group = group_repo.get_group_by_slug(db, request.slug)
    if group:
        raise HTTPException(status_code=400, detail="组已存在")

    group = group_repo.create_group(db, request.name, request.slug, request.description, current_user.id)

    return {
        'message': 'success',
        "data": {
            "group_id": group.id
        }
    }


@router.delete("/delete")
def delete_group(group_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """删除组"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    group = group_repo.get_group_by_id(db, group_id)

    if group.slug in ["admin", "ban", "default"]:
        raise HTTPException(status_code=400, detail="内置组无法删除")

    group_repo.delete_group(db, group_id)

    return {
        "message": "success"
    }


@router.post("/update")
def update_group(request: group_schemas.UpdateGroup, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """更新组信息"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    group = group_repo.get_group_by_id(db, request.group_id)

    if group.slug in ["admin", "ban", "default"]:
        raise HTTPException(status_code=400, detail="内置组无法进行组信息修改")

    for i in request.new_info:
        if i not in group_repo.GROUP_UPDATE_FIELDS:
            raise HTTPException(status_code=400, detail="参数错误")

    group_repo.update_group(db, request.group_id, **request.new_info)

    return {
        "message": "success"
    }


@router.post("/join")
def join_group(request: group_schemas.JoinGroup, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """将用户加入到组"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if group_repo.get_group_by_id(db, request.group_id).slug == 'admin':
        current_group_user = group_repo.get_group_user_by_ids(db, request.group_id, current_user.id)
        if request.user_power > current_group_user.user_power:
            raise HTTPException(status_code=400, detail="权限不足")

    fail_list = []

    for user_id in request.user_ids:
        if not user_repo.get_user_by_id(db, user_id):
            fail_list.append(user_id)
            continue

        if user_repo.is_system(db, user_id):
            fail_list.append(user_id)
            continue
        group_repo.add_user_to_group(db, request.group_id, user_id, request.user_power)

    return {
        "message": "success",
        "data": {
            "fail_list": fail_list
        }
    }


@router.delete("/leave")
def leave_group(request: group_schemas.LeaveGroup, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """将用户从组中移除"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    current_group_user = group_repo.get_group_user_by_ids(db, request.group_id, current_user.id)

    fail_list = []

    for user_id in request.user_ids:
        if user_repo.is_system(db, user_id):
            fail_list.append(user_id)
            continue

        if group_repo.get_group_by_id(db, request.group_id).slug == 'admin':
            group_user = group_repo.get_group_user_by_ids(db, request.group_id, user_id)
            if group_user:
                if current_group_user.user_power <= group_user.user_power:
                    fail_list.append(user_id)
                    continue

        if not group_repo.get_group_user_by_ids(db, request.group_id, user_id):
            fail_list.append(user_id)
            continue

        group_repo.remove_user_from_group(db, request.group_id, user_id)

    return {
        "message": "success",
        "data": {
            "fail_list": fail_list
        }
    }


@router.put("/update_user_power")
def update_user_power(request: group_schemas.UpdateUserPower, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """更新用户组权限"""
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if request.user_power not in group_repo.ALLOWED_USER_POWERS:
        raise HTTPException(status_code=400, detail="参数错误")

    if user_repo.is_system(db, request.user_id):
        raise HTTPException(status_code=400, detail="系统用户无法修改权限")

    group_repo.update_user_power(db, request.group_id, request.user_id, request.user_power)

    return {
        "message": "success"
    }


