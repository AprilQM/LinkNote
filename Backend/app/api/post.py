from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from app.cores.auth import get_current_user, get_current_user_optional
from app.database import get_db
from app.redis_client import get_redis

from app.cores.log import LoggedRoute
from app.cores.search import sentence_search
from app.cores.notification_service import notification_service

from app.repositories import post_repo, user_repo, group_repo

from app.models.users import User

from app.schemas import post as post_schema

import random
import time
import os
import json

router = APIRouter(prefix="/api/post", tags=["post"], route_class=LoggedRoute)


@router.post("/create")
def create_post(request: post_schema.createRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    r = get_redis()

    # 使用 scan_iter 安全遍历并删除所有匹配 "post_search:*" 的键
    # 清除帖子列表缓存，确保新帖子能立即显示
    if os.getenv("POST_REDIS_MEMORY", "false") == "true":
        pattern = "post_search:*"
        deleted_count = 0
        batch_size = 1000  # 每批处理 1000 个键

        pipe = r.pipeline()
        for key in r.scan_iter(match=pattern, count=batch_size):
            pipe.delete(key)
            deleted_count += 1
            # 每积累 batch_size 个命令就执行一次
            if deleted_count % batch_size == 0:
                pipe.execute()
                pipe = r.pipeline()  # 重置 pipeline

        # 处理剩余未提交的命令
        if deleted_count % batch_size != 0:
            pipe.execute()

    if not post_repo.can_create_post_by_time(db, current_user.id):
        raise HTTPException(status_code=429, detail="操作过于频繁，请稍后再试")

    _post = post_repo.create_post(db, request.content, current_user.id)
    if _post:
        return {
            "message": "success",
            "data": {
                "post_id": _post.id
            }
        }
    else:
        raise HTTPException(status_code=500, detail="创建文章失败")


@router.get("/list")
def search_posts(
        query: str = "",
        skip: int = 0,
        limit: int = 40,
        db: Session = Depends(get_db)
):
    """
    搜索帖子并返回结果（带关键词高亮位置信息）
    """

    # 强制调试日志
    import sys

    # 构建缓存键（包含所有搜索参数和时间戳）
    # 加入时间戳确保缓存每分钟刷新，避免新帖子长时间看不到
    import math
    time_bucket = math.floor(time.time() / 60)  # 每分钟一个时间桶
    cache_key = f"post_search:{query}:{skip}:{limit}:{time_bucket}"

    # 检查Redis缓存
    if os.getenv("POST_REDIS_MEMORY", "false") == "true":
        r = get_redis()
        cached = r.get(cache_key)
        if cached:
            cache_data = json.loads(cached)
            return {
                "message": "success",
                "data": cache_data
            }


    # 如果query为空，获取所有帖子
    if not query or query.strip() == "":
        # 获取总帖子数
        total_count = post_repo.get_post_length(db)

        # 修复排序逻辑错误：获取足够数量的帖子进行完整排序
        # 每次获取前1000个帖子（或所有帖子，如果少于1000个）进行热度排序
        # 这样可以确保热度排序的正确性，不会因为只获取部分帖子而导致排序错乱
        fetch_limit = min(1000, total_count)
        all_posts = [_post for _post in post_repo.get_all_posts(db, 0, fetch_limit) if _post.status == 3]

        # 处理帖子数据，构建响应并计算热度
        processed_posts = []
        for post_item in all_posts:
            item = {"id": post_item.id, "is_set_top": post_item.is_set_top}

            content = json.loads(post_item.content)
            item["title"] = content["postTitle"]

            # 添加关键词匹配位置信息（无搜索时为空）
            item["match_index"] = []

            # 获取封面图（第一个组件的web_id）
            cover = ""
            if content.get("componentList") and content["componentList"][0].get("type"):
                cover = content["componentList"][0]["content"].get("web_id", "")
            item["cover"] = cover

            # 获取作者信息
            author = user_repo.get_user_by_id(db, post_item.author_id)
            item["author"] = author.username
            item["authorAvatar"] = (
                    "/api/file/compressed/" + author.avatar + "?max_size_kb=64"
            ) if author.avatar else "/api/file/default_avatar"

            # 计算热度分数
            popularity_score = 0
            post_user = post_repo.get_post_users_by_post(db, post_item.id)

            for post_user_item in post_user:
                if post_user_item.relation_type == 0:  # 浏览
                    popularity_score += 1
                elif post_user_item.relation_type == 1:  # 点赞
                    popularity_score += 3
                elif post_user_item.relation_type == 2:  # 点踩
                    popularity_score -= 1
                elif post_user_item.relation_type == 3:  # 评论
                    popularity_score += 4

            # 时间衰减
            decay = (time.time() - post_item.create_at) * (int(os.getenv("SNAKE_CASE", 1)) / 604800)
            item["popularityScore"] = popularity_score - decay

            processed_posts.append(item)

        # 置顶帖子内部按热度排序，普通帖子按热度排序
        top_posts = [i for i in processed_posts if i["is_set_top"]]
        normal_posts = [i for i in processed_posts if not i["is_set_top"]]

        # 定义带随机性的排序函数
        def sort_with_randomness(posts_list):
            """对帖子列表进行排序，热度相差不超过0.5时随机排序"""
            if not posts_list:
                return []

            # 先按热度排序（确保原始顺序稳定）
            sorted_posts = sorted(posts_list, key=lambda x: -x["popularityScore"])

            # 分组：热度差值小于等于0.5的归为一组
            result = []
            current_group = [sorted_posts[0]]

            for i in range(1, len(sorted_posts)):
                current_post = sorted_posts[i]
                prev_post = current_group[-1]

                # 检查与前一个帖子的热度差
                if abs(prev_post["popularityScore"] - current_post["popularityScore"]) <= 0.5:
                    current_group.append(current_post)
                else:
                    # 对当前组进行随机排序
                    random.shuffle(current_group)
                    result.extend(current_group)
                    current_group = [current_post]

            # 处理最后一组
            if current_group:
                random.shuffle(current_group)
                result.extend(current_group)

            return result

        # 分别排序置顶帖子和普通帖子
        sorted_top_posts = sort_with_randomness(top_posts)
        sorted_normal_posts = sort_with_randomness(normal_posts)

        # 合并：置顶在前，普通在后
        sorted_posts = sorted_top_posts + sorted_normal_posts

        # 分页：只返回当前页的数据
        posts = sorted_posts[skip:skip + limit]

        # 计算是否还有更多数据
        has_more = skip + limit < len(sorted_posts) and skip + limit < total_count

        # 存储匹配位置（无搜索时为空）
        post_positions_map = {}

        # 构建返回数据（非搜索模式下已经完成了所有处理）
        result_data = {
            "posts": posts,
            "has_more": has_more,
            "total": total_count,
            "skip": skip,
            "limit": limit
        }

        # 缓存结果（如果启用）
        if os.getenv("POST_REDIS_MEMORY", "false") == "true":
            # 设置缓存时间为5分钟，确保新帖子和用户操作能及时反映
            r = get_redis()
            r.set(cache_key, json.dumps(result_data, ensure_ascii=False), ex=300)

        return {
            "message": "success",
            "data": result_data
        }

    else:
        search_query = query.strip()

        # 1. 获取所有已审核的帖子作为搜索候选
        # 修复：不再限制为200个帖子，而是获取更多帖子（前1000个或全部）
        # 确保搜索结果完整，不会因为只搜索部分帖子而漏掉匹配的内容
        SEARCH_BATCH_SIZE = min(1000, post_repo.get_post_length(db) or 1000)

        # 直接获取最新的一批帖子，让 sentence_search 来处理匹配
        db_posts = [_post for _post in post_repo.get_all_posts(db, 0, SEARCH_BATCH_SIZE) if _post.status == 3]

        # 2. 提取标题，准备进行智能搜索
        all_titles = []
        post_id_list = []
        post_map = {}  # id -> post 映射

        for _post in db_posts:

            title = json.loads(_post.content).get("postTitle", "")
            if title:  # 只处理有标题的帖子
                all_titles.append(title)
                post_id_list.append(_post.id)
                post_map[_post.id] = _post

        # 3. 使用 sentence_search 进行智能匹配
        if all_titles:
            # 使用合适的阈值，不要太低，否则会匹配无关内容
            search_results = sentence_search(all_titles, search_query, threshold=80)  # 提高阈值！
        else:
            search_results = []

        # 4. 计算每个帖子的匹配分数 - 只处理真正匹配的结果
        scored_posts = []

        for title, match_positions in search_results:
            # 找到对应的帖子ID
            for i, t in enumerate(all_titles):
                if t == title:
                    post_id = post_id_list[i]
                    _post = post_map.get(post_id)
                    if _post:

                        # 计算匹配分数：
                        total_match_length = sum(end - start for start, end in match_positions)
                        title_length = len(title)
                        match_density = total_match_length / title_length if title_length > 0 else 0

                        # 综合分数
                        score = (
                                len(match_positions) * 20 +  # 增加权重
                                total_match_length * 10 +  # 增加权重
                                match_density * 200  # 增加权重
                        )

                        scored_posts.append({
                            "post": _post,
                            "match_positions": match_positions,
                            "score": score,
                            "match_count": len(match_positions),
                            "total_match_length": total_match_length
                        })
                    break

        if not scored_posts:
            search_results_low_threshold = sentence_search(all_titles, search_query, threshold=60)

            for title, match_positions in search_results_low_threshold:
                for i, t in enumerate(all_titles):
                    if t == title:
                        post_id = post_id_list[i]
                        _post = post_map.get(post_id)
                        if _post:
                            total_match_length = sum(end - start for start, end in match_positions)
                            title_length = len(title)
                            match_density = total_match_length / title_length if title_length > 0 else 0

                            score = (
                                    len(match_positions) * 10 +
                                    total_match_length * 5 +
                                    match_density * 100
                            )

                            scored_posts.append({
                                "post": _post,
                                "match_positions": match_positions,
                                "score": score,
                                "match_count": len(match_positions),
                                "total_match_length": total_match_length
                            })
                        break

        # 6. 按分数排序（分数高的在前）
        scored_posts.sort(key=lambda x: x["score"], reverse=True)

        # 如果分数低于某个阈值，说明匹配度很低，应该排除
        filtered_scored_posts = [item for item in scored_posts if item["score"] >= int(os.getenv("SEARCH_MIN_SCORE_THRESHOLD", 10))]

        # 8. 分页处理
        total_count = len(filtered_scored_posts)
        has_more = skip + limit < total_count

        # 获取当前页
        page_data = filtered_scored_posts[skip:skip + limit]

        # 准备数据
        posts = [item["post"] for item in page_data]
        # 存储匹配位置
        post_positions_map = {item["post"].id: item["match_positions"] for item in page_data}

    # 处理帖子数据，构建响应
    response = []

    for post_item in posts:

        item = {"id": post_item.id, "is_set_top": post_item.is_set_top}

        content = json.loads(post_item.content)
        item["title"] = content["postTitle"]

        # 添加关键词匹配位置信息
        if query and query.strip() and post_item.id in post_positions_map:
            item["match_index"] = post_positions_map[post_item.id]
        else:
            item["match_index"] = []

        # 获取封面图（第一个组件的web_id）
        cover = ""
        if content.get("componentList") and content["componentList"][0].get("type"):
            cover = content["componentList"][0]["content"].get("web_id", "")
        item["cover"] = cover

        # 获取作者信息
        author = user_repo.get_user_by_id(db, post_item.author_id)
        item["author"] = author.username
        item["authorAvatar"] = (
                "/api/file/compressed/" + author.avatar + "?max_size_kb=64"
        ) if author.avatar else "/api/file/default_avatar"

        # 计算热度分数
        popularity_score = 0
        post_user = post_repo.get_post_users_by_post(db, post_item.id)

        for post_user_item in post_user:
            if post_user_item.relation_type == 0:  # 浏览
                popularity_score += 1
            elif post_user_item.relation_type == 1:  # 点赞
                popularity_score += 3
            elif post_user_item.relation_type == 2:  # 点踩
                popularity_score -= 1
            elif post_user_item.relation_type == 3:  # 评论
                popularity_score += 4

        # 时间衰减
        decay = (time.time() - post_item.create_at) * (int(os.getenv("SNAKE_CASE", 1)) / 604800)
        item["popularityScore"] = popularity_score - decay

        response.append(item)

    # 在搜索模式下，保持搜索匹配度的排序，不重新按热度排序
    # 在非搜索模式下，按热度排序（已在前面处理，直接使用 response）
    if not query or query.strip() == "":
        # 非搜索模式：已经在前面处理过排序，直接使用 response
        sorted_response = response
    else:
        # 搜索模式：按照匹配度排序，不强制置顶优先
        # 这样搜索结果更准确，用户体验更好
        # 置顶帖子和普通帖子一起按匹配度排序
        sorted_response = response

    # 构建返回数据
    result_data = {
        "posts": sorted_response,
        "has_more": has_more,
        "total": total_count,
        "skip": skip,
        "limit": limit
    }

    # 缓存结果（如果启用）
    if os.getenv("POST_REDIS_MEMORY", "false") == "true":
        # 设置缓存时间为5分钟，确保搜索结果及时更新
        r.set(cache_key, json.dumps(result_data, ensure_ascii=False), ex=300)

    return {
        "message": "success",
        "data": result_data
    }


@router.get("/{post_id}")
def get_post(post_id: int, db: Session = Depends(get_db), current_user: User | None = Depends(get_current_user_optional)):
    _post = post_repo.get_post_by_id(db, post_id)

    if not _post:
        raise HTTPException(status_code=404, detail="文章不存在")

    # 检查权限：
    # 1. 未登录用户只能访问审核通过的帖子（status=3）
    # 2. 已登录用户可以访问审核通过的帖子
    # 3. 帖子作者和管理员可以访问所有帖子
    if _post.status != 3:
        if not current_user:
            raise HTTPException(status_code=404, detail="文章不存在")
        if _post.author_id != current_user.id and not group_repo.is_user_admin(db, current_user.id):
            raise HTTPException(status_code=404, detail="文章不存在")

    _author = user_repo.get_user_by_id(db, _post.author_id)

    avatar_url = "/api/file/default_avatar"
    if _author.avatar:
        avatar_url = "/api/file/compressed/" + _author.avatar + "?max_size_kb=64"

    del _post.author_id

    return {
        "message": "success",
        "data": {
            "post": _post,
            "author": {
                "id": _author.id,
                "username": _author.username,
                "experience": _author.experience,
                "avatar": avatar_url,
            }
        }
    }


@router.put("/{post_id}")
def update_post(
        post_id: int,
        request: post_schema.updatePostRequest,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)):
    """
        更新帖子
    """
    _post = post_repo.get_post_by_id(db, post_id)

    if not group_repo.is_user_admin(db, current_user.id) and _post.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权限")

    content = request.content
    post_repo.update_post(db, post_id, content=content, status=0)

    return {
        "message": "success"
    }


