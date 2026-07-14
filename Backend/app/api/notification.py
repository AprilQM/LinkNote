from app.repositories import notification_repo
from app.cores.auth import get_current_user
from app.models.users import User
from app.database import get_db
from app.cores.log import LoggedRoute

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from app.schemas.notification import *

router = APIRouter(prefix="/api/notification", tags=["notification"], route_class=LoggedRoute)


@router.get("/list")
def get_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    unread_only: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取当前用户的通知列表
    """
    notifications = notification_repo.get_user_notifications(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        unread_only=unread_only
    )
    
    unread_count = notification_repo.get_unread_count(db, current_user.id)
    
    return {
        "message": "success",
        "data": {
            "notifications": notifications,
            "total": len(notifications),
            "unread_count": unread_count
        }
    }


@router.get("/unread_count")
def get_unread_notifications_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取未读通知数量
    """
    count = notification_repo.get_unread_count(db, current_user.id)
    
    return {
        "message": "success",
        "data": {
            "unread_count": count
        }
    }


@router.post("/mark_as_read")
def mark_notification_as_read(
    request: MarkAsReadRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    标记通知为已读
    """
    notification = notification_repo.get_notification_by_id(db, request.notification_id)
    
    if not notification:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    if notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作此通知")
    
    success = notification_repo.mark_as_read(db, request.notification_id)
    
    return {
        "message": "success" if success else "failed"
    }


@router.post("/mark_all_as_read")
def mark_all_as_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    标记所有通知为已读
    """
    count = notification_repo.mark_all_as_read(db, current_user.id)
    
    return {
        "message": "success",
        "data": {
            "affected_count": count
        }
    }


@router.delete("/delete")
def delete_notification(
    request: DeleteNotificationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除通知
    """
    notification = notification_repo.get_notification_by_id(db, request.notification_id)
    
    if not notification:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    if notification.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作此通知")
    
    success = notification_repo.delete_notification(db, request.notification_id)
    
    return {
        "message": "success" if success else "failed"
    }


@router.delete("/delete_all")
def delete_all_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除所有通知
    """
    count = notification_repo.delete_user_notifications(db, current_user.id)
    
    return {
        "message": "success",
        "data": {
            "affected_count": count
        }
    }


@router.delete("/delete_read")
def delete_read_notifications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除已读通知
    """
    count = notification_repo.delete_read_notifications(db, current_user.id)
    
    return {
        "message": "success",
        "data": {
            "affected_count": count
        }
    }
