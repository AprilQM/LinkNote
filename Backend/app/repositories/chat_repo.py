from sqlalchemy.orm import Session
from sqlalchemy.orm.attributes import flag_modified
from sqlalchemy.exc import IntegrityError
from typing import Optional, Any, List

from app.models.chats import ChatSession, ChatUser, ChatFriendRequest, ChatMessage0, ChatMessage1, ChatMessage2, \
    ChatMessage3, ChatMessage4, ChatMessage5, ChatMessage6, ChatMessage7, ChatMessage8, ChatMessage9
from app.models.users import User

from app.repositories import user_repo

import json


def get_chat_table_index(entity_id: str | int, num_tables: int = 10) -> int:
    """
    根据实体群组ID确定聊天表后缀（0 ~ num_tables-1）
    """
    data = str(entity_id).encode('utf-8')
    h = 2166136261
    for byte in data:
        h ^= byte
        h *= 16777619
        h &= 0xFFFFFFFF
    return h % num_tables


def get_chat_message_table(
        entity_id: str | int) -> type[
            ChatMessage0 |
            ChatMessage1 |
            ChatMessage2 |
            ChatMessage3 |
            ChatMessage4 |
            ChatMessage5 |
            ChatMessage6 |
            ChatMessage7 |
            ChatMessage8 |
            ChatMessage9]:
    """
    根据实体群组ID确定聊天表
    """
    index = get_chat_table_index(entity_id)
    return globals()[f"ChatMessage{index}"]


# =================================== 聊天会话  ==========================================
def create_chat_session(db: Session, is_group: bool, chat_name: str, owner_id: int = None) -> ChatSession:
    """每个聊天会话都有一个 owner 如果为私聊 owner 就是点击同意好友申请的那个"""
    if not owner_id:
        raise ValueError("owner_id 不能为空")

    chat_session = ChatSession(
        is_group=is_group,
        chat_name=chat_name,
        owner_id=owner_id
    )

    db.add(chat_session)
    try:
        db.commit()
        db.refresh(chat_session)

    except IntegrityError:
        db.rollback()
        raise

    return chat_session


def get_chat_session_by_id(db: Session, chat_id: int) -> Optional[ChatSession]:
    return db.query(ChatSession).filter(ChatSession.id == chat_id).first()  # type: ignore


CHAT_SESSION_UPDATE_FIELDS = {"is_group", "owner_id", "chat_name", "avatar"}


def update_chat_session(db: Session, chat_id: int, **kwargs: Any):
    update_data = {
        key: value for key, value in kwargs.items()
        if key in CHAT_SESSION_UPDATE_FIELDS and value is not None
    }
    if not update_data:
        return get_chat_session_by_id(db, chat_id)

    chat_session = get_chat_session_by_id(db, chat_id)
    if not chat_session:
        return None

    for key, value in update_data.items():
        setattr(chat_session, key, value)

    db.commit()
    db.refresh(chat_session)

    return chat_session


def delete_chat_session(db: Session, chat_id: int) -> bool:
    chat_session = get_chat_session_by_id(db, chat_id)
    if not chat_session:
        return False
    db.delete(chat_session)
    db.commit()
    return True


def get_all_chat_sessions(db: Session, skip: int = 0, limit: int = 50) -> List[ChatSession]:
    return db.query(ChatSession).offset(skip).limit(limit).all()  # type: ignore


def get_chat_sessions_by_owner(db: Session, owner_id: int) -> List[ChatSession]:
    return db.query(ChatSession).filter(ChatSession.owner_id == owner_id).all()  # type: ignore


# =================================== 聊天成员  ==========================================

def add_user_to_chat(db: Session, chat_id: int, user_id: int, is_mute: bool = False, is_set_top: bool = False, is_admin: bool = False) -> Optional[ChatUser]:
    chat_session = get_chat_session_by_id(db, chat_id)
    if not chat_session:
        return None

    chat_user = ChatUser(
        chat_id=chat_id,
        user_id=user_id,
        is_mute=is_mute,
        is_set_top=is_set_top,
        is_admin=is_admin
    )

    db.add(chat_user)
    try:
        db.commit()
        db.refresh(chat_user)
        return chat_user
    except IntegrityError:
        db.rollback()
        return chat_user


def remove_user_from_chat(db: Session, chat_id: int, user_id: int) -> bool:
    chat_user = db.query(ChatUser).filter(ChatUser.chat_id == chat_id, ChatUser.user_id == user_id).first()  # type: ignore
    if not chat_user:
        return True

    try:
        db.delete(chat_user)
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        return False


