from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from sqlalchemy.exc import IntegrityError
from typing import Optional, Any, List

from app.models.notifications import Notification
from app.models.users import User


# =================================== 创建通知  ==========================================

def create_notification(
    db: Session,
    user_id: int,
    title: str,
    content: dict = None,
    priority: int = 1
) -> Optional[Notification]:
    """
    创建通知
    priority: 0-可忽略, 1-正常, 2-紧急
    """
    notification = Notification(
        user_id=user_id,
        title=title,
        content=content or {},
        priority=priority
    )

    db.add(notification)
    try:
        db.commit()
        db.refresh(notification)
        return notification
    except IntegrityError:
        db.rollback()
        return notification


# =================================== 获取通知  ==========================================

def get_notification_by_id(db: Session, notification_id: int) -> Optional[Notification]:
    return db.query(Notification).filter(Notification.id == notification_id).first()


def get_user_notifications(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 50,
    unread_only: bool = False
) -> List[Notification]:
    """
    获取用户的通知列表
    """
    query = db.query(Notification).filter(Notification.user_id == user_id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    return query.order_by(Notification.created_at.desc()).offset(skip).limit(limit).all()


def get_unread_count(db: Session, user_id: int) -> int:
    """
    获取用户未读通知数量
    """
    return db.query(Notification).filter(
        and_(Notification.user_id == user_id, Notification.is_read == False)
    ).count()


# =================================== 更新通知  ==========================================

def mark_as_read(db: Session, notification_id: int) -> bool:
    """
    标记单个通知为已读
    """
    notification = get_notification_by_id(db, notification_id)
    if not notification:
        return False
    
    notification.is_read = True
    db.commit()
    return True


def mark_all_as_read(db: Session, user_id: int) -> int:
    """
    标记用户所有通知为已读，返回影响的行数
    """
    result = db.query(Notification).filter(
        and_(Notification.user_id == user_id, Notification.is_read == False)
    ).update({"is_read": True})
    
    db.commit()
    return result


def update_notification(db: Session, notification_id: int, **kwargs: Any) -> Optional[Notification]:
    """
    更新通知信息
    """
    notification = get_notification_by_id(db, notification_id)
    if not notification:
        return None
    
    for key, value in kwargs.items():
        if hasattr(notification, key):
            setattr(notification, key, value)
    
    try:
        db.commit()
        db.refresh(notification)
        return notification
    except IntegrityError:
        db.rollback()
        return notification


# =================================== 删除通知  ==========================================

def delete_notification(db: Session, notification_id: int) -> bool:
    """
    删除通知
    """
    notification = get_notification_by_id(db, notification_id)
    if not notification:
        return False
    
    db.delete(notification)
    db.commit()
    return True


def delete_user_notifications(db: Session, user_id: int) -> int:
    """
    删除用户所有通知，返回删除的行数
    """
    result = db.query(Notification).filter(Notification.user_id == user_id).delete()
    db.commit()
    return result


def delete_read_notifications(db: Session, user_id: int) -> int:
    """
    删除用户已读的通知，返回删除的行数
    """
    result = db.query(Notification).filter(
        and_(Notification.user_id == user_id, Notification.is_read == True)
    ).delete()
    db.commit()
    return result