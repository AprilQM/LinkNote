import sqlite3
import pymysql
from pprint import pprint

# 源数据库配置（SQLite）
SOURCE_DB = 'star.db'

# 目标数据库配置（MySQL）
DB_USER = 'root'
DB_PASSWORD = 'Admin_888'
DB_HOST = '139.224.222.205'
DB_PORT = 3306
DB_NAME = 'link_note'

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def check_sqlite_db():
    """检查SQLite数据库结构"""
    print_section("源数据库 结构")

    conn = sqlite3.connect(SOURCE_DB)
    cursor = conn.cursor()

    # 获取所有表名
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()
    print("\n所有表:")
    for table in tables:
        print(f"  - {table[0]}")

    # 查看每个表的结构和数据
    for table in tables:
        table_name = table[0]
        print_section(f"表: {table_name}")

        # 获取表结构
        cursor.execute(f"PRAGMA table_info({table_name});")
        columns = cursor.fetchall()
        print("\n表结构:")
        for col in columns:
            print(f"  {col[1]} {col[2]} {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")

        # 获取数据统计
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"\n数据行数: {count}")

        # 查看前3条数据示例
        if count > 0:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
            rows = cursor.fetchall()
            cursor.execute(f"PRAGMA table_info({table_name});")
            col_names = [col[1] for col in cursor.fetchall()]

            print("\n示例数据:")
            for i, row in enumerate(rows, 1):
                print(f"  第{i}行:")
                for j, val in enumerate(row):
                    val_str = str(val)
                    if len(val_str) > 50:
                        val_str = val_str[:50] + "..."
                    print(f"    {col_names[j]}: {val_str}")

    conn.close()

def check_mysql_db():
    """检查MySQL数据库结构"""
    print_section("目标数据库 结构")

    try:
        conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                              password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
        cursor = conn.cursor()

        # 获取所有表名
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print("\n所有表:")
        for table in tables:
            print(f"  - {table[0]}")

        # 查看每个表的结构和数据
        for table in tables:
            table_name = table[0]
            print_section(f"表: {table_name}")

            # 获取表结构
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            print("\n表结构:")
            for col in columns:
                print(f"  {col[0]} {col[1]} {'NOT NULL' if col[2] == 'NO' else ''} {'PRIMARY KEY' if col[3] == 'PRI' else ''} {'DEFAULT: ' + str(col[4]) if col[4] else ''}")

            # 获取数据统计
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\n数据行数: {count}")

            # 查看前3条数据示例
            if count > 0:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                rows = cursor.fetchall()
                cursor.execute(f"DESCRIBE {table_name}")
                col_names = [col[0] for col in cursor.fetchall()]

                print("\n示例数据:")
                for i, row in enumerate(rows, 1):
                    print(f"  第{i}行:")
                    for j, val in enumerate(row):
                        val_str = str(val)
                        if len(val_str) > 50:
                            val_str = val_str[:50] + "..."
                        print(f"    {col_names[j]}: {val_str}")

        conn.close()

    except Exception as e:
        print(f"\n错误: {e}")

if __name__ == "__main__":
    print_section("开始检查数据库结构")

    # 检查源数据库
    check_sqlite_db()

    # 检查目标数据库
    check_mysql_db()

    print_section("检查完成")