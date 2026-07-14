import os

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, Any, List, Tuple
from sqlalchemy import text

from app.models.post import Post, PostUser
from app.models.files import File

from app.repositories import user_repo

import time
import json
# ======================= Post CRUD =========================


def create_post(db: Session, content: dict, author_id: int) -> Post:
    author = user_repo.get_user_by_id(db, author_id)
    if not author:
        raise ValueError("用户不存在")

    # 检查 JSON 内容大小（限制为 5MB）
    MAX_POST_SIZE = 5 * 1024 * 1024  # 5MB
    content_json = json.dumps(content, ensure_ascii=False)
    content_size = len(content_json.encode('utf-8'))

    if content_size > MAX_POST_SIZE:
        raise ValueError(f"帖子内容过大（当前 {content_size / 1024 / 1024:.2f}MB，最大允许 {MAX_POST_SIZE / 1024 / 1024}MB），请精简内容")

    # 检查帖子标题长度（限制为最多 24 个字符）
    MAX_TITLE_LENGTH = 24
    post_title = content.get("postTitle", "")
    if len(post_title) > MAX_TITLE_LENGTH:
        raise ValueError(f"帖子标题过长（当前 {len(post_title)} 个字符，最大允许 {MAX_TITLE_LENGTH} 个字符）")

    post = Post(
        content=content,
        author_id=author_id
    )
    db.add(post)
    try:
        db.commit()
        db.refresh(post)
        return post
    except IntegrityError as e:
        db.rollback()
        if "id" in str(e.orig).lower():
            raise ValueError("文章ID已存在")
        else:
            raise


def get_post_by_id(db: Session, post_id: int) -> Optional[Post]:
    return db.query(Post).filter(Post.id == post_id).first()  # type: ignore


POST_UPDATE_FIELDS = {"content", "is_set_top", "author_id", "status"}


def update_post(db: Session, post_id: int, **kwargs: Any) -> Optional[Post]:
    update_data = {}
    for key, value in kwargs.items():
        if key in POST_UPDATE_FIELDS and value is not None:
            if key == "author_id":
                if not user_repo.get_user_by_id(db, value):
                    raise ValueError("用户不存在")

            # 检查帖子标题长度（限制为最多 24 个字符）
            if key == "content" and isinstance(value, dict):
                MAX_TITLE_LENGTH = 24
                post_title = value.get("postTitle", "")
                if len(post_title) > MAX_TITLE_LENGTH:
                    raise ValueError(f"帖子标题过长（当前 {len(post_title)} 个字符，最大允许 {MAX_TITLE_LENGTH} 个字符）")

            update_data[key] = value

    if "file_id" in update_data:
        file = db.query(File).filter(
            File.id == update_data["file_id"],
            File.media_type == 4  # type: ignore
        ).first()
        if not file:
            raise ValueError("内容文件不存在或类型不正确（应为 postJson）")

    if not update_data:
        return get_post_by_id(db, post_id)

    post = get_post_by_id(db, post_id)

    for key, value in update_data.items():
        setattr(post, key, value)

    try:
        db.commit()
        db.refresh(post)
        return post
    except IntegrityError:
        db.rollback()
        raise ValueError("更新失败，请检查输入数据")


def delete_post(db: Session, post_id: int) -> bool:
    post = get_post_by_id(db, post_id)
    if not post:
        return False
    db.delete(post)
    db.commit()
    return True


def get_posts_by_author(db: Session, author_id: int) -> List[Post]:
    return db.query(Post).filter(Post.author_id == author_id).all()  # type: ignore


def get_all_posts(db: Session, skip: int = 0, limit: int = 40):
    """使用原生 SQL 查询避免内存排序问题"""
    sql = """
    SELECT * FROM posts
    ORDER BY is_set_top DESC, create_at DESC
    LIMIT :limit OFFSET :skip
    """
    result = db.execute(text(sql), {"skip": skip, "limit": limit})
    return [Post(**row._asdict()) for row in result]


def get_posts_by_status(db: Session, user_id: int, status: Tuple = (0, 1, 2, 3), skip: int = 0, limit: int = 40):
    """使用原生 SQL 查询避免内存排序问题"""
    status_list = ",".join(map(str, status))
    sql = f"""
    SELECT * FROM posts
    WHERE status IN ({status_list}) AND author_id = :user_id
    ORDER BY is_set_top DESC, create_at DESC
    LIMIT :limit OFFSET :skip
    """
    result = db.execute(text(sql), {"user_id": user_id, "skip": skip, "limit": limit})
    return [Post(**row._asdict()) for row in result]


