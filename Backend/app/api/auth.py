from app.repositories import user_repo, group_repo
from app.cores.auth import get_current_user, create_access_token, TokenData
from app.database import get_db
from app.cores.security import verify_password
from app.cores.encrypt import rsa_decrypt_with_private_key
from app.cores.log import LoggedRoute
from app.cores.notification_service import notification_service

from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends, HTTPException, Query, Request

import uuid
import os
import time
from app.redis_client import get_redis

from app.cores.email import send_email
from app.cores.auth import check_smart_school_login

from app.schemas import auth as auth_schema

from typing import Annotated
from app.cores.log import LoggedRoute

router = APIRouter(prefix="/api/auth", tags=["auth"], route_class=LoggedRoute)


@router.post("/login")
def login(request: auth_schema.LoginRequest, req: Request, db: Session = Depends(get_db)) -> dict:
    """
        用户登录
    """
    r = get_redis()

    username = request.username

    if r.hget(f"rsa_key:{request.identification}", "private_key") is None:
        raise HTTPException(400, detail="识别码不存在")

    private_key = r.hget(f"rsa_key:{request.identification}", "private_key")

    r.delete(f"rsa_key:{request.identification}")

    try:
        password = rsa_decrypt_with_private_key(request.password, private_key)
    except ValueError:
        raise HTTPException(400, detail="密码解密失败")

    user = user_repo.get_user_by_username(db, username)
    if user is None:
        raise HTTPException(status_code=404, detail="未知用户")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    is_admin = group_repo.is_user_admin(db, user.id)
    is_ban = group_repo.is_user_ban(db, user.id)
    # 制作token
    token = create_access_token(TokenData(
        id=user.id,
        sub=user.username,
        register_value=user.register_value,
        is_admin=is_admin,
        is_ban=is_ban,
    ))

    avatar_url = "/api/file/default_avatar"
    background_url = "/api/file/default_background"
    if user.avatar:
        avatar_url = f"/api/file/{user.avatar}"
    if user.background:
        background_url = f"/api/file/{user.background}"

    # 获取通知设置
    from app.repositories import settings_repo, notification_repo, chat_repo
    notification_settings = settings_repo.get_notification_settings(db, user.id)
    if not notification_settings:
        notification_settings = settings_repo.create_notification_settings(db, user.id)

    data = {
        "id": user.id,
        "username": user.username,
        "register_type": user.register_type,
        "register_value": user.register_value,
        "is_admin": is_admin,
        "is_ban": is_ban,
        "experience": user.experience,
        "slogan": user.slogan,
        "can_check_in": user.last_check_in + int(os.getenv("CHECK_IN_INTERVAL", 86400)) < time.time(),
        "avatar": avatar_url,
        "background": background_url,
        "token": token,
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
        "message_count": {
            "notification": notification_repo.get_unread_count(db, user.id),
            "chat": chat_repo.get_all_unread_count(db, user.id)
        }
    }

    # 添加登录通知
    # 获取客户端IP
    client_ip = req.client.host if req.client else None
    
    # 获取User-Agent
    user_agent = req.headers.get("user-agent")
    
    notification_service.create_notification(
        db=db,
        user_id=user.id,
        title="账号登录提醒",
        content=f"IP地址：{client_ip or '未知'}<br>时间：{time.strftime('%Y-%m-%d %H:%M:%S')}<br>设备：{user_agent or '未知设备'}",
        priority=1
    )

    return {
        "message": "success",
        "data": data,
    }


@router.post("/email/register")
def register(request: auth_schema.RegisterRequest, db: Session = Depends(get_db)) -> dict:
    """
        用户注册
    """
    r = get_redis()

    username = request.username
    email = request.email

    if r.hget(f"rsa_key:{request.identification}", "private_key") is None:
        raise HTTPException(400, detail="识别码不存在")

    private_key = r.hget(f"rsa_key:{request.identification}", "private_key")

    # 保存私钥到 emailRegister 中，不删除 rsa_key，延长有效期以匹配注册流程
    r.expire(f"rsa_key:{request.identification}", 60*30)

    try:
        password = rsa_decrypt_with_private_key(request.password, private_key)
    except ValueError:
        raise HTTPException(400, detail="密码解密失败")

    user = user_repo.get_user_by_username(db, username)
    if user:
        raise HTTPException(status_code=400, detail="用户已存在")

    user = user_repo.get_user_by_register(db, "email",  email)
    if user:
        raise HTTPException(400, detail="邮箱已存在")

    if len(username) > 15:
        raise HTTPException(400, detail="用户名长度不能大于15")

    if len(username) < 4:
        raise HTTPException(400, detail="用户名长度不能小于4")

    if r.get(f"emailRegister:{email}") is not None:
        last_code = r.get(f"emailRegister:{email}")
        r.delete(f"emailRegister:{email}")
        r.delete(f"emailRegister:{last_code}")

    code = uuid.uuid4().hex
    r.hset(f"emailRegister:{code}", mapping={
        "username": username,
        "password": request.password,  # 保存 RSA 加密的密码
        "email": email,
        "is_verify": "False",
        "rsa_identification": request.identification,  # 保存 RSA 识别码
    })
    r.expire(f"emailRegister:{code}", 60*30)

    r.set(f"emailRegister:{email}", code, ex=60*30)

    public_ip = os.getenv("PUBLIC_IP", "127.0.0.1")
    public_port = os.getenv("PUBLIC_PORT", "8000")
    send_email(
        email,
        "注册验证",
        "这是一封注册语链账号时所用到的验证邮箱信件，有效期为30分钟。如果这并不是您操作的，请忽略此消息。如之前发送过验证信封，按最新信封为准。",
        f'http://{public_ip}:{public_port}/verify_code?code={code}'
    )

    return {"message": "success"}