def get_chat_members(db: Session, chat_id: int) -> List[User]:
    response: List[User] = []
    for chat_user in db.query(ChatUser).filter(ChatUser.chat_id == chat_id).all():  # type: ignore
        user = user_repo.get_user_by_id(db, chat_user.user_id)
        if user:
            response.append(user)

    return response


def get_user_chats(db: Session, user_id: int) -> List[ChatSession]:
    response: List[ChatSession] = []
    for chat_user in db.query(ChatUser).filter(ChatUser.user_id == user_id).all():  # type: ignore
        chat_session = get_chat_session_by_id(db, chat_user.chat_id)
        if chat_session:
            response.append(chat_session)

    return response


def get_users_by_chat(db: Session, chat_id: int) -> List[User]:
    response: List[User] = []
    for chat_user in db.query(ChatUser).filter(ChatUser.chat_id == chat_id).all():  # type: ignore
        user = user_repo.get_user_by_id(db, chat_user.user_id)
        if user:
            response.append(user)

    return response


def get_chat_user_by_ids(db: Session, chat_id: int, user_id: int) -> Optional[ChatUser]:
    return db.query(ChatUser).filter(ChatUser.chat_id == chat_id, ChatUser.user_id == user_id).first()  # type: ignore


CHAT_USER_UPDATE_FIELDS = {"is_mute", "is_admin", "is_set_top", "unread_count"}


def update_chat_user(db: Session, chat_id: int, user_id: int, **kwargs: Any) -> Optional[ChatUser]:
    update_data = {
        key: value for key, value in kwargs.items()
        if key in CHAT_USER_UPDATE_FIELDS and value is not None
    }
    if not update_data:
        return get_chat_user_by_ids(db, chat_id, user_id)
    chat_user = get_chat_user_by_ids(db, chat_id, user_id)
    if not chat_user:
        return None
    for key, value in update_data.items():
        setattr(chat_user, key, value)

    try:
        db.commit()
        db.refresh(chat_user)
        return chat_user
    except IntegrityError:
        db.rollback()
        return chat_user


# ===================================== 聊天消息  ==========================================

def create_chat_message(db: Session, chat_id: int, sender_id: int, content: dict) -> Optional[
        ChatMessage0 |
        ChatMessage1 |
        ChatMessage2 |
        ChatMessage3 |
        ChatMessage4 |
        ChatMessage5 |
        ChatMessage6 |
        ChatMessage7 |
        ChatMessage8 |
        ChatMessage9]:
    """
    根据实体群组ID确定
    content: dict, 包含 type 和 content 字段
    """
    import json
    
    chat_message_table = get_chat_message_table(chat_id)
    chat_message = chat_message_table(
        chat_id=chat_id,
        sender_id=sender_id,
        content=content
    )

    db.add(chat_message)
    try:
        db.commit()
        db.refresh(chat_message)
        return chat_message
    except IntegrityError:
        db.rollback()
        return chat_message


def get_chat_message_by_id(db: Session, chat_id: int, message_id: int) -> Optional[
        ChatMessage0 |
        ChatMessage1 |
        ChatMessage2 |
        ChatMessage3 |
        ChatMessage4 |
        ChatMessage5 |
        ChatMessage6 |
        ChatMessage7 |
        ChatMessage8 |
        ChatMessage9]:
    """
    根据实体群组ID确定
    """
    chat_message_table = get_chat_message_table(chat_id)
    return db.query(chat_message_table).filter(
        chat_message_table.id == message_id
    ).first()  # type: ignore


def delete_chat_message(db: Session, chat_id: int, message_id: int):
    chat_message = get_chat_message_by_id(db, chat_id, message_id)
    if not chat_message:
        return False
    
    # 修改消息类型为deleted，而不是删除记录
    content = chat_message.content
    
    content['type'] = 'deleted'
    chat_message.content = content
    
    # 标记content字段已修改，确保SQLAlchemy能检测到变化
    flag_modified(chat_message, 'content')
    
    db.commit()
    return True


def get_messages_by_chat(db: Session, chat_id: int, skip: int = 0, limit: int = 50) -> List[
        ChatMessage0 |
        ChatMessage1 |
        ChatMessage2 |
        ChatMessage3 |
        ChatMessage4 |
        ChatMessage5 |
        ChatMessage6 |
        ChatMessage7 |
        ChatMessage8 |
        ChatMessage9]:

    chat_message_table = get_chat_message_table(chat_id)
    return db.query(chat_message_table).filter(
        chat_message_table.chat_id == chat_id
    ).order_by(chat_message_table.created_at.desc()).offset(skip).limit(limit).all()


