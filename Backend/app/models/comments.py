from app.database import Base
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey, Text
from app.cores.snowflake import generate_comment_id
import time


class Comment(Base):
    __tablename__ = "comments"

    id = Column(
        BigInteger,
        primary_key=True,
        default=generate_comment_id,
        index=True,
        autoincrement=False
    )
    content = Column(Text, nullable=False, default="")
    post_id = Column(BigInteger, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    sender_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    parent_id = Column(BigInteger, ForeignKey("comments.id", ondelete="CASCADE"), default=None, nullable=True)
    target_id = Column(BigInteger, ForeignKey("comments.id", ondelete="CASCADE"), default=None, nullable=True)
    create_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)