def get_posts_count_by_status(db: Session, user_id: int, status: Tuple = (0, 1, 2, 3)):
    return db.query(Post)\
        .filter(Post.status.in_(status))\
        .filter(Post.author_id == user_id)\
        .count()


def get_post_length(db: Session) -> int:
    return db.query(Post).count()


def search_posts_by_title(db: Session, query: str, skip: int = 0, limit: int = 40):
    """
    根据标题搜索帖子（支持模糊搜索）
    """

    # 如果查询为空，返回空列表
    if not query or not query.strip():
        return []

    query = query.strip()

    try:
        # 方法1：使用原生 SQL 查询（最可靠）
        # 假设你的表名是 posts，content 是 JSON 字段

        # 构建 SQL 查询
        sql = """
        SELECT * FROM posts 
        WHERE JSON_UNQUOTE(JSON_EXTRACT(content, '$.postTitle')) LIKE :pattern
        ORDER BY create_at DESC
        LIMIT :limit OFFSET :skip
        """

        result = db.execute(
            text(sql),
            {
                "pattern": f"%{query}%",
                "skip": skip,
                "limit": limit
            }
        )

        posts = []
        for row in result:
            # 将行转换为 Post 对象
            post = Post(**row._asdict())
            posts.append(post)

        return posts

    except Exception as e:
        print(f"原生 SQL 搜索失败: {e}")

        # 方法2：使用 Python 过滤（如果数据量不大）
        try:
            # 获取一批帖子进行过滤
            batch_size = min(limit * 5, 200)
            all_posts = db.query(Post) \
                .order_by(Post.create_at.desc()) \
                .limit(batch_size) \
                .all()

            # 在 Python 中进行过滤
            matched_posts = []
            for post in all_posts:
                # 提取标题
                title = ""
                try:
                    if hasattr(post, 'content'):
                        if isinstance(post.content, dict):
                            title = post.content.get("postTitle", "")
                        elif isinstance(post.content, str):
                            # 如果是字符串，尝试解析为 JSON
                            content_dict = json.loads(post.content)
                            title = content_dict.get("postTitle", "")
                except:
                    title = ""

                # 检查是否匹配
                if query.lower() in title.lower():
                    matched_posts.append(post)

            # 分页
            return matched_posts[skip:skip + limit]

        except Exception as e2:
            print(f"Python 过滤搜索失败: {e2}")

    return []


def count_search_posts(db: Session, query: str):
    """
    统计搜索结果的帖子数量
    """

    # 如果查询为空，返回0
    if not query or not query.strip():
        return 0

    query = query.strip()

    try:
        # 使用原生 SQL 统计
        sql = """
        SELECT COUNT(*) as count FROM posts 
        WHERE JSON_UNQUOTE(JSON_EXTRACT(content, '$.postTitle')) LIKE :pattern
        """

        result = db.execute(
            text(sql),
            {"pattern": f"%{query}%"}
        )

        count = result.scalar()
        return count or 0

    except Exception as e:
        print(f"统计搜索数量失败: {e}")

        # 备选方案：获取所有帖子并计数
        try:
            all_posts = db.query(Post).limit(500).all()  # 限制数量

            count = 0
            for post in all_posts:
                title = ""
                try:
                    if hasattr(post, 'content'):
                        if isinstance(post.content, dict):
                            title = post.content.get("postTitle", "")
                        elif isinstance(post.content, str):
                            content_dict = json.loads(post.content)
                            title = content_dict.get("postTitle", "")
                except:
                    continue

                if query.lower() in title.lower():
                    count += 1

            return count
        except Exception as e2:
            print(f"备选统计失败: {e2}")

    return 0


# ======================= PostUser CRUD =========================

