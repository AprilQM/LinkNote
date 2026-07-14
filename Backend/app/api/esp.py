from app.repositories import user_repo, group_repo, post_repo, settings_repo, notification_repo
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

router = APIRouter(prefix="/api/esp", tags=["esp"], route_class=LoggedRoute)


@router.get("/message/list")
def get_esp_info(
        username: str,
        password: str,
        skip: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=100),
        unread_only: bool = Query(False),
        db: Session = Depends(get_db)
):
    """
        单片机消息列表
    """

    user = user_repo.get_user_by_username(db, username)

    if not user:
        raise HTTPException(status_code=400, detail="用户名或者密码错误")

    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=400, detail="用户名或者密码错误")

    notifications = notification_repo.get_user_notifications(
        db=db,
        user_id=user.id,
        skip=skip,
        limit=limit,
        unread_only=unread_only
    )

    unread_count = notification_repo.get_unread_count(db, user.id)

    return {
        "message": "success",
        "data": {
            "notifications": notifications,
            "total": len(notifications),
            "unread_count": unread_count
        }
    }