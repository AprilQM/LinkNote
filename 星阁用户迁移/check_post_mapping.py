import sqlite3
import pymysql
import json
import os

# 源数据库配置（SQLite）
SOURCE_DB = 'star.db'

# 目标数据库配置（MySQL）
DB_USER = 'root'
DB_PASSWORD = 'Admin_888'
DB_HOST = '139.224.222.205'
DB_PORT = 3306
DB_NAME = 'link_note'

def print_section(title):
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)

def get_source_posts():
    """从JSON文件中读取源帖子数据"""
    posts_dir = "帖子"
    source_posts = {}

    for filename in sorted(os.listdir(posts_dir), key=lambda x: int(x.split('.')[0])):
        if filename.endswith('.json'):
            filepath = os.path.join(posts_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                post_id = data['id']
                source_posts[post_id] = data

    return source_posts

def get_target_posts():
    """从目标数据库获取帖子数据"""
    conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                          password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
    cursor = conn.cursor()

    cursor.execute("SELECT id, author_id, content, create_at FROM posts ORDER BY id")
    posts = cursor.fetchall()

    target_posts = []
    for post in posts:
        post_id, author_id, content, create_at = post
        # 解析JSON内容获取标题
        content_json = json.loads(content)
        title = content_json.get('postTitle', '')
        target_posts.append({
            'id': post_id,
            'author_id': author_id,
            'title': title,
            'create_at': create_at
        })

    conn.close()
    return target_posts

def get_user_mapping():
    """获取用户ID映射关系"""
    # 从源数据库获取所有用户
    conn_sqlite = sqlite3.connect(SOURCE_DB)
    cursor_sqlite = conn_sqlite.cursor()
    cursor_sqlite.execute("SELECT id, username FROM USER_INFORMATION")
    source_users = {row[0]: row[1] for row in cursor_sqlite.fetchall()}
    conn_sqlite.close()

    # 从目标数据库获取所有用户
    conn_mysql = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                                 password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
    cursor_mysql = conn_mysql.cursor()
    cursor_mysql.execute("SELECT id, username FROM users")
    target_users = {row[1]: row[0] for row in cursor_mysql.fetchall()}
    conn_mysql.close()

    # 创建映射：源用户ID -> 目标用户ID
    user_mapping = {}
    for source_id, username in source_users.items():
        if username in target_users:
            user_mapping[source_id] = target_users[username]

    return user_mapping, source_users, target_users

if __name__ == "__main__":
    print_section("评论迁移 - 准备工作")

    # 获取源帖子数据
    source_posts = get_source_posts()
    print(f"\n源帖子数量: {len(source_posts)}")

    # 显示源帖子信息
    print("\n源帖子列表:")
    for post_id in sorted(source_posts.keys()):
        post = source_posts[post_id]
        comments_count = len(post['post'].get('comments', []))
        print(f"  帖子ID {post_id}: {post['post']['title']} (评论数: {comments_count})")

    # 获取目标帖子数据
    target_posts = get_target_posts()
    print(f"\n目标帖子数量: {len(target_posts)}")

    # 显示目标帖子信息
    print("\n目标帖子列表:")
    for i, post in enumerate(target_posts[:10], 1):  # 只显示前10条
        print(f"  {i}. ID: {post['id']}, 标题: {post['title'][:30]}...")
    if len(target_posts) > 10:
        print(f"  ... 还有 {len(target_posts) - 10} 条")

    # 获取用户映射
    user_mapping, source_users, target_users = get_user_mapping()
    print(f"\n用户映射关系: 找到 {len(user_mapping)} 个匹配的用户")

    # 显示未匹配的用户
    unmatched_source = set(source_users.keys()) - set(user_mapping.keys())
    if unmatched_source:
        print(f"\n未匹配的源用户 (ID - 用户名):")
        for user_id in sorted(list(unmatched_source)[:10]):
            print(f"  {user_id} - {source_users[user_id]}")
        if len(unmatched_source) > 10:
            print(f"  ... 还有 {len(unmatched_source) - 10} 个")

    # 统计评论数据
    total_comments = 0
    comments_per_post = {}
    for post_id, post in source_posts.items():
        comments = post['post'].get('comments', [])
        comments_count = len(comments)
        total_comments += comments_count
        if comments_count > 0:
            comments_per_post[post_id] = comments_count

    print(f"\n评论统计:")
    print(f"  总评论数: {total_comments}")
    print(f"  有评论的帖子数: {len(comments_per_post)}")

    print_section("准备完成")