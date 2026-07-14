import sqlite3
import pymysql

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

def check_source_post_data():
    """检查源数据库中的帖子/项目数据"""
    print_section("源数据库 - 检查帖子/项目相关数据")

    conn = sqlite3.connect(SOURCE_DB)
    cursor = conn.cursor()

    # 查看 PROJECT 表的所有数据
    cursor.execute("SELECT * FROM PROJECT")
    rows = cursor.fetchall()
    cursor.execute("PRAGMA table_info(PROJECT);")
    col_names = [col[1] for col in cursor.fetchall()]

    print(f"\nPROJECT 表数据（共{len(rows)}条）:")
    print(f"字段: {col_names}")
    for i, row in enumerate(rows[:5], 1):  # 只显示前5条
        print(f"第{i}行: {row}")

    # 查看 GUEST 表的所有数据（可能包含帖子内容）
    cursor.execute("SELECT * FROM GUEST")
    rows = cursor.fetchall()
    cursor.execute("PRAGMA table_info(GUEST);")
    col_names = [col[1] for col in cursor.fetchall()]

    print(f"\nGUEST 表数据（共{len(rows)}条）:")
    print(f"字段: {col_names}")
    for i, row in enumerate(rows[:5], 1):
        print(f"第{i}行: {row}")

    # 搜索可能包含评论的表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [table[0] for table in cursor.fetchall()]

    print(f"\n所有表: {tables}")

    # 查看每个表的完整结构
    for table in tables:
        print(f"\n{'='*80}")
        print(f"表: {table} - 完整结构")
        print(f"{'='*80}")
        cursor.execute(f"PRAGMA table_info({table});")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  {col[1]:<25} {col[2]:<20} {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")

        cursor.execute(f"SELECT * FROM {table} LIMIT 3")
        rows = cursor.fetchall()
        if rows:
            cursor.execute(f"PRAGMA table_info({table});")
            col_names = [col[1] for col in cursor.fetchall()]
            print(f"\n示例数据:")
            for i, row in enumerate(rows, 1):
                print(f"  第{i}行:")
                for j, val in enumerate(row):
                    val_str = str(val)
                    if len(val_str) > 50:
                        val_str = val_str[:50] + "..."
                    print(f"    {col_names[j]:<25}: {val_str}")

    conn.close()

def check_target_posts_comments():
    """检查目标数据库中的帖子和评论数据"""
    print_section("目标数据库 - 检查帖子和评论数据")

    conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                          password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
    cursor = conn.cursor()

    # 查看 posts 表结构
    cursor.execute("DESCRIBE posts")
    columns = cursor.fetchall()
    print("\nposts 表结构:")
    for col in columns:
        print(f"  {col[0]:<20} {col[1]:<20} {'NOT NULL' if col[2] == 'NO' else ''} {'PRIMARY KEY' if col[3] == 'PRI' else ''}")

    # 查看 posts 表数据统计
    cursor.execute("SELECT COUNT(*) FROM posts")
    count = cursor.fetchone()[0]
    print(f"\nposts 表数据行数: {count}")

    # 查看 posts 表前3条数据
    cursor.execute("SELECT * FROM posts LIMIT 3")
    rows = cursor.fetchall()
    cursor.execute("DESCRIBE posts")
    col_names = [col[0] for col in cursor.fetchall()]

    print("\nposts 表示例数据:")
    for i, row in enumerate(rows, 1):
        print(f"\n  第{i}行:")
        for j, val in enumerate(row):
            val_str = str(val)
            if len(val_str) > 60:
                val_str = val_str[:60] + "..."
            print(f"    {col_names[j]:<20}: {val_str}")

    # 查看 comments 表结构
    cursor.execute("DESCRIBE comments")
    columns = cursor.fetchall()
    print(f"\n\ncomments 表结构:")
    for col in columns:
        print(f"  {col[0]:<20} {col[1]:<20} {'NOT NULL' if col[2] == 'NO' else ''} {'PRIMARY KEY' if col[3] == 'PRI' else ''}")

    # 查看 comments 表数据统计
    cursor.execute("SELECT COUNT(*) FROM comments")
    count = cursor.fetchone()[0]
    print(f"\ncomments 表数据行数: {count}")

    # 查看 comments 表前3条数据
    cursor.execute("SELECT * FROM comments LIMIT 3")
    rows = cursor.fetchall()
    cursor.execute("DESCRIBE comments")
    col_names = [col[0] for col in cursor.fetchall()]

    print("\ncomments 表示例数据:")
    for i, row in enumerate(rows, 1):
        print(f"\n  第{i}行:")
        for j, val in enumerate(row):
            val_str = str(val)
            if len(val_str) > 60:
                val_str = val_str[:60] + "..."
            print(f"    {col_names[j]:<20}: {val_str}")

    # 查看 post_users 表（帖子-用户关联）
    try:
        cursor.execute("DESCRIBE `post_users`")
        columns = cursor.fetchall()
        print(f"\n\npost_users 表结构:")
        for col in columns:
            print(f"  {col[0]:<20} {col[1]:<20} {'NOT NULL' if col[2] == 'NO' else ''} {'PRIMARY KEY' if col[3] == 'PRI' else ''}")

        cursor.execute("SELECT COUNT(*) FROM `post_users`")
        count = cursor.fetchone()[0]
        print(f"\npost_users 表数据行数: {count}")

        if count > 0:
            cursor.execute("SELECT * FROM `post_users` LIMIT 3")
            rows = cursor.fetchall()
            cursor.execute("DESCRIBE `post_users`")
            col_names = [col[0] for col in cursor.fetchall()]

            print("\npost_users 表示例数据:")
            for i, row in enumerate(rows, 1):
                print(f"\n  第{i}行:")
                for j, val in enumerate(row):
                    val_str = str(val)
                    if len(val_str) > 60:
                        val_str = val_str[:60] + "..."
                    print(f"    {col_names[j]:<20}: {val_str}")
    except Exception as e:
        print(f"\npost_users 表查询错误: {e}")

    conn.close()

if __name__ == "__main__":
    print_section("数据库详细检查")

    # 检查源数据库
    check_source_post_data()

    # 检查目标数据库
    check_target_posts_comments()

    print_section("检查完成")