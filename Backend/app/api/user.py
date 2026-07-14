from app.repositories import user_repo, group_repo, post_repo, settings_repo, notification_repo, chat_repo
from app.cores.auth import get_current_user, create_access_token, TokenData
from app.models.users import User
from app.database import get_db
from app.cores.security import verify_password
from app.schemas import user as user_schema
from app.schemas import settings as settings_schema
from app.cores import encrypt
from app.cores.notification_service import notification_service
from app.cores.log import LoggedRoute

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Query

from app.redis_client import get_redis

import os
import time

router = APIRouter(prefix="/api/user", tags=["user"], route_class=LoggedRoute)


@router.get("/me")
def get_users(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    """
        根据请求头中的token获取当前用户的信息
    """
    avatar_url = "/api/file/default_avatar"
    background_url = "/api/file/default_background"
    if current_user.avatar:
        avatar_url = f"/api/file/{current_user.avatar}"
    if current_user.background:
        background_url = f"/api/file/{current_user.background}"

    # 获取通知设置
    notification_settings = settings_repo.get_notification_settings(db, current_user.id)
    if not notification_settings:
        notification_settings = settings_repo.create_notification_settings(db, current_user.id)

    data = {
        "id": current_user.id,
        "username": current_user.username,
        "register_type": current_user.register_type,
        "register_value": current_user.register_value,
        "is_admin": group_repo.is_user_admin(db, current_user.id),
        "is_ban": group_repo.is_user_ban(db, current_user.id),
        "can_check_in": current_user.last_check_in + int(os.getenv("CHECK_IN_INTERVAL", 86400)) < time.time(),
        "experience": current_user.experience,
        "slogan": current_user.slogan,
        "avatar": avatar_url,
        "background": background_url,
        "login_at": current_user.login_at,
        "is_system": user_repo.is_system(db, current_user.id),
        "notification_settings": {
            "matter": {
                "show": notification_settings.matter_show,
                "duration": notification_settings.matter_duration
            },
            "usual": {
                "show": notification_settings.usual_show,
                "duration": notification_settings.usual_duration
            },
            "ignore": {
                "show": notification_settings.ignore_show,
                "duration": notification_settings.ignore_duration
            }
        },
        'message_count': {
            'notification': notification_repo.get_unread_count(db, current_user.id),
            'chat': chat_repo.get_all_unread_count(db, current_user.id)
        }
    }
    return {
        "message": "success",
        "data": data,
    }


@router.get("/search")
def search_users(
    keyword: str = Query(...),
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    搜索用户
    """
    if len(keyword) < 2:
        raise HTTPException(status_code=400, detail="关键字过短")

    users = user_repo.search_users_by_keyword(db, keyword, skip, limit)

    response = []
    for user in users:
        avatar_url = "/api/file/default_avatar"
        if user.avatar:
            avatar_url = f"/api/file/compressed/{user.avatar}?max_size_ke=64"

        item = {
            "userId": user.id,
            "username": user.username,
            "avatar": avatar_url,
            "slogan": user.slogan or ""
        }
        response.append(item)

    return {
        "message": "success",
        "data": {
            "users": response
        }
    }


@router.get("/user_list")
def get_user_list(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
        管理员获取用户列表
    """
    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    users = user_repo.get_all_users(db, skip, limit)

    response = []

    for user in users:
        avatar_url = "/api/file/default_avatar"
        if user.avatar:
            avatar_url = f"/api/file/compressed/{user.avatar}?max_size_ke=64"

        item = {
            "user_id": user.id,
            "username": user.username,
            "avatar": avatar_url,
            "experience": user.experience,
            "register_type": user.register_type,
            "created_at": user.created_at
        }

        response.append(item)

    return {
        "message": "success",
        "data": {
            "users": response
        }
    }


@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)) -> dict:
    """
        根据用户id获取用户信息
    """
    user = user_repo.get_user_by_id(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="未知用户")

    avatar_url = "/api/file/default_avatar"
    background_url = "/api/file/default_background"
    if user.avatar:
        avatar_url = f"/api/file/{user.avatar}"
    if user.background:
        background_url = f"/api/file/{user.background}"

    data = {
        "id": user.id,
        "username": user.username,
        "is_admin": group_repo.is_user_admin(db, user_id),
        "is_ban": group_repo.is_user_ban(db, user_id),
        "avatar": avatar_url,
        "background": background_url,
        "slogan": user.slogan,
        "experience": user.experience,
        "is_system": user_repo.is_system(db, user_id)
    }
    if group_repo.is_user_admin(db, current_user.id) or user_id == current_user.id:
        data["register_type"] = user.register_type
        data["register_value"] = user.register_value
        data["can_check_in"] = user.last_check_in + int(os.getenv("CHECK_IN_INTERVAL", 86400)) < time.time()
        data["login_at"] = user.login_at

    return {
        "message": "success",
        "data": data,
    }


