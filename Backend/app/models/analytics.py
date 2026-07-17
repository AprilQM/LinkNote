from sqlalchemy import Column, BigInteger, String, Integer, Text
from app.database import Base


class VisitLog(Base):
    __tablename__ = 'visit_logs'

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    path = Column(String(500), nullable=False)
    ip = Column(String(50), nullable=False)
    user_agent = Column(String(500), nullable=True)
    visitor_id = Column(String(64), nullable=True)
    referer = Column(String(500), nullable=True)
    duration = Column(Integer, default=0)
    user_id = Column(BigInteger, nullable=True)
    created_at = Column(Integer, nullable=False)