def create_post_user(db: Session, post_id: int, user_id: int, relation_type: int) -> PostUser:
    if not user_repo.get_user_by_id(db, user_id):
        raise ValueError("用户不存在")

    # 检查是否已存在相同的 relation_type
    existing_same = db.query(PostUser).filter(
        PostUser.post_id == post_id,  # type: ignore
        PostUser.user_id == user_id,  # type: ignore
        PostUser.relation_type == relation_type  # type: ignore
    ).first()
    if existing_same:
        raise ValueError("该关系已存在")

    # 如果是点赞(1)或点踩(2)，检查是否已有对方
    if relation_type in (1, 2):
        opposite_type = 2 if relation_type == 1 else 1
        existing_opposite = db.query(PostUser).filter(
            PostUser.post_id == post_id,  # type: ignore
            PostUser.user_id == user_id,  # type: ignore
            PostUser.relation_type == opposite_type  # type: ignore
        ).first()
        if existing_opposite:
            db.delete(existing_opposite)

    # 创建新关系
    new_record = PostUser(
        post_id=post_id,
        user_id=user_id,
        relation_type=relation_type
    )
    db.add(new_record)
    try:
        db.commit()
        db.refresh(new_record)
        return new_record
    except IntegrityError as e:
        db.rollback()
        raise ValueError(f"添加失败：{str(e.orig)}")


def get_post_user_by_ids(db: Session, post_id: int, user_id: int, relation_type: int) -> Optional[PostUser]:
    return db.query(PostUser).filter(
        PostUser.post_id == post_id,  # type: ignore
        PostUser.user_id == user_id,   # type: ignore
        PostUser.relation_type == relation_type   # type: ignore
    ).first()


def get_post_user_by_id(db: Session, post_user_id: int) -> PostUser:
    return db.query(PostUser).filter(PostUser.id == post_user_id).first()  # type: ignore


def get_post_user_type_count(db: Session, post_id: int, relation_type: int) -> int:
    return db.query(PostUser).filter(
        PostUser.post_id == post_id,  # type: ignore
        PostUser.relation_type == relation_type  # type: ignore
    ).count()


def is_relation_exists(db: Session, post_id: int, user_id: int, relation_type: int) -> bool:
    return db.query(PostUser).filter(
        PostUser.post_id == post_id,  # type: ignore
        PostUser.user_id == user_id,  # type: ignore
        PostUser.relation_type == relation_type  # type: ignore
    ).first() is not None


POST_USER_UPDATE_FIELDS = {"relation_type"}


def update_post_user(db: Session, post_user_id: int, **kwargs: Any) -> Optional[PostUser]:
    update_data = {}
    for key, value in kwargs.items():
        if key in POST_USER_UPDATE_FIELDS and value is not None:
            update_data[key] = value

    if not update_data:
        return get_post_user_by_id(db, post_user_id)

    post_user = get_post_user_by_id(db, post_user_id)
    for key, value in update_data.items():
        setattr(post_user, key, value)

    db.commit()
    db.refresh(post_user)
    return post_user


def delete_post_user(db: Session, post_id: int, user_id: int, relation_type: int) -> bool:
    post_user = get_post_user_by_ids(db, post_id, user_id, relation_type)
    if not post_user:
        return False
    db.delete(post_user)
    db.commit()
    return True


def get_post_users_by_post(db: Session, post_id: int) -> List[PostUser]:
    return db.query(PostUser).filter(PostUser.post_id == post_id).all()  # type: ignore


def can_create_post_by_time(db: Session, user_id: int) -> bool:
    """
    判断用户是否可以发帖（基于时间戳冷却机制）
    """
    # 查询用户最近一次发帖的时间戳
    latest_post = (
        db.query(Post)
        .filter(Post.author_id == user_id)  # type: ignore
        .order_by(Post.create_at.desc())  # type: ignore
        .first()
    )

    if latest_post is None:
        # 用户从未发帖，允许发帖
        return True

    # 获取当前时间戳（浮点数）
    current_timestamp = time.time()

    # 计算冷却截止时间戳
    cooldown_minutes = int(os.getenv("POST_COOLDOWN_MINUTES", "5"))
    cooldown_until = latest_post.create_at + cooldown_minutes * 60

    # 如果当前时间 >= 冷却截止时间，则可以发帖
    return current_timestamp >= cooldown_until


def get_post_user_by_user_relation(db: Session, user_id: int, relation_type: int) -> List[PostUser]:
    return db.query(PostUser).filter(
        PostUser.user_id == user_id,  # type: ignore
        PostUser.relation_type == relation_type  # type: ignore
    ).all()


def get_all_posts_by_status(db: Session, status: int, skip: int = 0, limit: int = 100) -> List[Post]:
    return db.query(Post).filter(Post.status == status).offset(skip).limit(limit).all()
