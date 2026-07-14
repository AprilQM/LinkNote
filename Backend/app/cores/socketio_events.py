# socketio_events.py
# Socket.IO 事件处理器

import os
import time
from jose import jwt, JWTError
from typing import Optional

from app.cores.socketio_server import sio
from app.cores.auth import TokenData
from app.database import get_direct_db
from app.repositories import user_repo, chat_repo, notification_repo


# ==================== 认证相关 ====================

def verify_token(token: str) -> Optional[dict]:
    """验证 JWT Token 并返回用户信息"""
    SECRET_KEY = os.getenv("JWT_SECRET_KEY", "default_key")
    ALGORITHM = "HS256"
    
    try:
        # 移除 Bearer 前缀
        if token.startswith("Bearer "):
            token = token[7:]
            
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        token_data = TokenData.model_validate(payload)
        return {
            "id": token_data.id,
            "username": token_data.sub,
            "is_admin": token_data.is_admin,
            "is_ban": token_data.is_ban
        }
    except (JWTError, ValueError, TypeError) as e:
        print(f"[Socket.IO] Token 验证失败: {e}")
        return None


# ==================== 连接事件 ====================

@sio.event
async def connect(sid, environ, auth):
    """
    客户端连接事件
    auth: {"token": "Bearer xxx"}
    """
    if not auth or "token" not in auth:
        print(f"[Socket.IO] 连接拒绝: 缺少 token")
        return False
    
    user_info = verify_token(auth["token"])
    if not user_info:
        print(f"[Socket.IO] 连接拒绝: token 无效")
        return False
    
    # 检查用户是否被封禁
    if user_info["is_ban"] and not user_info["is_admin"]:
        print(f"[Socket.IO] 连接拒绝: 用户已封禁")
        return False
    
    # 存储用户信息到 session
    async with sio.session(sid) as session:
        session["user_id"] = user_info["id"]
        session["username"] = user_info["username"]
        session["is_admin"] = user_info["is_admin"]
    
    # 将用户加入个人房间（用于私聊通知）
    user_room = f"user_{user_info['id']}"
    await sio.enter_room(sid, user_room)
    
    print(f"[Socket.IO] 用户 {user_info['username']} ({user_info['id']}) 已连接")
    
    # 连接成功后立即推送未读计数
    with get_direct_db() as db:
        try:
            # 获取未读通知数
            notification_count = notification_repo.get_unread_count(db, user_info["id"])
            
            # 获取未读聊天消息数
            chat_count = chat_repo.get_all_unread_count(db, user_info["id"])
            
            # 推送未读计数
            await sio.emit("unread_count", {
                "notification": notification_count,
                "chat": chat_count
            }, to=sid)
            
            print(f"[Socket.IO] 推送未读计数: 通知={notification_count}, 聊天={chat_count}")
        except Exception as e:
            print(f"[Socket.IO] 获取未读计数失败: {e}")
    
    # 发送连接成功确认
    await sio.emit("connected", {
        "user_id": user_info["id"],
        "username": user_info["username"],
        "timestamp": time.time()
    }, to=sid)
    
    return True


@sio.event
async def disconnect(sid):
    """客户端断开连接事件"""
    try:
        async with sio.session(sid) as session:
            user_id = session.get("user_id")
            username = session.get("username")
            print(f"[Socket.IO] 用户 {username} ({user_id}) 已断开连接")
    except Exception:
        pass


# ==================== 聊天相关事件 ====================

@sio.event
async def join_chat(sid, data):
    """
    加入聊天房间
    data: {"chat_id": 123}
    """
    chat_id = data.get("chat_id")
    if not chat_id:
        return {"error": "缺少 chat_id"}
    
    async with sio.session(sid) as session:
        user_id = session.get("user_id")
    
    with get_direct_db() as db:
        # 验证用户是否为会话成员
        chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, user_id)
        if not chat_user:
            return {"error": "您没有加入该会话"}
        
        # 加入房间
        chat_room = f"chat_{chat_id}"
        await sio.enter_room(sid, chat_room)
        
        print(f"[Socket.IO] 用户 {user_id} 加入聊天房间 {chat_id}")
        
        return {"success": True, "chat_id": chat_id}


