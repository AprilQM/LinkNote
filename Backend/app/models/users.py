from app.database import Base
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, event, ForeignKey
from app.cores.snowflake import generate_user_id
import time


class User(Base):
    __tablename__ = "users"

    id = Column(
        BigInteger,
        primary_key=True,
        default=generate_user_id,
        index=True,
        autoincrement=False
    )
    username = Column(String(50), unique=True, index=True, nullable=False)
    register_type = Column(String(64))  # smart_school, email
    register_value = Column(String(100), unique=True, index=True)
    password_hash = Column(String(128), nullable=False)
    last_check_in = Column(BigInteger, default=0)
    experience = Column(Integer, default=0)
    slogan = Column(String(100), default="这个人很懒，什么都没留下~")
    avatar = Column(String(50), ForeignKey("files.web_id", ondelete="CASCADE"))
    background = Column(String(50), ForeignKey("files.web_id", ondelete="CASCADE"))
    login_at = Column(BigInteger, default=0)
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)
    updated_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)


@event.listens_for(User, 'before_update')
def set_updated_at(mapper, connection, target):
    target.updated_at = int(time.time())