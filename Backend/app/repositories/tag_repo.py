from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, Any, List

from app.models.tags import Tag, TagsUser

import re

# ======================= Tag CRUD =========================


def create_tag(db: Session, tag_name: str, tag_color: str, description: str) -> Tag:
    if not tag_name or not tag_color:
        raise ValueError("标签名称和标签颜色不能为空")

    tag_name = tag_name.strip()
    tag_color = tag_color.strip()
    if len(tag_name) > 50:
        raise ValueError("标签名称长度不能大于 50")

    if not re.match(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$", tag_color):
        raise ValueError("标签颜色格式错误")

    if description and len(description) > 255:
        raise ValueError("描述长度不能超过 255 个字符")

    tag = Tag(
        tag_name=tag_name,
        tag_color=tag_color,
        description=description
    )

    db.add(tag)
    db.commit()
    db.refresh(tag)

    return tag


def get_tag_by_id(db: Session, tag_id: int) -> Tag | None:
    return db.query(Tag).filter(Tag.id == tag_id).first()  # type: ignore


def get_tag_by_name(db: Session, tag_name: str) -> Tag | None:
    return db.query(Tag).filter(Tag.tag_name == tag_name).first()  # type: ignore


TAG_UPDATE_FIELDS = {"tag_name", "tag_color", "description"}


def update_tag(db: Session, tag_id: int, **kwargs: Any) -> Optional[Tag]:
    update_data = {}
    for key, value in kwargs.items():
        if value is None:
            continue  # 忽略 None 值（或根据需求处理）

        if key == "tag_color":
            if not re.match(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$", value):
                raise ValueError("标签颜色格式错误")
            update_data[key] = value.strip()

        elif key == "tag_name":
            value = value.strip()
            if len(value) > 50:
                raise ValueError("标签名称长度不能大于 50")
            update_data[key] = value

        elif key == "description":
            if len(value) > 255:
                raise ValueError("描述长度不能超过 255 个字符")
            update_data[key] = value

        elif key in TAG_UPDATE_FIELDS:
            # 理论上不会走到这里，因为上面已覆盖所有字段
            update_data[key] = value

    if not update_data:
        return get_tag_by_id(db, tag_id)

    # 检查重名（排除自身）
    new_name = update_data.get("tag_name")
    if new_name:
        existing = db.query(Tag).filter(
            Tag.tag_name == new_name,
            Tag.id != tag_id  # type: ignore
        ).first()
        if existing:
            raise ValueError("标签名称已存在")

    tag = get_tag_by_id(db, tag_id)

    for key, value in update_data.items():
        setattr(tag, key, value)

    try:
        db.commit()
        db.refresh(tag)
        return tag
    except IntegrityError:
        db.rollback()
        raise ValueError("更新失败，请检查输入数据")


def delete_tag(db: Session, tag_id: int) -> bool:
    tag = get_tag_by_id(db, tag_id)
    if not tag:
        return False
    db.delete(tag)
    db.commit()
    return True


def get_all_tags(db: Session, skip: int = 0, limit: int = 40) -> List[Tag]:
    return db.query(Tag).offset(skip).limit(limit).all()  # type: ignore


# ======================= TagUser CRUD =========================

def get_users_by_tag(db: Session, tag_id: int) -> List[TagsUser]:
    return db.query(TagsUser).filter(TagsUser.tag_id == tag_id).all()  # type: ignore


def add_user_to_tag(db: Session, tag_id: int, user_id: int) -> bool:
    exists = db.query(TagsUser).filter(
        TagsUser.tag_id == tag_id,  # type: ignore
        TagsUser.user_id == user_id  # type: ignore
    ).first() is not None
    if exists:
        return False

    tag_user = TagsUser(
        tag_id=tag_id,
        user_id=user_id
    )
    db.add(tag_user)
    try:
        db.commit()
        db.refresh(tag_user)
        return True
    except IntegrityError:
        db.rollback()
        return False


def remove_user_from_tag(db: Session, tag_id: int, user_id: int) -> bool:
    tag_user = db.query(TagsUser).filter(
        TagsUser.tag_id == tag_id,  # type: ignore
        TagsUser.user_id == user_id  # type: ignore
    ).first()

    if not tag_user:
        return False

    db.delete(tag_user)
    db.commit()
    return True


def get_tags_by_user(db: Session, user_id: int) -> List[TagsUser]:
    return db.query(TagsUser).filter(TagsUser.user_id == user_id).all()  # type: ignore


def get_tag_objects_by_user(db: Session, user_id: int) -> List[Tag]:
    tag_ids = [tag.tag_id for tag in get_tags_by_user(db, user_id)]
    return db.query(Tag).filter(Tag.id.in_(tag_ids)).all()  # type: ignore