@router.get("/email/verify_state")
def verify_state(
    email: Annotated[str, Query(..., description="用户邮箱")]
) -> dict:
    """
    验证码状态（通过 email 查询）
    """
    r = get_redis()
    if r.get(f"emailRegister:{email}") is None:
        raise HTTPException(400, detail="验证码已过期")

    verification_code = r.get(f"emailRegister:{email}")
    if r.hget(f"emailRegister:{verification_code}", "is_verify") == "True":
        # 获取 rsa_identification 并清理 RSA 密钥
        rsa_identification = r.hget(f"emailRegister:{verification_code}", "rsa_identification")
        if rsa_identification:
            r.delete(f"rsa_key:{rsa_identification}")
        r.delete(f"emailRegister:{verification_code}")
        r.delete(f"emailRegister:{email}")
        return {"message": "verified"}
    else:
        return {"message": "not_verified"}


@router.post("/email/verify_code")
def verify_code(request: auth_schema.VerifyCodeRequest, db: Session = Depends(get_db)) -> dict:
    code = request.code

    r = get_redis()
    if r.hget(f"emailRegister:{code}", "is_verify") == "True":
        raise HTTPException(400, detail="验证码已验证")

    username = r.hget(f"emailRegister:{code}", "username")
    encrypted_password = r.hget(f"emailRegister:{code}", "password")
    email = r.hget(f"emailRegister:{code}", "email")
    rsa_identification = r.hget(f"emailRegister:{code}", "rsa_identification")

    if not all([username, encrypted_password, email, rsa_identification]):
        raise HTTPException(400, detail="验证码无效或已过期")

    # 获取私钥解密密码
    private_key = r.hget(f"rsa_key:{rsa_identification}", "private_key")
    if not private_key:
        raise HTTPException(400, detail="私钥不存在或已过期")

    try:
        password = rsa_decrypt_with_private_key(encrypted_password, private_key)
    except ValueError:
        raise HTTPException(400, detail="密码解密失败")

    try:
        user = user_repo.create_user(
            db,
            username=username,
            register_type="email",
            register_value=email,
            password=password,
        )
        r.hset(f"emailRegister:{code}", "is_verify", "True")
        
        # 清理 RSA 密钥
        r.delete(f"rsa_key:{rsa_identification}")
        
        # 添加欢迎通知
        notification_service.create_notification(
            db=db,
            user_id=user.id,
            title="欢迎加入LinkNote",
            content=f"{username}欢迎来到LinkNote！请前往设置查看用户协议，了解平台使用规范。",
            priority=1
        )
        
        return {"message": "success"}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))


@router.post('/smart_school/verify')
def smart_school_verify(request: auth_schema.VerifySmartSchoolRequest) -> dict:
    response = check_smart_school_login(request.idcard, request.password)
    if not response["status"]:
        raise HTTPException(400, detail="验证失败，账号或密码错误！")

    r = get_redis()
    idcard_identification = uuid.uuid4().hex
    r.set(f"smartSchoolRegister:{idcard_identification}", request.idcard, ex=60*2)  # 时效2分钟

    return {
        "message": "success",
        "data":{
            "identification": idcard_identification,
        }
    }


@router.post('/smart_school/register')
def smart_school_register(request: auth_schema.RegisterSmartSchoolRequest, db: Session = Depends(get_db)) -> dict:
    idcard_identification = request.idcard_identification
    rsa_identification = request.rsa_identification
    username = request.username

    r = get_redis()

    if r.get(f"smartSchoolRegister:{idcard_identification}") is None:
        raise HTTPException(400, detail="智慧食堂验证已过期")

    idcard = r.get(f"smartSchoolRegister:{idcard_identification}")

    r.delete(f"smartSchoolRegister:{idcard_identification}")

    if r.hget(f"rsa_key:{rsa_identification}", "private_key") is None:
        raise HTTPException(400, detail="公钥识别码不存在")

    private_key = r.hget(f"rsa_key:{rsa_identification}", "private_key")

    r.delete(f"rsa_key:{rsa_identification}")

    try:
        password = rsa_decrypt_with_private_key(request.password, private_key)
    except ValueError:
        raise HTTPException(400, detail="密码解密失败")

    user = user_repo.get_user_by_username(db, username)
    if user:
        raise HTTPException(status_code=400, detail="用户已存在")

    user = user_repo.get_user_by_register(db, "smart_school",  idcard)
    if user:
        raise HTTPException(400, detail="智慧食堂账户已经被使用")

    if len(username) > 15:
        raise HTTPException(400, detail="用户名长度不能大于15")

    if len(username) < 4:
        raise HTTPException(400, detail="用户名长度不能小于4")

    try:
        user = user_repo.create_user(
            db,
            username=username,
            register_type="smart_school",
            register_value=idcard,
            password=password,
        )
        r.delete(f"smartSchoolRegister:{idcard_identification}")
        r.delete(f"rsa_key:{rsa_identification}")
        
        # 添加欢迎通知
        notification_service.create_notification(
            db=db,
            user_id=user.id,
            title="欢迎加入LinkNote",
            content="欢迎来到LinkNote！请前往设置查看用户协议，了解平台使用规范。",
            priority=1
        )
        
        return {"message": "success"}
    except ValueError as e:
        raise HTTPException(400, detail=str(e))
