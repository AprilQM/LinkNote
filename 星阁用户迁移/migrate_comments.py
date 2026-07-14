import sqlite3
import pymysql
import json
import os
import time
import threading

# 源数据库配置（SQLite）
SOURCE_DB = 'star.db'

# 目标数据库配置（MySQL）
DB_USER = 'root'
DB_PASSWORD = 'Admin_888'
DB_HOST = '139.224.222.205'
DB_PORT = 3306
DB_NAME = 'link_note'

# 雪花ID生成器（从用户迁移脚本复制）
def _current_millis() -> int:
    return int(time.time() * 1000)

class TypedSnowflakeIDGenerator:
    def __init__(self, type_id: int = 0):
        if not (0 <= type_id < 32):
            raise ValueError("type_id must be between 0 and 31")

        self.type_id = type_id
        self.sequence_bits = 7
        self.type_id_bits = 5
        self.max_sequence = (1 << self.sequence_bits) - 1
        self.type_id_shift = self.sequence_bits
        self.timestamp_left_shift = self.sequence_bits + self.type_id_bits
        self.epoch = 1704067200000
        self.sequence = 0
        self.last_timestamp = -1
        self.lock = threading.Lock()

    def generate_id(self) -> int:
        with self.lock:
            timestamp = _current_millis()

            if timestamp < self.last_timestamp:
                raise RuntimeError("Clock moved backwards. Refusing to generate id.")

            if timestamp == self.last_timestamp:
                self.sequence = (self.sequence + 1) & self.max_sequence
                if self.sequence == 0:
                    while timestamp <= self.last_timestamp:
                        timestamp = _current_millis()
            else:
                self.sequence = 0

            self.last_timestamp = timestamp

            return (
                    ((timestamp - self.epoch) << self.timestamp_left_shift)
                    | (self.type_id << self.type_id_shift)
                    | self.sequence
            )

COMMENT_ID_TYPE = 3  # 评论类型
comment_id_gen = TypedSnowflakeIDGenerator(type_id=COMMENT_ID_TYPE)

def generate_comment_id() -> int:
    return comment_id_gen.generate_id()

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

    cursor.execute("SELECT id, author_id, content, create_at FROM posts")
    posts = cursor.fetchall()

    target_posts = {}
    for post in posts:
        post_id, author_id, content, create_at = post
        content_json = json.loads(content)
        title = content_json.get('postTitle', '')
        target_posts[title] = {
            'id': post_id,
            'author_id': author_id,
            'title': title,
            'create_at': create_at
        }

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

    return user_mapping

def migrate_comments():
    """迁移评论数据"""
    print("="*80)
    print("  开始迁移评论")
    print("="*80)

    # 获取数据
    source_posts = get_source_posts()
    target_posts = get_target_posts()
    user_mapping = get_user_mapping()

    # 统计
    total_comments = 0
    migrated_comments = 0
    skipped_comments = 0
    failed_posts = []

    # 遍历源帖子
    for source_post_id, source_post in source_posts.items():
        source_title = source_post['post']['title']
        comments = source_post['post'].get('comments', [])

        if not comments:
            continue

        total_comments += len(comments)

        # 通过标题匹配目标帖子
        if source_title not in target_posts:
            print(f"\n警告: 找不到匹配的目标帖子: {source_title}")
            failed_posts.append(source_title)
            skipped_comments += len(comments)
            continue

        target_post_id = target_posts[source_title]['id']
        print(f"\n迁移帖子: {source_title} (源ID: {source_post_id} -> 目标ID: {target_post_id})")
        print(f"  评论数: {len(comments)}")

        # 连接数据库
        conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                              password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
        cursor = conn.cursor()

        # 遍历评论
        for comment in comments:
            source_user_id = comment['commentator']['id']
            content = comment['content']

            # 检查用户是否已迁移
            if source_user_id not in user_mapping:
                print(f"    跳过评论: 用户ID {source_user_id} 未迁移")
                skipped_comments += 1
                continue

            target_user_id = user_mapping[source_user_id]

            # 生成评论ID
            comment_id = generate_comment_id()

            # 插入评论
            try:
                sql = """
                INSERT INTO comments (id, content, post_id, sender_id, parent_id, target_id, create_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (comment_id, content, target_post_id, target_user_id, None, None, int(time.time())))
                migrated_comments += 1
                print(f"    ✓ 迁移评论 ID: {comment_id}, 用户: {target_user_id}")
            except Exception as e:
                print(f"    ✗ 迁移失败: {e}")
                skipped_comments += 1

        # 提交事务
        conn.commit()
        conn.close()

    # 输出统计
    print("\n" + "="*80)
    print("  迁移完成")
    print("="*80)
    print(f"  总评论数: {total_comments}")
    print(f"  成功迁移: {migrated_comments}")
    print(f"  跳过评论: {skipped_comments}")

    if failed_posts:
        print(f"\n  以下帖子无法匹配:")
        for title in failed_posts:
            print(f"    - {title}")

    print("="*80)

if __name__ == "__main__":
    migrate_comments()
