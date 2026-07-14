from app.repositories import user_repo, group_repo, post_repo, chat_repo
from app.cores.auth import get_current_user, create_access_token, TokenData
from app.models.users import User
from app.database import get_db
from app.cores.security import verify_password
from app.cores.log import LoggedRoute

from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from app.schemas import chat as chat_schema

from app.cores.notification_service import notification_service

from app.models.chats import ChatSession

import os
import time
import asyncio
from jose import jwt, JWTError

router = APIRouter(prefix="/api/chat", tags=["chat"], route_class=LoggedRoute)


@router.get("/session/list")
def get_session_list(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        获取会话列表
    """
    chat_sessions = chat_repo.get_user_chats(db, current_user.id)
    response = []

    for chat_session in chat_sessions:
        _avatar = ""
        _name = ""
        if chat_session.is_group:
            _avatar = "/api/file/default_group_avatar"
            if chat_session.avatar:
                _avatar = f"/api/file/compressed/{chat_session.avatar}?max_size_ke=64"
            _name = chat_session.chat_name
        else:
            user_list = chat_repo.get_users_by_chat(db, chat_session.id)
            for user in user_list:
                if user.id != current_user.id:
                    _name = user.username
                    if user.avatar:
                        _avatar = f"/api/file/compressed/{user.avatar}?max_size_ke=64"
                    else:
                        _avatar = "/api/file/default_avatar"
                    break

        if _avatar == "":
            _avatar = "/api/file/default_avatar"
        if _name == "":
            _username = "未知会话"

        chat_user = chat_repo.get_chat_user_by_ids(db, chat_session.id, current_user.id)

        last_message = chat_repo.get_last_chat_message(db, chat_session.id)
        if not last_message:
            last_message = "快来和新朋友说说话吧！"
        else:
            # 处理消息内容（JSON 对象）
            message_type = last_message.get('type', 'text')
            message_content = last_message.get('content', '')
            message_reference = last_message.get('reference', None)

            # 如果有引用，添加引用标识
            if message_reference:
                reference_sender = message_reference.get('senderName', '用户')
                reference_type = message_reference.get('type', 'text')
                if reference_type == 'text':
                    reference_preview = message_reference.get('content', '')[:20]
                    last_message = f"[引用 {reference_sender}: {reference_preview}] {message_content}"
                elif reference_type == 'image':
                    last_message = f"[引用 {reference_sender}: [图片]] {message_content}"
                elif reference_type == 'video':
                    last_message = f"[引用 {reference_sender}: [视频]] {message_content}"
                elif reference_type == 'file':
                    last_message = f"[引用 {reference_sender}: [文件]] {message_content}"
                else:
                    last_message = f"[引用 {reference_sender}] {message_content}"
            else:
                # 没有引用，正常处理
                if message_type == 'text':
                    last_message = message_content
                elif message_type == 'image':
                    last_message = "[图片]"
                elif message_type == 'video':
                    last_message = "[视频]"
                elif message_type == 'file':
                    last_message = "[文件]"
                else:
                    last_message = message_content

        item = {
            "sessionId": chat_session.id,
            "avatar": _avatar,
            "name": _name,
            "lastMessage": last_message,
            "unreadCount": chat_user.unread_count,
            "isSetTop": chat_user.is_set_top,
            "isMute": chat_user.is_mute,
            "isGroup": chat_session.is_group,
        }

        response.append(item)

    return {
        "message": "success",
        "data": {
            "lists": response
        }
    }


@router.post("/request/create")
def request_chat(
        requests: chat_schema.RequestRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
        请求创建会话
    """
    target_id = requests.target_id

    # 检查请求是否存在
    if chat_repo.get_friend_request_by_ids(db, current_user.id, target_id):
        raise HTTPException(status_code=400, detail="已经发送过好友请求")

    # 检查对方是否发送过好友请求
    if chat_repo.get_friend_request_by_ids(db, target_id, current_user.id):
        raise HTTPException(status_code=400, detail="对方已经向你发送过好友请求")

    # 检查会话是否存在
    if chat_repo.check_are_friends(db, current_user.id, target_id):
        raise HTTPException(status_code=400, detail="你们已经是好友")

    chat_repo.create_friend_request(db, current_user.id, target_id)

    _avatar = '/api/file/default_avatar'
    if current_user.avatar:
        _avatar = f"/api/file/compressed/{current_user.avatar}?max_size_ke=64"

    notification_service.create_notification(
        db=db,
        user_id=target_id,
        title="新的好友请求",
        content=f"新的好友请求<br><jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 请求添加你为好友",
        priority=1
    )

    return {
        "message": "success"
    }


@router.post("/request/accept")
def accept_chat(
        requests: chat_schema.AcceptRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
        接受会话请求
    """
    target_id = requests.target_id

    if not chat_repo.get_friend_request_by_ids(db, target_id, current_user.id):
        raise HTTPException(status_code=400, detail="对方没有向你发送好友请求")

    chat_session = chat_repo.create_chat_session(db, False, "", current_user.id)
    chat_repo.add_user_to_chat(db, chat_session.id, current_user.id, False, False, True)
    chat_repo.add_user_to_chat(db, chat_session.id, target_id, False, False, True)
    chat_repo.delete_friend_request(db, target_id, current_user.id)

    # 发送通知
    notification_service.create_notification(
        db=db,
        user_id=target_id,
        title="好友请求已通过",
        content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 接受了你的好友请求<br>你们已经是好友了，开始聊天吧！",
        priority=1
    )

    return {
        "message": "success"
    }


@router.post("/request/reject")
def reject_chat(
        requests: chat_schema.RejectRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
        拒绝会话请求
    """
    target_id = requests.target_id

    if not chat_repo.get_friend_request_by_ids(db, target_id, current_user.id):
        raise HTTPException(status_code=400, detail="对方没有向你发送好友请求")

    chat_repo.delete_friend_request(db, target_id, current_user.id)

    # 发送通知
    notification_service.create_notification(
        db=db,
        user_id=target_id,
        title="好友请求已拒绝",
        content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 拒绝了你的好友请求",
        priority=0
    )

    return {
        "message": "success"
    }


@router.get("/request/list")
def get_friend_request_list(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
        获取好友请求列表
    """
    requests = chat_repo.get_friend_requests_by_receiver(db, current_user.id)
    response = []
    for request in requests:
        sender = user_repo.get_user_by_id(db, request.sender_id)

        avatar_url = "/api/file/default_avatar"
        if sender.avatar:
            avatar_url = f"/api/file/compressed/{sender.avatar}?max_size_ke=64"

        item = {
            "requesterId": request.sender_id,
            "avatar": avatar_url,
            "name": sender.username,
        }

        response.append(item)

    return {
        "message": "success",
        "data": {
            "requests": response
        }
    }


@router.put("/setting")
def update_chat_setting(
        request: chat_schema.UpdateChatSetting,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """
        更新会话设置
    """
    chat_id = request.chat_id
    is_mute = request.is_mute
    is_set_top = request.is_set_top

    if not chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id):
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    chat_repo.update_chat_user(db, chat_id, user_id=current_user.id, is_mute=is_mute, is_set_top=is_set_top)

    return {
        "message": "success"
    }


@router.delete("/session")
def delete_chat_session(
        request: chat_schema.DeleteChatSession,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """删除会话"""
    chat_id = request.chat_id

    if not chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id):
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)
    if chat_session.is_group:
        # 群聊：只有群主可以解散
        if current_user.id == chat_session.owner_id:
            # 获取所有成员
            users = chat_repo.get_users_by_chat(db, chat_id)

            # 删除会话
            chat_repo.delete_chat_session(db, chat_id)

            # 给所有成员发送解散通知
            for user in users:
                notification_service.create_notification(
                    db=db,
                    user_id=user.id,
                    title="群聊已解散",
                    content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 解散了群聊「{chat_session.chat_name or '该群聊'}」",
                    priority=1
                )
        else:
            raise HTTPException(status_code=400, detail="您没有权限删除该会话")
    else:
        # 私聊：删除会话后，通知被删除的好友
        users = chat_repo.get_users_by_chat(db, chat_id)
        deleted_user_id = None

        for user in users:
            if user.id != current_user.id:
                deleted_user_id = user.id
                break

        # 删除会话
        chat_repo.delete_chat_session(db, chat_id)

        # 给被删除的好友发送通知
        if deleted_user_id:
            notification_service.create_notification(
                db=db,
                user_id=deleted_user_id,
                title="有人和你解除了好友关系",
                content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 删除了你们的好友关系",
                priority=1
            )

    return {
        "message": "success"
    }


@router.post("/message")
def send_message(
        request: chat_schema.SendMessage,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """发送消息"""
    chat_id = request.chat_id
    content_data = request.content  # 前端直接发送完整的 content 对象

    # 验证消息长度
    message_content = content_data.get("content", "")
    if len(message_content) > 500:
        raise HTTPException(status_code=400, detail="消息长度不能超过500个字符")

    # 验证用户是否为会话成员
    if not chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id):
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    # 获取发送者头像URL（压缩版本）
    avatar_url = "/api/file/default_avatar"
    if current_user.avatar:
        avatar_url = f"/api/file/compressed/{current_user.avatar}?max_size_ke=64"

    # 保存消息到数据库（content 已经是完整的对象）
    message = chat_repo.create_chat_message(
        db=db,
        chat_id=chat_id,
        sender_id=current_user.id,
        content=content_data
    )

    if message:
        # 增加其他用户的未读消息数
        users = chat_repo.get_users_by_chat(db, chat_id)
        for user in users:
            if user.id != current_user.id:
                chat_repo.increment_unread_count(db, chat_id, user.id)

        # 构造消息数据
        message_data = {
            "id": message.id,
            "chat_id": chat_id,
            "sender_id": current_user.id,
            "sender_username": current_user.username,
            "sender_avatar": avatar_url,
            "content": content_data,
            "created_at": message.created_at
        }

        # 通过 Socket.IO 广播消息
        async def broadcast_message():
            from app.cores.socketio_events import broadcast_chat_message
            await broadcast_chat_message(chat_id, message_data)

        # 运行异步广播任务
        try:
            import asyncio
            try:
                loop = asyncio.get_event_loop()
                loop.create_task(broadcast_message())
            except RuntimeError:
                asyncio.run(broadcast_message())
        except Exception as e:
            print(f"[HTTP发送消息] 广播消息失败: {e}")

        return {
            "message": "success",
            "data": {
                "message_id": message.id
            }
        }

    raise HTTPException(status_code=500, detail="发送消息失败")


@router.get("/message")
def get_messages(
        skip: int = 0,
        limit: int = 50,
        chat_id: int = Query(..., description="会话ID"),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取消息"""
    if not chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id):
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    messages = chat_repo.get_messages_by_chat(db, chat_id, skip, limit)

    response = []

    for message in messages:
        sender = user_repo.get_user_by_id(db, message.sender_id)

        avatar_url = "/api/file/default_avatar"
        if sender.avatar:
            avatar_url = f"/api/file/compressed/{sender.avatar}?max_size_ke=64"

        item = {
            "messageId": message.id,
            "type": message.content["type"],
            "content": message.content,
            "sendTime": message.created_at,
            "senderId": message.sender_id,
            "senderName": sender.username,
            "senderAvatar": avatar_url,
            "isSelf": message.sender_id == current_user.id,
        }

        response.append(item)

    chat_repo.update_chat_user(db, chat_id, current_user.id, unread_count=0)

    return {
        "message": "success",
        "data": {
            "messages": response
        }
    }


@router.delete("/message")
def delete_message(
        request: chat_schema.DeleteMessage,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """删除消息"""
    chat_id = request.chat_id
    message_id = request.message_id

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)
    chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id)

    if chat_session.is_group:
        if current_user.id != chat_session.owner_id and not chat_user.is_admin:
            raise HTTPException(status_code=400, detail="您没有权限删除该消息")
    else:
        message = chat_repo.get_chat_message_by_id(db, chat_id, message_id)
        if message.sender_id != current_user.id:
            raise HTTPException(status_code=400, detail="您没有权限删除该消息")

    chat_repo.delete_chat_message(db, chat_id, message_id)

    return {
        "message": "success"
    }


@router.post("/session/create_group")
def create_chat_session(
        request: chat_schema.CreateChatSession,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """创建会话"""

    usernames = request.usernames

    chat_session = chat_repo.create_chat_session(db, True, "新创建的群聊", current_user.id)

    chat_repo.add_user_to_chat(db, chat_session.id, current_user.id, False, False, True)

    added_users = []
    for username in usernames:
        user = user_repo.get_user_by_username(db, username)

        if not user:
            raise HTTPException(status_code=400, detail="用户不存在")

        chat_repo.add_user_to_chat(db, chat_session.id, user.id, False, False, False)
        added_users.append(user)

    # 给所有被拉入群聊的用户发送通知
    for user in added_users:
        notification_service.create_notification(
            db=db,
            user_id=user.id,
            title="加入群聊",
            content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 将你拉进了群聊「{chat_session.chat_name}」",
            priority=2
        )

    return {
        "message": "success"
    }


@router.get("/session/{chat_id}")
def get_session_info(
        chat_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取会话信息"""
    # 验证用户是否为会话成员
    chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id)
    if not chat_user:
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)
    if not chat_session:
        raise HTTPException(status_code=404, detail="会话不存在")

    # 构造头像和名称
    _avatar = ""
    _name = ""
    if chat_session.is_group:
        _avatar = "/api/file/default_group_avatar"
        if chat_session.avatar:
            _avatar = f"/api/file/compressed/{chat_session.avatar}?max_size_ke=64"
        _name = chat_session.chat_name
    else:
        user_list = chat_repo.get_users_by_chat(db, chat_id)
        for user in user_list:
            if user.id != current_user.id:
                _name = user.username
                if user.avatar:
                    _avatar = f"/api/file/compressed/{user.avatar}?max_size_ke=64"
                else:
                    _avatar = "/api/file/default_avatar"
                break

    if _avatar == "":
        _avatar = "/api/file/default_avatar"
    if _name == "":
        _name = "未知会话"

    return {
        "message": "success",
        "data": {
            "sessionId": chat_session.id,
            "avatar": _avatar,
            "name": _name,
            "isSetTop": chat_user.is_pinned,
            "isMuted": chat_user.is_muted,
            "isGroup": chat_session.is_group
        }
    }


@router.get("/session/{chat_id}/members")
def get_chat_members(
        chat_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """获取会话成员"""

    if not chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id):
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)
    chat_members = chat_repo.get_chat_members(db, chat_id)

    response = []

    for member in chat_members:
        user = user_repo.get_user_by_id(db, member.id)
        avatar_url = "/api/file/default_avatar"
        if user.avatar:
            avatar_url = f"/api/file/compressed/{user.avatar}?max_size_ke=64"

        chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, member.id)

        item = {
            "user_id": member.id,
            "username": member.username,
            "avatar": avatar_url,
            "is_admin": chat_user.is_admin,
            "is_owner": member.id == chat_session.owner_id
        }

        response.append(item)

    return {
        "message": "success",
        "data": {
            "members": response
        }
    }


@router.put("/session/{chat_id}/set_role")
def set_member_role(
        request: chat_schema.SetMemberRole,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """设置成员角色（设为/取消管理员）"""

    chat_id = request.chat_id
    target_user_id = request.user_id
    is_admin = request.is_admin

    # 验证当前用户是否在群聊中
    current_chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id)
    if not current_chat_user:
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    # 验证目标用户是否在群聊中
    target_chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, target_user_id)
    if not target_chat_user:
        raise HTTPException(status_code=400, detail="目标用户不在该会话中")

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)

    # 只有群主可以取消管理员（将管理员设为普通成员）
    if is_admin == False and current_user.id != chat_session.owner_id:
        raise HTTPException(status_code=403, detail="只有群主可以取消管理员")

    # 管理员和群主可以设为管理员（将普通成员设为管理员）
    if is_admin == True and not current_chat_user.is_admin and current_user.id != chat_session.owner_id:
        raise HTTPException(status_code=403, detail="只有管理员和群主可以设为管理员")

    # 不能取消群主的管理员身份
    if target_user_id == chat_session.owner_id:
        raise HTTPException(status_code=400, detail="不能取消群主的管理员身份")

    # 更新成员角色
    chat_repo.update_chat_user(db, chat_id, target_user_id, is_admin=is_admin)

    return {
        "message": "success"
    }


@router.delete("/session/{chat_id}/kick")
def kick_member(
        request: chat_schema.KickMember,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """踢出成员"""

    chat_id = request.chat_id
    target_user_id = request.user_id

    # 验证当前用户是否在群聊中
    current_chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id)
    if not current_chat_user:
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    # 验证目标用户是否在群聊中
    target_chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, target_user_id)
    if not target_chat_user:
        raise HTTPException(status_code=400, detail="目标用户不在该会话中")

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)

    # 只有管理员和群主可以踢出成员
    if not current_chat_user.is_admin and current_user.id != chat_session.owner_id:
        raise HTTPException(status_code=403, detail="只有管理员和群主可以踢出成员")

    # 不能踢出群主
    if target_user_id == chat_session.owner_id:
        raise HTTPException(status_code=400, detail="不能踢出群主")

    # 不能踢出自己
    if target_user_id == current_user.id:
        raise HTTPException(status_code=400, detail="不能踢出自己")

    # 移除成员
    chat_repo.remove_user_from_chat(db, chat_id, target_user_id)

    # 发送系统消息到群聊
    target_user = user_repo.get_user_by_id(db, target_user_id)
    if target_user:
        message_content = {
            "type": "system",
            "content": f"{current_user.username} 将 {target_user.username} 移出了群聊"
        }
        try:
            chat_repo.create_chat_message(db, chat_id, current_user.id, message_content)
        except Exception as e:
            # 系统消息创建失败不影响踢出功能
            print(f"创建系统消息失败: {e}")

    return {
        "message": "success"
    }


@router.put("/session/{chat_id}")
def update_chat_name(
        request: chat_schema.UpdateChatName,
        chat_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """更新群聊名称"""

    # 验证当前用户是否在群聊中
    current_chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id)
    if not current_chat_user:
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)

    # 只有群主可以修改群聊名称
    if current_user.id != chat_session.owner_id:
        raise HTTPException(status_code=403, detail="只有群主可以修改群聊名称")

    # 验证群聊名称
    chat_name = request.chat_name.strip()
    if not chat_name:
        raise HTTPException(status_code=400, detail="群聊名称不能为空")
    if len(chat_name) > 20:
        raise HTTPException(status_code=400, detail="群聊名称不能超过20个字符")

    # 更新群聊名称
    chat_repo.update_chat_session(db, chat_id, chat_name=chat_name)

    return {
        "message": "success"
    }


@router.post("/session/{chat_id}/invite")
def invite_member(
        request: chat_schema.InviteMember,
        chat_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    """邀请成员加入群聊"""

    usernames = request.usernames

    # 验证当前用户是否在群聊中
    current_chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, current_user.id)
    if not current_chat_user:
        raise HTTPException(status_code=400, detail="您没有加入该会话")

    chat_session = chat_repo.get_chat_session_by_id(db, chat_id)

    # 验证是否是群聊
    if not chat_session.is_group:
        raise HTTPException(status_code=400, detail="只有群聊可以邀请成员")

    invited_users = []
    for username in usernames:
        user = user_repo.get_user_by_username(db, username)
        if not user:
            raise HTTPException(status_code=400, detail=f"用户 {username} 不存在")

        # 检查用户是否已经在群聊中
        existing_chat_user = chat_repo.get_chat_user_by_ids(db, chat_id, user.id)
        if existing_chat_user:
            continue

        # 添加用户到群聊
        chat_repo.add_user_to_chat(db, chat_id, user.id, False, False, False)
        invited_users.append(user)

    # 给所有被邀请的用户发送通知
    for user in invited_users:
        notification_service.create_notification(
            db=db,
            user_id=user.id,
            title="加入群聊",
            content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 将你拉进了群聊「{chat_session.chat_name}」",
            priority=2
        )

    # 发送系统消息到群聊
    if invited_users:
        invited_names = [user.username for user in invited_users]
        invited_names_str = "、".join(invited_names)
        message_content = {
            "type": "system",
            "content": f"{current_user.username} 邀请 {invited_names_str} 加入群聊"
        }
        try:
            chat_repo.create_chat_message(db, chat_id, current_user.id, message_content)
        except Exception as e:
            # 系统消息创建失败不影响邀请功能
            print(f"创建系统消息失败: {e}")

    return {
        "message": "success",
        "invited_count": len(invited_users)
    }
