from app.database import Base
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey, PrimaryKeyConstraint
from app.cores.snowflake import generate_tag_id
import time


class Tag(Base):
    __tablename__ = "tags"

    id = Column(
        BigInteger,
        primary_key=True,
        default=generate_tag_id,
        index=True,
        autoincrement=False,
        nullable=False
    )
    tag_name = Column(String(50), unique=True, index=True, nullable=False)
    tag_color = Column(String(50), nullable=False)
    description = Column(String(255))
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)


class TagsUser(Base):
    __tablename__ = "tag_users"

    tag_id = Column(BigInteger, ForeignKey("tags.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)

    __table_args__ = (
        PrimaryKeyConstraint('user_id', 'tag_id'),
    )
