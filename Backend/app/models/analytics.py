from sqlalchemy import Column, BigInteger, String, Integer, Text
from app.database import Base


class VisitLog(Base):
    __tablename__ = "visit_logs"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    path = Column(String(500), nullable=False, comment="访问路径")
    ip = Column(String(50), nullable=False, comment="访客IP")
    user_agent = Column(String(500), nullable=True, comment="User-Agent")
    visitor_id = Column(String(64), nullable=True, comment="访客标识Hash")
    referer = Column(String(500), nullable=True, comment="来源URL")
    duration = Column(Integer, default=0, comment="停留时长秒")
    created_at = Column(Integer, nullable=False, comment="访问时间戳")
