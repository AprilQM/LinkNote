from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, Any, List, Type

from app.models.comments import Comment


def create_comment(db: Session, sender_id: int, post_id: int, content: str, parent_id: int = None, target_id: int = None) -> Comment:
    if not content:
        raise ValueError("评论内容不能为空")
    if sender_id <= 0:
        raise ValueError("sender_id 必须为正整数")
    if post_id <= 0:
        raise ValueError("post_id 必须为正整数")
    if parent_id is not None:
        parent = get_comment_by_id(db, parent_id)
        if not parent:
            raise ValueError("父评论不存在")
        if parent.post_id != post_id:
            raise ValueError("父评论必须属于同一篇文章")
    if target_id is not None:
        target = get_comment_by_id(db, target_id)
        if not target:
            raise ValueError("目标评论不存在")
        if target.post_id != post_id:
            raise ValueError("目标评论必须属于同一篇文章")

    comment = Comment(
        sender_id=sender_id,
        post_id=post_id,
        content=content,
        parent_id=parent_id,
        target_id=target_id,
    )
    db.add(comment)
    try:
        db.commit()
        db.refresh(comment)
        return comment
    except IntegrityError as e:
        db.rollback()
        raise ValueError("创建失败：引用的文章、用户或父评论不存在")


def get_comment_by_id(db: Session, comment_id: int) -> Optional[Comment]:
    return db.query(Comment).filter(Comment.id == comment_id).first()  # type: ignore


COMMENT_UPDATE_FIELDS = {"content"}


def update_comment(db: Session, comment_id: int, **kwargs: Any) -> Optional[Comment]:
    update_data = {
        key: value for key, value in kwargs.items()
        if key in COMMENT_UPDATE_FIELDS and value is not None
    }
    if not update_data:
        return get_comment_by_id(db, comment_id)

    comment = get_comment_by_id(db, comment_id)
    if not comment:
        return None

    for key, value in update_data.items():
        setattr(comment, key, value)

    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, comment_id: int) -> bool:
    comment = get_comment_by_id(db, comment_id)
    if not comment:
        return False
    db.delete(comment)
    db.commit()
    return True


def get_comments_by_sender(db: Session, sender_id: int, post_id: int) -> List[Comment]:
    return db.query(Comment).filter(
        Comment.sender_id == sender_id,  # type: ignore
        Comment.post_id == post_id  # type: ignore
    ).all()


def get_comments_by_parent(db: Session, parent_id: int) -> List[Comment]:
    return db.query(Comment).filter(Comment.parent_id == parent_id).all()  # type: ignore


def get_all_comments(db: Session, post_id: int, skip: int = 0, limit: int = 100) -> list[Type[Comment]]:
    return db.query(Comment).filter(
        Comment.post_id == post_id,    # type: ignore
        Comment.parent_id == None    # type: ignore
    ).offset(skip).limit(limit).all()


def get_comments_count(db: Session, post_id: int) -> int:
    return db.query(Comment).filter(
        Comment.post_id == post_id,    # type: ignore
        Comment.parent_id == None    # type: ignore
    ).count()