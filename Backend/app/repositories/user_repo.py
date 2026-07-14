import os
import time
import base64

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from typing import Optional, Any

from app.models.users import User
from app.cores.security import hash_password

from app.repositories import group_repo, settings_repo


def create_user(db: Session, username: str, register_type: str, register_value: str, password: str) -> User:
    if not username or not register_value or not password:
        raise ValueError("用户名、注册值和密码不能为空")
    if len(password) < 6:
        raise ValueError("密码长度不能小于 6")
    if len(username) > 50:
        raise ValueError("用户名长度不能大于 50")

    # 检查唯一性：使用同一个 db 会话
    if get_user_by_username(db, username) is not None:
        raise ValueError("用户名已存在")
    if get_user_by_register(db, register_type, register_value) is not None:
        raise ValueError("该值已存在")

    password_hash = hash_password(password)
    user = User(
        username=username,
        register_type=register_type,
        register_value=register_value,
        password_hash=password_hash,
        last_check_in=0,
        experience=0,
        login_at=time.time()
    )

    db.add(user)
    try:
        db.flush()
        # 加入default组
        default_group = group_repo.get_group_by_slug(db, "default")
        group_repo.add_user_to_group(db, default_group.id, user.id, 0)

        # 创建用户的通知设置
        settings_repo.create_notification_settings(db, user.id)

        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        # 并发情况下可能漏检，再查一次
        if get_user_by_username(db, username):
            raise ValueError("用户名已存在")
        if get_user_by_register(db, register_type, register_value):
            raise ValueError("账户已存在")
        raise

    return user


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()  # type: ignore


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()  # type: ignore


def get_user_by_register(db: Session, register_type: str, register_value: str) -> Optional[User]:
    return db.query(User).filter(
        User.register_type == register_type,  # type: ignore
        User.register_value == register_value,  # type: ignore
    ).first()  # type: ignore


def list_users(db: Session, page: int = 1, size: int = 20) -> list[User]:
    return db.query(User).offset((page - 1) * size).limit(size).all()  # type: ignore


USER_UPDATE_FIELDS = {"username", "register_type", "register_value", "last_check_in", "experience", "login_at", "avatar", "background", "slogan"}


def update_user(db: Session, user_id: int, **kwargs: Any) -> Optional[User]:
    update_data = {}
    new_password = None

    for key, value in kwargs.items():
        if key == "password" and value is not None:
            if len(value) < 6:
                raise ValueError("密码长度不能小于 6")
            new_password = value
        elif key in USER_UPDATE_FIELDS:
            update_data[key] = value

    if not update_data and not new_password:
        return get_user_by_id(db, user_id)

    user = get_user_by_id(db, user_id)
    if not user:
        return None

    for key, value in update_data.items():
        setattr(user, key, value)

    if new_password:
        user.password_hash = hash_password(new_password)

    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError as e:
        db.rollback()
        msg = str(e.orig)
        if "username" in msg:
            raise ValueError("用户名已被占用")
        else:
            raise


def delete_user(db: Session, user_id: int) -> bool:
    user = get_user_by_id(db, user_id)
    if not user:
        return False
    db.delete(user)
    db.commit()
    return True


def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    return db.query(User).offset(skip).limit(limit).all()  # type: ignore


def add_experience(db: Session, user_id: int, experience_amount: int) -> bool:
    user = get_user_by_id(db, user_id)
    if not user:
        return False
    if user.last_check_in + int(os.getenv("CHECK_IN_INTERVAL", 86400)) > time.time():
        return False
    user.last_check_in = time.time()
    user.experience += experience_amount
    db.commit()
    db.refresh(user)
    return True


def search_users_by_keyword(db: Session, keyword: str, skip: int = 0, limit: int = 20) -> list[User]:
    """根据关键词搜索用户"""
    if not keyword or not keyword.strip():
        return []

    keyword = keyword.strip()

    # 使用模糊匹配搜索用户名
    users = db.query(User).filter(
        User.username.ilike(f"%{keyword}%")  # type: ignore
    ).offset(skip).limit(limit).all()

    return users

def is_system(db: Session, user_id: int):
    first_user = db.query(User).order_by(User.created_at.asc()).first()  # type: ignore
    return first_user is not None and first_user.id == user_id



