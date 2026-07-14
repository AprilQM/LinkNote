from app.database import Base
from sqlalchemy import Column, BigInteger, Boolean, Integer, ForeignKey
import time


class Settings(Base):
    __tablename__ = "settings"

    id = Column(BigInteger, primary_key=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    matter_show = Column(Boolean, default=True, nullable=False)
    matter_duration = Column(Integer, default=0, nullable=False)
    usual_show = Column(Boolean, default=True, nullable=False)
    usual_duration = Column(Integer, default=10, nullable=False)
    ignore_show = Column(Boolean, default=True, nullable=False)
    ignore_duration = Column(Integer, default=5, nullable=False)
    created_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)
    updated_at = Column(BigInteger, default=lambda: int(time.time()), nullable=False)