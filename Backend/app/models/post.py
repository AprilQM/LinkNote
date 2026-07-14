from app.database import Base
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey, UniqueConstraint, JSON
from app.cores.snowflake import generate_post_id
import time


class Post(Base):
    __tablename__ = "posts"

    id = Column(
        BigInteger,
        primary_key=True,
        default=generate_post_id,
        index=True,
        autoincrement=False
    )
    author_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content = Column(JSON, nullable=False)
    status = Column(Integer, default=0)  # 0: 待审核  1: 审核未通过  2: 下架  3: 审核通过
    is_set_top = Column(Boolean, default=False, index=True)
    create_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False, index=True)


class PostUser(Base):
    __tablename__ = "post_users"

    id = Column(BigInteger, primary_key=True)
    post_id = Column(BigInteger, ForeignKey("posts.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    relation_type = Column(Integer, default=0)  # 0: 查看过 1: 点赞过 2: 点踩过 3: 评论过

