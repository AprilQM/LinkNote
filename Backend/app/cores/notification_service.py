import time
from typing import Any, Dict
from sqlalchemy.orm import Session
import asyncio
import threading

from app.repositories import notification_repo


class NotificationService:
    """通知服务类"""

    @staticmethod
    def _create_notification(db: Session, user_id: int, title: str, 
                            content: Dict[str, Any], priority: int = 1) -> int:
        """创建通知"""
        notification = notification_repo.create_notification(
            db=db,
            user_id=user_id,
            title=title,
            content=content,
            priority=priority
        )
        return notification.id

    @staticmethod
    def _push_notification_async(user_id: int, notification_data: dict):
        """在新线程中异步推送通知"""
        try:
            # 导入 Socket.IO 广播函数
            from app.cores.socketio_events import broadcast_notification
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(broadcast_notification(user_id, notification_data))
            loop.close()
        except Exception as e:
            print(f"推送通知失败: {e}")

    @staticmethod
    def _push_notification(user_id: int, notification_data: dict):
        """在后台线程中推送通知"""
        thread = threading.Thread(
            target=NotificationService._push_notification_async,
            args=(user_id, notification_data)
        )
        thread.start()

    @staticmethod
    def create_notification(db: Session, user_id: int, title: str, 
                            content: Dict[str, Any], priority: int = 1) -> int:
        """
        通用通知创建方法
        
        Args:
            db: 数据库会话
            user_id: 接收通知的用户ID
            title: 通知标题
            content: 通知内容（字典格式，支持HTML等富文本）
            priority: 通知优先级（0:可忽略, 1:正常, 2:紧急）
            
        Returns:
            通知ID
        """
        now = time.strftime("%Y-%m-%d %H:%M:%S")
        
        # 创建数据库记录
        notification_id = NotificationService._create_notification(
            db=db,
            user_id=user_id,
            title=title,
            content=content,
            priority=priority
        )
        
        # 构建通知数据用于 Socket.IO 推送
        notification_data = {
            "id": notification_id,
            "title": title,
            "content": content,
            "priority": priority,
            "is_read": False,
            "created_at": now
        }
        
        # 通过 Socket.IO 推送通知
        NotificationService._push_notification(user_id, notification_data)
        
        return notification_id


# 创建全局服务实例
notification_service = NotificationService()