@router.get("/relation/{post_id}/me")
def get_post_relation_myself(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    查询我对这篇文章的所有关系
    """

    return {
        "message": "success",
        "data": {
            "is_view": post_repo.is_relation_exists(db, post_id, current_user.id, 0),
            "is_like": post_repo.is_relation_exists(db, post_id, current_user.id, 1),
            "is_dislike": post_repo.is_relation_exists(db, post_id, current_user.id, 2),
            "is_comment": post_repo.is_relation_exists(db, post_id, current_user.id, 3)
        }
    }


@router.get("/relation/{post_id}")
def get_post_relation(post_id: int, db: Session = Depends(get_db)):
    """
    查询这篇文章的所有数值
    """
    return {
        "message": "success",
        "data": {
            "view": post_repo.get_post_user_type_count(db, post_id, 0),
            "like": post_repo.get_post_user_type_count(db, post_id, 1),
            "dislike": post_repo.get_post_user_type_count(db, post_id, 2),
            "comment": post_repo.get_post_user_type_count(db, post_id, 3)
        }
    }


@router.post("/relation")
def create_post_relation(request: post_schema.createRelationRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    创建关系
    """
    post_id = request.post_id
    relation_type = request.relation_type
    if not post_repo.is_relation_exists(db, post_id, current_user.id, relation_type):
        post_repo.create_post_user(db, post_id, current_user.id, relation_type)

        # 添加通知（点赞）
        if relation_type == 1:  # 点赞
            post = post_repo.get_post_by_id(db, post_id)
            if post and post.author_id != current_user.id:
                post_content = post.content if post else None
                post_preview = post_content[:50] + "..." if post_content and len(post_content) > 50 else post_content
                notification_service.create_notification(
                    db=db,
                    user_id=post.author_id,
                    title="帖子被点赞",
                    content=f"<jump url='/user_space/{current_user.id}'>{current_user.username}</jump> 点赞了你的帖子<br><jump url='/post/{post_id}'>{post_preview or '点击查看'}</jump>",
                    priority=1
                )

        return {
            "message": "success"
        }
    else:
        if relation_type in [1, 2]:
            post_repo.delete_post_user(db, post_id, current_user.id, relation_type)
        else:
            return {
                "message": "success"
            }


@router.get("/manage/list")
def get_post_list_for_manage(
        status: int = -1,
        skip: int = 0,
        limit: int = 20,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)):
    """
        获取帖子
    """
    status_list = (status, )
    if status == -1:
        status_list = (0, 1, 2, 3)
    _posts = post_repo.get_posts_by_status(db, current_user.id, status_list, skip, limit)
    total_count = post_repo.get_posts_count_by_status(db, current_user.id, status_list)

    return {
        "message": "success",
        "data": {
            "posts": _posts,
            "total": total_count
        }
    }


