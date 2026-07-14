from app.database import Base
from sqlalchemy import Column, Integer, String, BigInteger, Boolean, ForeignKey


class File(Base):
    __tablename__ = "files"

    id = Column(
        BigInteger,
        primary_key=True,
        nullable=False,
        index=True,
        autoincrement=False
    )

    web_id = Column(String(50), nullable=False, unique=True)
    sender_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    file_hash = Column(String(255), nullable=False)
    file_name = Column(String(255), nullable=False)


class FilePart(Base):
    __tablename__ = "file_parts"

    id = Column(BigInteger, primary_key=True)
    file_id = Column(BigInteger, ForeignKey("files.id", ondelete="CASCADE"), nullable=False)
    part_index = Column(Integer, nullable=False)
    folder = Column(String(36), nullable=False)  # uuid
    file_key = Column(String(36), nullable=False)   # uuid



