from fastapi import APIRouter, Depends, HTTPException, UploadFile

from sqlalchemy.orm import Session

from app.cores.auth import get_current_user
from app.database import get_db
from app.redis_client import get_redis
from app.cores.notification_service import notification_service

from app.cores.log import LoggedRoute

from app.repositories import comment_repo, user_repo, post_repo, group_repo

from app.models.users import User

from app.schemas import comment


router = APIRouter(prefix="/api/comment", tags=["comment"], route_class=LoggedRoute)


@router.post("/create")
def create_comment(request: comment.createRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        创建评论
    """
    content = request.content
    post_id = request.post_id
    target_id = request.target_id if request.target_id != 0 else None
    parent_id = request.parent_id if request.parent_id != 0 else None
    if not content:
        raise HTTPException(status_code=400, detail="评论内容不能为空")

    if not post_repo.is_relation_exists(db, post_id, current_user.id, 3):
        post_repo.create_post_user(db, post_id, current_user.id, 3)

    comment = comment_repo.create_comment(db, current_user.id, post_id, content, parent_id, target_id)

    # 添加通知
    if target_id:  # 回复评论
        # 获取被回复评论的作者ID
        target_comment = comment_repo.get_comment_by_id(db, target_id)
        if target_comment and target_comment.sender_id != current_user.id:
            reply_preview = content[:100] + "..." if len(content) > 100 else content
            notification_service.create_notification(
                db=db,
                user_id=target_comment.sender_id,
                title="评论被回复",
                content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 回复了你的评论<br>{reply_preview}",
                priority=1
            )
    else:  # 评论帖子
        # 获取帖子作者ID
        post = post_repo.get_post_by_id(db, post_id)
        if post and post.author_id != current_user.id:
            comment_preview = content[:100] + "..." if len(content) > 100 else content
            notification_service.create_notification(
                db=db,
                user_id=post.author_id,
                title="帖子被评论",
                content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 评论了你的帖子<br><jump url='/post/{post_id}'>{comment_preview}</jump>",
                priority=1
            )
    
    return comment


@router.get("/list")
def get_comment(post_id: int, skip: int = 0, limit: int = 40, db: Session = Depends(get_db)):
    """
        获取评论
    """

    def get_author_info(sender_id):
        author = user_repo.get_user_by_id(db, sender_id)
        avatar = '/api/file/default_avatar'
        if author.avatar:
            avatar = '/api/file/compressed/' + author.avatar
        return {
            "id": author.id,
            "username": author.username,
            "experience": author.experience,
            "avatar": avatar
        }

    response = []
    comment_list = comment_repo.get_all_comments(db, post_id, skip, limit)
    for comment_item in comment_list:
        author_info = get_author_info(comment_item.sender_id)

        item = {
            "id": comment_item.id,
            "content": comment_item.content,
            "author": {
                "id": author_info['id'],
                "username": author_info['username'],
                "experience": author_info['experience'],
                "avatar": author_info['avatar']
            },
            "children": [],
            "create_at": comment_item.create_at
        }

        children_list = comment_repo.get_comments_by_parent(db, comment_item.id)

        for children_item in children_list:
            children_author_info = get_author_info(children_item.sender_id)
            children_item = {
                "id": children_item.id,
                "content": children_item.content,
                "reply_to_username": user_repo.get_user_by_id(db, comment_repo.get_comment_by_id(db, children_item.target_id).sender_id).username,
                "author": {
                    "id": children_author_info['id'],
                    "username": children_author_info['username'],
                    "experience": children_author_info['experience'],
                    "avatar": children_author_info['avatar']
                },
                "create_at": children_item.create_at
            }
            item['children'].append(children_item)

        response.append(item)

    return {
        "message": "success",
        "data": {
            "comment_list": response
        },
        'total': comment_repo.get_comments_count(db, post_id)
    }


@router.delete("")
def delete_comment(request: comment.deleteRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        删除评论
    """
    comment_id = request.comment_id
    _comment = comment_repo.get_comment_by_id(db, comment_id)
    if not _comment:
        raise HTTPException(status_code=400, detail="评论不存在")

    if _comment.sender_id != current_user.id and not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=400, detail="无权限")

    if comment_repo.delete_comment(db, comment_id):
        return {
            "message": "success"
        }
    else:
        raise HTTPException(status_code=400, detail="删除失败")