@router.put("/manage/status")
def update_post_status(request: post_schema.updatePostStatusRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        更新帖子状态
    """
    post_id = request.post_id
    new_status = request.status
    reason = request.reason

    _post = post_repo.get_post_by_id(db, post_id)

    if not _post:
        raise HTTPException(status_code=404, detail="帖子不存在")

    # 只允许作者和管理员下架帖子， 只允许管理员审核帖子
    if new_status in (1, 3) and not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if new_status in (0, 2) and (not group_repo.is_user_admin(db, current_user.id) and _post.author_id != current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if new_status not in (0, 1, 2, 3):
        raise HTTPException(status_code=400, detail="你是傻逼吗？你要改成啥！？")

    post_repo.update_post(db, post_id, status=new_status)

    post_title = _post.content['postTitle']

    if group_repo.is_user_admin(db, current_user.id) and current_user.id != _post.author_id:
        _because = ""
        if reason:
            _because = f"<br>原因为：{reason}"
        notification_service.create_notification(
            db=db,
            user_id=_post.author_id,
            title="帖子审核结果",
            content=f"你的帖子<jump url='/post/{post_id}'>《{post_title}》</jump>被管理员审核，结果为：{('待审核', '审核未通过', '下架', '审核通过')[new_status]}" + _because,
            priority=1
        )

    return {
        "message": "success"
    }


@router.delete("/manage/{post_id}")
def delete_post(post_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        删除帖子
    """
    _post = post_repo.get_post_by_id(db, post_id)

    if _post.author_id != current_user.id and not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    post_repo.delete_post(db, post_id)

    return {
        "message": "success"
    }


@router.get("/manage/audit_list")
def get_audit_list(
        status: int,
        skip: int = 0,
        limit: int = 20,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)):
    """
        根据状态码获取帖子
    """
    if status not in (0, 1, 2, 3):
        raise HTTPException(status_code=400, detail="你是傻逼吗？你要查啥！？")

    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    _post = post_repo.get_all_posts_by_status(db, status, skip, limit)

    response = []

    for post in _post:
        content = post.content
        author = user_repo.get_user_by_id(db, post.author_id)

        _avatar = '/api/file/default_avatar'
        if author.avatar:
            _avatar = '/api/file/compressed/' + author.avatar + '?max_size=64'

        item = {
            "postId": post.id,
            "time": post.create_at,
            "author": {
                "id": author.id,
                "username": author.username,
                "avatar": _avatar
            },
            "content": {
                "title": content['postTitle'],
                "cover": '/api/file/compressed/' + content['componentList'][0]['content']['web_id'] + '?max_size=128',
            },
            "isSetTop": post.is_set_top
        }

        response.append(item)

    return {
        "message": "success",
        "data": {
            "posts": response
        }
    }


@router.put("/manage/set_top")
def set_top(request: post_schema.setTopRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
        设置帖子置顶
    """
    post_id = request.post_id
    is_set_top = request.is_set_top

    _post = post_repo.get_post_by_id(db, post_id)

    if not group_repo.is_user_admin(db, current_user.id):
        raise HTTPException(status_code=403, detail="无权限")

    if not _post:
        raise HTTPException(status_code=404, detail="帖子不存在")

    post_repo.update_post(db, post_id, is_set_top=is_set_top)

    notification_service.create_notification(
        db=db,
        user_id=_post.author_id,
        title="帖子置顶结果",
        content=f"你的帖子<jump url='/post/{post_id}'>《{_post.content['postTitle']}》</jump>被管理员置顶，结果为：{('取消置顶', '置顶')[is_set_top]}",
        priority=1
    )

    return {
        "message": "success"
    }

