import pymysql

# 目标数据库配置
DB_USER = 'root'
DB_PASSWORD = 'Admin_888'
DB_HOST = '139.224.222.205'
DB_PORT = 3306
DB_NAME = 'link_note'

def verify_migration():
    """验证评论迁移结果"""
    print("="*80)
    print("  评论迁移验证")
    print("="*80)

    conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                          password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
    cursor = conn.cursor()

    # 获取评论总数
    cursor.execute("SELECT COUNT(*) FROM comments")
    total_count = cursor.fetchone()[0]
    print(f"\n当前comments表总评论数: {total_count}")

    # 获取迁移的评论（按create_at排序，最新的在前）
    cursor.execute("""
        SELECT c.id, c.content, c.post_id, c.sender_id, c.create_at,
               p.id as post_id, p.content as post_content
        FROM comments c
        JOIN posts p ON c.post_id = p.id
        ORDER BY c.create_at DESC
        LIMIT 10
    """)
    recent_comments = cursor.fetchall()

    print("\n最近的10条评论:")
    print(f"{'评论ID':<20} {'帖子ID':<20} {'评论内容':<30}")
    print("-"*80)
    for comment in recent_comments:
        comment_id, content, post_id, sender_id, create_at, post_id_real, post_content = comment
        content_str = content[:27] + "..." if len(content) > 30 else content
        print(f"{comment_id:<20} {post_id:<20} {content_str:<30}")

    # 按帖子分组统计评论数
    cursor.execute("""
        SELECT p.id, JSON_EXTRACT(p.content, '$.postTitle') as title, COUNT(c.id) as comment_count
        FROM posts p
        LEFT JOIN comments c ON p.id = c.post_id
        GROUP BY p.id
        HAVING comment_count > 0
        ORDER BY comment_count DESC
    """)
    posts_with_comments = cursor.fetchall()

    print(f"\n有评论的帖子（共{len(posts_with_comments)}个）:")
    print(f"{'帖子ID':<20} {'标题':<30} {'评论数':<10}")
    print("-"*80)
    for post in posts_with_comments[:10]:  # 只显示前10个
        post_id, title, comment_count = post
        title_str = title[:27] + "..." if title and len(title) > 30 else title
        print(f"{post_id:<20} {title_str:<30} {comment_count:<10}")

    if len(posts_with_comments) > 10:
        print(f"... 还有 {len(posts_with_comments) - 10} 个帖子")

    conn.close()
    print("\n" + "="*80)
    print("  验证完成")
    print("="*80)

if __name__ == "__main__":
    verify_migration()