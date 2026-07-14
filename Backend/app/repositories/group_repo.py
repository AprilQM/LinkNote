from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, Any, List

from app.models.groups import Group, GroupUser


# ======================= Group CRUD =========================

def create_group(db: Session, name: str, slug: str, description: str, owner_id: int) -> Group:
    if not name or not slug:
        raise ValueError("群组名称和群组标识不能为空")

    group = Group(
        name=name,
        slug=slug,
        description=description,
        owner_id=owner_id
    )
    db.add(group)
    try:
        db.commit()
        db.refresh(group)
        return group
    except IntegrityError as e:
        db.rollback()
        if "slug" in str(e.orig).lower():
            raise ValueError("群组标识已存在")
        else:
            raise


def get_group_by_id(db: Session, group_id: int) -> Optional[Group]:
    return db.query(Group).filter(Group.id == group_id).first()   # type: ignore


def get_group_by_slug(db: Session, slug: str) -> Optional[Group]:
    return db.query(Group).filter(Group.slug == slug).first()   # type: ignore


GROUP_UPDATE_FIELDS = {"name", "owner_id", "slug", "description"}


def update_group(db: Session, group_id: int, **kwargs: Any) -> Optional[Group]:
    update_data = {}
    for key, value in kwargs.items():
        if key in GROUP_UPDATE_FIELDS and value is not None:
            update_data[key] = value

    if not update_data:
        return get_group_by_id(db, group_id)

    group = get_group_by_id(db, group_id)
    if not group:
        return None

    # 如果要更新 slug，先排除自己，检查是否冲突
    new_slug = update_data.get("slug")
    if new_slug and new_slug != group.slug:
        existing = db.query(Group).filter(Group.slug == new_slug).first()
        if existing:
            raise ValueError("群组标识已存在")

    for key, value in update_data.items():
        setattr(group, key, value)

    try:
        db.commit()
        db.refresh(group)
        return group
    except IntegrityError:
        db.rollback()
        raise ValueError("更新失败，请检查输入数据")


def delete_group(db: Session, group_id: int) -> bool:
    group = get_group_by_id(db, group_id)
    if not group:
        return False
    db.delete(group)
    db.commit()
    return True


def get_all_groups(db: Session, skip: int = 0, limit: int = 20) -> List[Group]:
    return db.query(Group).offset(skip).limit(limit).all()  # type: ignore


def get_groups_by_owner(db: Session, owner_id: int) -> List[Group]:
    return db.query(Group).filter(Group.owner_id == owner_id).all()   # type: ignore


# ======================= GroupUser (成员关系) CRUD =========================

ALLOWED_USER_POWERS = {0, 1}  # 0: 普通成员, 1: 管理员


def add_user_to_group(db: Session, group_id: int, user_id: int, user_power: int) -> bool:
    if user_power not in ALLOWED_USER_POWERS:
        raise ValueError("用户权限不允许")

    group_user = GroupUser(
        group_id=group_id,
        user_id=user_id,
        user_power=user_power
    )
    db.add(group_user)
    try:
        db.commit()
        db.refresh(group_user)
        return True
    except IntegrityError:
        db.rollback()
        return False  # 已存在（因复合主键）


def remove_user_from_group(db: Session, group_id: int, user_id: int) -> bool:
    group = get_group_by_id(db, group_id)
    if not group:
        return False

    if group.owner_id == user_id:
        raise ValueError("群主不能直接退出群组，请先转让所有权")

    group_user = db.query(GroupUser).filter(
        GroupUser.group_id == group_id,   # type: ignore
        GroupUser.user_id == user_id   # type: ignore
    ).first()

    if not group_user:
        return False

    db.delete(group_user)
    db.commit()
    return True


def get_users_by_group_id(db: Session, group_id: int, skip: int = 0, limit: int = 20) -> List[GroupUser]:
    """获取组中所有用户"""
    return db.query(GroupUser).filter(GroupUser.group_id == group_id).offset(skip).limit(limit).all()  # type: ignore


def get_groups_id_by_user(db: Session, user_id: int) -> List[GroupUser]:
    """获取用户所属的所有群组id"""
    return db.query(GroupUser).filter(GroupUser.user_id == user_id).all()   # type: ignore


def get_groups_obj_by_user(db: Session, user_id: int) -> List[Group]:
    """获取用户所属的所有群组对象"""
    return (
        db.query(Group)
        .join(GroupUser, Group.id == GroupUser.group_id)   # type: ignore
        .filter(GroupUser.user_id == user_id)
        .all()
    )


def get_groups_slug_by_user(db: Session, user_id: int) -> List[str]:
    """获取用户所属的所有群组标识"""
    return (
        db.query(Group.slug)
        .join(GroupUser, Group.id == GroupUser.group_id)   # type: ignore
        .filter(GroupUser.user_id == user_id)
        .all()
    )


def update_user_power(db: Session, group_id: int, user_id: int, user_power: int) -> bool:
    if user_power not in ALLOWED_USER_POWERS:
        raise ValueError("用户权限不允许")

    group_user = db.query(GroupUser).filter(
        GroupUser.group_id == group_id,   # type: ignore
        GroupUser.user_id == user_id   # type: ignore
    ).first()

    if not group_user:
        return False

    group_user.user_power = user_power
    db.commit()
    return True


def is_user_admin(db: Session, user_id: int):
    return ("admin", ) in get_groups_slug_by_user(db, user_id)


def is_user_ban(db: Session, user_id: int):
    return ("ban", ) in get_groups_slug_by_user(db, user_id)


def is_user_in_group_by_slug(db: Session, user_id: int, slug: str):
    return (slug, ) in get_groups_slug_by_user(db, user_id)


def get_group_user_by_ids(db: Session, group_id: int, user_id: int) -> Optional[GroupUser]:
    return db.query(GroupUser).filter(
        GroupUser.group_id == group_id,   # type: ignore
        GroupUser.user_id == user_id   # type: ignore
    ).first()