@sio.event
async def leave_chat(sid, data):
    """
    离开聊天房间
    data: {"chat_id": 123}
    """
    chat_id = data.get("chat_id")
    if not chat_id:
        return {"error": "缺少 chat_id"}
    
    chat_room = f"chat_{chat_id}"
    await sio.leave_room(sid, chat_room)
    
    async with sio.session(sid) as session:
        user_id = session.get("user_id")
        print(f"[Socket.IO] 用户 {user_id} 离开聊天房间 {chat_id}")
    
    return {"success": True, "chat_id": chat_id}


@sio.event
async def chat_message(sid, data):
    """
    发送聊天消息
    data: {"chat_id": 123, "content": {"type": "text", "content": "hello"}}
    """
    chat_id = data.get("chat_id")
    content = data.get("content")
    
    if not chat_id or not content:
        return {"error": "缺少必要参数"}
    
    async with sio.session(sid) as session:
        user_id = session.get("user_id")
        username = session.get("username")
    
    with get_direct_db() as db:
        # 验证用户是否为会话成员
        chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, user_id)
        if not chat_user:
            return {"error": "您没有加入该会话"}
        
        # 获取用户头像
        user = user_repo.get_user_by_id(db, user_id)
        avatar_url = "/api/file/default_avatar"
        if user and user.avatar:
            avatar_url = f"/api/file/compressed/{user.avatar}?max_size_ke=64"
        
        # 构造消息内容
        content_data = {
            "type": content.get("type", "text"),
            "content": content.get("content", "")
        }
        
        # 保存消息到数据库
        message = chat_repo.create_chat_message(
            db=db,
            chat_id=chat_id,
            sender_id=user_id,
            content=content_data
        )
        
        if message:
            # 增加其他用户的未读消息数
            users = chat_repo.get_users_by_chat(db, chat_id)
            for user in users:
                if user.id != user_id:
                    chat_repo.increment_unread_count(db, chat_id, user.id)
            
            # 构造消息数据
            message_data = {
                "id": message.id,
                "chat_id": chat_id,
                "sender_id": user_id,
                "sender_username": username,
                "sender_avatar": avatar_url,
                "content": content_data,
                "created_at": message.created_at
            }
            
            # 广播到聊天房间
            chat_room = f"chat_{chat_id}"
            await sio.emit("chat_message", message_data, room=chat_room)
            
            return {"success": True, "message_id": message.id}
    
    return {"error": "发送消息失败"}


# ==================== 通知相关事件 ====================

@sio.event
async def mark_notification_read(sid, data):
    """
    标记通知为已读
    data: {"notification_id": 123}
    """
    notification_id = data.get("notification_id")
    if not notification_id:
        return {"error": "缺少 notification_id"}
    
    async with sio.session(sid) as session:
        user_id = session.get("user_id")
    
    with get_direct_db() as db:
        notification = notification_repo.get_notification_by_id(db, notification_id)
        
        if not notification:
            return {"error": "通知不存在"}
        
        if notification.user_id != user_id:
            return {"error": "无权操作此通知"}
        
        success = notification_repo.mark_as_read(db, notification_id)
        
        if success:
            # 通知客户端更新
            await sio.emit("notification_read", {
                "notification_id": notification_id
            }, to=sid)
            
            return {"success": True}
    
    return {"error": "操作失败"}


@sio.event
async def mark_all_notifications_read(sid, data):
    """标记所有通知为已读"""
    async with sio.session(sid) as session:
        user_id = session.get("user_id")
    
    with get_direct_db() as db:
        count = notification_repo.mark_all_as_read(db, user_id)
        
        await sio.emit("all_notifications_read", {
            "affected_count": count
        }, to=sid)
        
        return {"success": True, "affected_count": count}


# ==================== 广播函数（供其他模块调用） ====================

async def broadcast_chat_message(chat_id: int, message_data: dict):
    """
    广播聊天消息到指定会话
    供 HTTP API 调用
    """
    chat_room = f"chat_{chat_id}"
    print(f"[Socket.IO] 广播消息到聊天房间: {chat_room}")
    await sio.emit("chat_message", message_data, room=chat_room)


async def broadcast_notification(user_id: int, notification_data: dict):
    """
    推送通知到指定用户
    供通知服务调用
    """
    user_room = f"user_{user_id}"
    await sio.emit("notification", notification_data, room=user_room)


async def broadcast_unread_count(user_id: int, notification_count: int = None, chat_count: int = None):
    """
    推送未读计数更新
    """
    user_room = f"user_{user_id}"
    data = {}
    
    if notification_count is not None:
        data["notification"] = notification_count
    if chat_count is not None:
        data["chat"] = chat_count
    
    if data:
        await sio.emit("unread_count_update", data, room=user_room)