def get_messages_by_sender(db: Session, sender_id: int, skip: int = 0, limit: int = 50) -> List[
        ChatMessage0 |
        ChatMessage1 |
        ChatMessage2 |
        ChatMessage3 |
        ChatMessage4 |
        ChatMessage5 |
        ChatMessage6 |
        ChatMessage7 |
        ChatMessage8 |
        ChatMessage9]:

    return db.query(ChatMessage0).filter(
        ChatMessage0.sender_id == sender_id
    ).offset(skip).limit(limit).all()


# ===================================== 好友请求  ==========================================

def get_friend_request_by_ids(db: Session, sender_id: int, receiver_id: int):
    return db.query(ChatFriendRequest).filter(
        ChatFriendRequest.sender_id == sender_id,  # type: ignore
        ChatFriendRequest.receiver_id == receiver_id  # type: ignore
    ).first()


def create_friend_request(db: Session, sender_id: int, receiver_id: int) -> Optional[ChatFriendRequest]:
    if get_friend_request_by_ids(db, sender_id, receiver_id) or get_friend_request_by_ids(db, receiver_id, sender_id):
        return None

    friend_request = ChatFriendRequest(
        sender_id=sender_id,
        receiver_id=receiver_id
    )

    db.add(friend_request)
    try:
        db.commit()
        db.refresh(friend_request)
        return friend_request
    except IntegrityError:
        db.rollback()
        return friend_request


def delete_friend_request(db: Session, sender_id: int, receiver_id: int):
    friend_request = get_friend_request_by_ids(db, sender_id, receiver_id)
    if not friend_request:
        return False
    db.delete(friend_request)
    db.commit()
    return True


def get_friend_requests_by_receiver(db: Session, receiver_id: int) -> List[ChatFriendRequest]:
    return db.query(ChatFriendRequest).filter(
        ChatFriendRequest.receiver_id == receiver_id  # type: ignore
    ).all()


def check_are_friends(db: Session, user_id_1: int, user_id_2: int) -> bool:
    """
    检测两个用户是否是好友。
    判断标准：存在一个且只有一个只有这两个用户的非群组聊天会话（is_group=False）
    
    Args:
        db: 数据库会话
        user_id_1: 第一个用户的ID
        user_id_2: 第二个用户的ID
    
    Returns:
        bool: 如果是好友返回True，否则返回False
    """
    from sqlalchemy import and_
    
    # 查找这两个用户共同参与的聊天会话
    user1_chats = db.query(ChatUser.chat_id).filter(ChatUser.user_id == user_id_1).all()  # type: ignore
    user2_chats = db.query(ChatUser.chat_id).filter(ChatUser.user_id == user_id_2).all()  # type: ignore
    
    # 提取chat_id列表
    user1_chat_ids = {chat.chat_id for chat in user1_chats}
    user2_chat_ids = {chat.chat_id for chat in user2_chats}
    
    # 找到共同参与的聊天会话
    common_chat_ids = user1_chat_ids & user2_chat_ids
    
    if not common_chat_ids:
        return False
    
    # 检查这些共同参与的聊天会话中是否有满足条件的（非群组且只有这两个用户）
    for chat_id in common_chat_ids:
        chat_session = get_chat_session_by_id(db, chat_id)
        
        # 必须是非群组聊天
        if not chat_session or chat_session.is_group:
            continue
        
        # 检查该聊天会话是否只有这两个用户
        chat_users = db.query(ChatUser).filter(ChatUser.chat_id == chat_id).all()
        
        if len(chat_users) == 2:
            user_ids_in_chat = {user.user_id for user in chat_users}
            if user_ids_in_chat == {user_id_1, user_id_2}:
                return True
    
    return False


def get_last_chat_message(db: Session, chat_id: int) -> str:
    """
    获取最后一条消息
    """
    chat_message = get_messages_by_chat(db, chat_id, limit=1)
    return chat_message[-1].content if chat_message else ""


def increment_unread_count(db: Session, chat_id: int, user_id: int) -> bool:
    """增加用户的未读消息数"""
    chat_user = get_chat_user_by_ids(db, chat_id, user_id)
    if not chat_user:
        return False

    try:
        chat_user.unread_count += 1
        db.commit()
        return True
    except IntegrityError:
        db.rollback()
        return False


def get_all_unread_count(db: Session, user_id: int) -> int:
    """获取所有未读消息数"""
    chat_users = db.query(ChatUser).filter(ChatUser.user_id == user_id).all()  # type: ignore
    return sum(chat_user.unread_count for chat_user in chat_users)