from app.database import Base
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey, Text, Index, JSON
from app.cores.snowflake import generate_chat_id, generate_chat_message_id
import time


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(
        BigInteger,
        primary_key=True,
        default=generate_chat_id,
        index=True,
        autoincrement=False
    )
    is_group = Column(Boolean, default=False)
    chat_name = Column(String(255), nullable=True)
    avatar = Column(String(255), nullable=True)
    owner_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"))
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)


class ChatUser(Base):
    __tablename__ = "chat_users"

    id = Column(BigInteger, primary_key=True)
    chat_id = Column(BigInteger, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    is_mute = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    is_set_top = Column(Boolean, default=False)
    unread_count = Column(Integer, default=0)
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)


class ChatFriendRequest(Base):
    __tablename__ = "chat_friend_requests"

    id = Column(BigInteger, primary_key=True)
    sender_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    receiver_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)


# 模板工厂
def create_chat_message_class(table_suffix: str):
    class_name = f"ChatMessage{table_suffix}"
    table_name = f"chat_messages_{table_suffix}"

    cls_dict = {
        "__tablename__": table_name,
        "__module__": __name__,
        "id": Column(
            BigInteger,
            primary_key=True,
            index=True,
            autoincrement=False,
            default=generate_chat_message_id
        ),
        "chat_id": Column(BigInteger, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False),
        "content": Column(JSON, nullable=False, default=""),
        "sender_id": Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        "created_at": Column(BigInteger, default=lambda: int(time.time()), nullable=False),
        "is_delete": Column(Boolean, default=False)
    }

    # 使用 type 创建类，并设置 __qualname__
    cls = type(class_name, (Base,), cls_dict)
    cls.__qualname__ = f"{__name__}.{class_name}"  # 用于调试和 Alembic
    return cls


ChatMessage0 = create_chat_message_class("0")
ChatMessage1 = create_chat_message_class("1")
ChatMessage2 = create_chat_message_class("2")
ChatMessage3 = create_chat_message_class("3")
ChatMessage4 = create_chat_message_class("4")
ChatMessage5 = create_chat_message_class("5")
ChatMessage6 = create_chat_message_class("6")
ChatMessage7 = create_chat_message_class("7")
ChatMessage8 = create_chat_message_class("8")
ChatMessage9 = create_chat_message_class("9")