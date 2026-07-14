from app.database import Base
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey, Text, Index
from app.cores.snowflake import generate_notification_id
import time


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(
        BigInteger,
        primary_key=True,
        default=generate_notification_id,
        index=True,
        autoincrement=False
    )
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)  # 存储详细信息，如 {post_id: 123, from_user_id: 456}
    priority = Column(Integer, default=1, nullable=False)  # 0: 可忽略, 1: 正常, 2: 紧急
    is_read = Column(Boolean, default=False, index=True)
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False, index=True)