@router.post("/check_in")
def check_in(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> dict:
    """
        签到
    """
    if user_repo.add_experience(db, current_user.id, 1):
        return {
            "message": "success",
        }
    else:
        raise HTTPException(status_code=400, detail="签到失败")


def get_user_info(user_id: int, db: Session = Depends(get_db)):
    _avatar = '/api/file/default_avatar'
    user = user_repo.get_user_by_id(db, user_id)
    if user.avatar:
        _avatar = f'/api/file/compressed/{user.avatar}?max_size_ke=64'

    return {
        "id": user.id,
        "username": user.username,
        "avatar": _avatar
    }


@router.get('/post/create/{user_id}')
def get_user_post(user_id: int, db: Session = Depends(get_db)):
    """
        获取用户发布的帖子
    """
    response = []
    posts = post_repo.get_posts_by_author(db, user_id)
    for post in posts:
        if post.status != 3:
            continue
        user = get_user_info(post.author_id, db)
        item = {
            "id": post.id,
            "cover": "/api/file/compressed/" + post.content['componentList'][0]['content']['web_id'] + "?max_size_ke=64",
            "title": post.content['postTitle'],
            "author": user['username'],
            "author_avatar": user['avatar'],
        }
        response.append(item)
    return {
        "message": "success",
        "data": {
            "posts": response
        }
    }


@router.get('/post/like/{user_id}')
def get_user_post(user_id: int, db: Session = Depends(get_db)):
    """
        获取用户点赞的帖子
    """
    post_users = post_repo.get_post_user_by_user_relation(db, user_id, 1)
    response = []
    for post_user in post_users:
        post = post_repo.get_post_by_id(db, post_user.post_id)
        if post:
            if post.status != 3:
                continue
            user = get_user_info(post.author_id, db)
            item = {
                "id": post.id,
                "cover": "/api/file/compressed/" + post.content['componentList'][0]['content']['web_id'] + "?max_size_ke=64",
                "title": post.content['postTitle'],
                "author": user['username'],
                "author_avatar": user['avatar'],
            }
            response.append(item)

    return {
        "message": "success",
        "data": {
            "posts": response
        }
    }


@router.put("/space_image")
def update_avatar(request: user_schema.UpdateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    image_type = request.image_type
    web_id = request.web_id
    if image_type == "avatar":
        user_repo.update_user(db, current_user.id, avatar=web_id)
    elif image_type == "background":
        user_repo.update_user(db, current_user.id, background=web_id)
    else:
        raise HTTPException(status_code=400, detail="未知图片类型")

    # 添加通知
    type_map = {
        "avatar": "头像",
        "background": "壁纸"
    }
    type_name = type_map.get(image_type, image_type)
    notification_service.create_notification(
        db=db,
        user_id=current_user.id,
        title=f"你的{type_name}已更新",
        content=f"你的{type_name}已更新",
        priority=0
    )

    return {
        "message": "success"
    }


@router.put("/password")
def update_password(
    request: user_schema.UpdatePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    修改密码
    """
    r = get_redis()
    
    # 获取旧密码的私钥
    old_key_data = r.hget(f"rsa_key:{request.identification}", "private_key")
    if not old_key_data:
        raise HTTPException(status_code=400, detail="识别码已失效")
    
    # 获取新密码的私钥
    new_key_data = r.hget(f"rsa_key:{request.identification_new}", "private_key")
    if not new_key_data:
        raise HTTPException(status_code=400, detail="新密码识别码已失效")
    
    try:
        # 解密旧密码
        old_password = encrypt.rsa_decrypt_with_private_key(request.old_password, old_key_data)
        
        # 验证旧密码
        if not verify_password(old_password, current_user.password_hash):
            raise HTTPException(status_code=400, detail="旧密码错误")
        
        # 解密新密码
        new_password = encrypt.rsa_decrypt_with_private_key(request.new_password, new_key_data)
        
        # 更新密码
        user_repo.update_user(db, current_user.id, password=new_password)
        
        # 删除已使用的密钥
        r.delete(f"rsa_key:{request.identification}")
        r.delete(f"rsa_key:{request.identification_new}")
        
        # 添加通知
        notification_service.create_notification(
            db=db,
            user_id=current_user.id,
            title="你的密码已更新",
            content="你的密码已更新",
            priority=0
        )
        
        return {
            "message": "success"
        }
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"密码修改失败: {str(e)}")


@router.put("/username")
def update_username(
    request: user_schema.UpdateUsernameRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    修改用户名
    """
    username = request.username.strip()
    
    # 验证用户名格式
    if len(username) < 4:
        raise HTTPException(status_code=400, detail="用户名长度不能小于4")
    if len(username) > 15:
        raise HTTPException(status_code=400, detail="用户名长度不能大于15")
    
    # 检查用户名是否已被占用
    existing_user = user_repo.get_user_by_username(db, username)
    if existing_user and existing_user.id != current_user.id:
        raise HTTPException(status_code=400, detail="用户名已被占用")
    
    # 更新用户名
    user_repo.update_user(db, current_user.id, username=username)
    
    # 添加通知
    notification_service.create_notification(
        db=db,
        user_id=current_user.id,
        title="你的用户名已更新",
        content="你的用户名已更新",
        priority=0
    )
    
    return {
        "message": "success"
    }


@router.put("/slogan")
def update_slogan(
    request: user_schema.UpdateSloganRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    修改个性签名
    """
    slogan = request.slogan.strip()

    # 验证个性签名长度
    if len(slogan) > 100:
        raise HTTPException(status_code=400, detail="个性签名长度不能超过100个字符")
    
    # 更新个性签名
    user_repo.update_user(db, current_user.id, slogan=slogan)
    
    # 添加通知
    notification_service.create_notification(
        db=db,
        user_id=current_user.id,
        title="你的个性签名已更新",
        content="你的个性签名已更新",
        priority=0
    )
    
    return {
        "message": "success"
    }


@router.get("/settings")
def get_user_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取用户设置
    """
    # 获取通知设置
    notification_settings = settings_repo.get_notification_settings(db, current_user.id)
    if not notification_settings:
        notification_settings = settings_repo.create_notification_settings(db, current_user.id)

    return {
        "message": "success",
        "data": {
            "notification_settings": {
                "matter": {
                    "show": notification_settings.matter_show,
                    "duration": notification_settings.matter_duration
                },
                "usual": {
                    "show": notification_settings.usual_show,
                    "duration": notification_settings.usual_duration
                },
                "ignore": {
                    "show": notification_settings.ignore_show,
                    "duration": notification_settings.ignore_duration
                }
            }
        }
    }


@router.put("/settings")
def update_user_settings(
    request: settings_schema.UserSettings,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新用户设置
    """
    # 更新通知设置
    if request.notification_settings:
        settings_repo.update_notification_settings(
            db=db,
            user_id=current_user.id,
            matter_show=request.notification_settings.matter_show,
            matter_duration=request.notification_settings.matter_duration,
            usual_show=request.notification_settings.usual_show,
            usual_duration=request.notification_settings.usual_duration,
            ignore_show=request.notification_settings.ignore_show,
            ignore_duration=request.notification_settings.ignore_duration
        )
    
    return {
        "message": "success"
    }


@router.put("/update_by_admin/basic")
def update_user_admin_basic(
    request: user_schema.UpdateUserAdminBasic,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    管理员修改用户普通参数
    支持修改的字段：username, register_type, register_value, last_check_in, experience, login_at, slogan
    """

    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无管理员权限")

    # 构建更新字典，只包含非 None 的字段（user_id 除外）
    update_fields = {
        key: value for key, value in request.model_dump().items()
        if value is not None and key != 'user_id'
    }

    if not update_fields:
        raise HTTPException(status_code=400, detail="未提供要更新的字段")

    if user_repo.is_system(db, request.user_id):
        raise HTTPException(status_code=400, detail="系统用户无法修改")

    user = user_repo.update_user(db, request.user_id, **update_fields)

    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 构建修改字段列表
    field_name_map = {
        'username': '用户名',
        'register_type': '注册类型',
        'register_value': '注册值',
        'last_check_in': '最后签到时间',
        'experience': '经验值',
        'login_at': '最后登录时间',
        'slogan': '个性签名'
    }
    modified_fields = [field_name_map.get(key, key) for key in update_fields.keys()]
    modified_fields_str = '、'.join(modified_fields)

    notification_service.create_notification(
        db=db,
        user_id=request.user_id,
        title="你的用户信息已更新",
        content=f"你的{modified_fields_str}已更新",
        priority=0
    )

    return {
        "message": "success"
    }


@router.put("/update_by_admin/reset")
def reset_user_admin_fields(
    request: user_schema.ResetUserAdminFields,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    管理员重置用户特定字段为默认值
    """

    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无管理员权限")

    # 检查至少要重置一个字段
    if not request.reset_avatar and not request.reset_background and not request.reset_password:
        raise HTTPException(status_code=400, detail="未指定要重置的字段")

    if user_repo.is_system(db, request.user_id):
        raise HTTPException(status_code=400, detail="系统用户无法修改")

    # 构建更新字典
    update_fields = {}
    if request.reset_avatar:
        update_fields['avatar'] = None
    if request.reset_background:
        update_fields['background'] = None
    if request.reset_password:
        update_fields['password'] = "MTExMTEx"  # base64压缩后的111111

    user = user_repo.update_user(db, request.user_id, **update_fields)

    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    # 构建重置字段列表
    reset_fields = []
    if request.reset_avatar:
        reset_fields.append('头像')
    if request.reset_background:
        reset_fields.append('背景图')
    if request.reset_password:
        reset_fields.append('密码')
    reset_fields_str = '、'.join(reset_fields)

    notification_service.create_notification(
        db=db,
        user_id=request.user_id,
        title="你的账户信息已重置",
        content=f"你的{reset_fields_str}已重置",
        priority=0
    )

    return {
        "message": "success"
    }



