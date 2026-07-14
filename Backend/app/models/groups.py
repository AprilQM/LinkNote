from app.database import Base
from sqlalchemy import Column, BigInteger, Integer, ForeignKey, PrimaryKeyConstraint, String
from app.cores.snowflake import generate_group_id  # 用于 groups.id
import time


class Group(Base):
    __tablename__ = "groups"

    id = Column(BigInteger, primary_key=True, default=generate_group_id)
    owner_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    slug = Column(String(50), unique=True, index=True)
    description = Column(String(255), default="")
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)


class GroupUser(Base):
    """群组成员关系表"""
    __tablename__ = "group_users"

    group_id = Column(
        BigInteger,
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    user_power = Column(Integer, default=0)  # 0: 普通成员, 1: 管理员
    joined_at = Column(
        BigInteger,
        default=lambda: int(time.time()),
        nullable=False
    )

    # 复合主键：确保一个用户不能重复加入同一个群组
    __table_args__ = (
        PrimaryKeyConstraint('group_id', 'user_id'),
    )
