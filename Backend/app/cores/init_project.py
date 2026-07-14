from sqlalchemy.orm import Session
from app.models.groups import Group, GroupUser
from app.models.users import User

from app.cores.security import hash_password

import os
import base64

# ==========================组群初始化============================


def ensure_system_user(db: Session) -> int:
    """确保存在一个系统用户（如超级管理员），返回其 ID"""
    # noinspection PyTypeChecker
    system_user = db.query(User).filter(User.username == "system").first()  # type: ignore
    if not system_user:
        system_user = User(
            username="system",
            password_hash=hash_password(base64.b64encode(os.getenv("SYSTEM_USER_PASSWORD").encode("utf-8")).decode("utf-8"))
        )
        db.add(system_user)
        db.flush()
    return system_user.id


def ensure_system_groups(db: Session):
    """创建 default 和 admin 群组，使用系统用户作为 owner"""
    owner_id = ensure_system_user(db)

    # 创建 default 群
    # noinspection PyTypeChecker
    if not db.query(Group).filter(Group.slug == "default").first():
        default_group = Group(
            owner_id=owner_id,
            name="default",
            slug="default",
            description="所有新用户自动加入的默认群组"
        )
        db.add(default_group)
        db.flush()
        db.add(GroupUser(group_id=default_group.id, user_id=owner_id, user_power=10))

    # 创建 ban 组
    # noinspection PyTypeChecker
    if not db.query(Group).filter(Group.slug == "ban").first():
        default_group = Group(
            owner_id=owner_id,
            name="ban",
            slug="ban",
            description="封禁用户的组"
        )
        db.add(default_group)
        db.flush()

    # 创建 admin 群
    # noinspection PyTypeChecker
    if not db.query(Group).filter(Group.slug == "admin").first():
        admin_group = Group(
            owner_id=owner_id,
            name="admin",
            slug="admin",
            description="系统管理员专用群组"
        )
        db.add(admin_group)
        db.flush()
        db.add(GroupUser(group_id=admin_group.id, user_id=owner_id, user_power=10))

    db.commit()

# ==========================文件目录初始化============================


def ensure_file_storage_path():
    file_storage_path = os.getenv("FILE_STORAGE_PATH", "./files/")
    if not os.path.exists(file_storage_path):
        os.makedirs(file_storage_path)

    log_path = os.getenv("LOG_PATH", "./logs/")
    if not os.path.exists(log_path):
        os.makedirs(log_path)




