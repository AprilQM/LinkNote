from sqlalchemy.orm import Session
from app.models.settings import Settings as SettingsModel
from typing import Optional
import time


def get_notification_settings(db: Session, user_id: int) -> Optional[SettingsModel]:
    """获取用户通知设置"""
    return db.query(SettingsModel).filter(SettingsModel.user_id == user_id).first()


def create_notification_settings(db: Session, user_id: int) -> SettingsModel:
    """创建用户通知设置"""
    settings = SettingsModel(user_id=user_id)
    db.add(settings)
    db.commit()
    db.refresh(settings)
    return settings


def update_notification_settings(
    db: Session,
    user_id: int,
    matter_show: Optional[bool] = None,
    matter_duration: Optional[int] = None,
    usual_show: Optional[bool] = None,
    usual_duration: Optional[int] = None,
    ignore_show: Optional[bool] = None,
    ignore_duration: Optional[int] = None
) -> SettingsModel:
    """更新用户通知设置"""
    settings = get_notification_settings(db, user_id)
    if not settings:
        settings = create_notification_settings(db, user_id)
    
    # 只更新提供的字段
    if matter_show is not None:
        settings.matter_show = matter_show
    if matter_duration is not None:
        settings.matter_duration = matter_duration
    if usual_show is not None:
        settings.usual_show = usual_show
    if usual_duration is not None:
        settings.usual_duration = usual_duration
    if ignore_show is not None:
        settings.ignore_show = ignore_show
    if ignore_duration is not None:
        settings.ignore_duration = ignore_duration
    
    settings.updated_at = int(time.time())
    db.commit()
    db.refresh(settings)
    return settings


def delete_notification_settings(db: Session, user_id: int) -> bool:
    """删除用户通知设置"""
    settings = get_notification_settings(db, user_id)
    if not settings:
        return False
    db.delete(settings)
    db.commit()
    return True
