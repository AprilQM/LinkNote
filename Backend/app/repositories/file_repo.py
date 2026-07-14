from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, Any, List, Tuple
from app.cores.snowflake import generate_file_id
import re
import os
import uuid

from app.models.files import File, FilePart

# 文件存储根目录
file_storage_path = os.getenv("FILE_STORAGE_PATH", "./files/")

# 预编译 UUID 正则（标准 UUID4 格式）
UUID_PATTERN = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def create_file(
    db: Session,
    sender_id: int,
    file_hash: str,
    file_name: str,
    sections: List[Tuple[int, str, str]],
) -> File:
    if get_file_by_hash(db, file_hash):
        raise ValueError("文件已存在")
    file_id = generate_file_id()
    # 创建数据库记录
    file = File(
        id=file_id,
        web_id=str(uuid.uuid4()),
        file_hash=file_hash,
        sender_id=sender_id,
        file_name=file_name
    )
    db.add(file)
    for section in sections:
        part_index, uuid_str, folder_name = section

        if not UUID_PATTERN.match(uuid_str):
            raise ValueError(f"无效的文件UUID: {uuid_str}")
        if not UUID_PATTERN.match(folder_name):
            raise ValueError(f"无效的文件夹UUID: {folder_name}")

        file_part = FilePart(
            file_id=file_id,
            part_index=part_index,
            folder=folder_name,
            file_key=uuid_str
        )
        db.add(file_part)
    try:
        db.commit()
        db.refresh(file)
    except IntegrityError:
        db.rollback()
        raise
    return file


def get_file_by_id(db: Session, file_id: int) -> Optional[File]:
    return db.query(File).filter(File.id == file_id).first()  # type: ignore


FILE_UPDATE_FIELDS = {"sender_id", "file_name"}


def update_file(db: Session, file_id: int, **kwargs: Any) -> Optional[File]:
    update_data = {
        key: value for key, value in kwargs.items()
        if key in FILE_UPDATE_FIELDS and value is not None
    }

    if not update_data:
        return get_file_by_id(db, file_id)

    file = get_file_by_id(db, file_id)
    if not file:
        return None

    for key, value in update_data.items():
        setattr(file, key, value)

    db.commit()
    db.refresh(file)
    return file


def delete_file(db: Session, file_id: int) -> bool:
    file = get_file_by_id(db, file_id)
    if not file:
        return False

    db.delete(file)
    db.commit()
    return True


def get_files_by_sender(db: Session, sender_id: int) -> List[File]:
    return db.query(File).filter(File.sender_id == sender_id).all()  # type: ignore


def get_file_sections(db: Session, file_id: int):
    return db.query(FilePart).filter(FilePart.file_id == file_id).all()  # type: ignore


def get_file_by_web_id(db: Session, web_id: str) -> Optional[File]:
    return db.query(File).filter(File.web_id == web_id).first()  # type: ignore


def get_file_by_hash(db: Session, file_hash: str) -> Optional[File]:
    return db.query(File).filter(File.file_hash == file_hash).first()  # type: ignore

