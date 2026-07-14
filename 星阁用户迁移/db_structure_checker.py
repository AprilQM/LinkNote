import sqlite3
import sys
import os

# 添加路径以找到pymysql
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

try:
    import pymysql
except ImportError:
    print("错误: 无法导入pymysql模块")
    print("请运行: pip install pymysql")
    sys.exit(1)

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

def check_sqlite_db():
    """检查SQLite数据库结构"""
    print_section("源数据库 - SQLite (star.db)")

    try:
        conn = sqlite3.connect(SOURCE_DB)
        cursor = conn.cursor()

        # 获取所有表名
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("\n所有表:")
        for table in tables:
            print(f"  - {table[0]}")

        # 查看每个表的详细结构
        for table in tables:
            table_name = table[0]
            print(f"\n{'='*80}")
            print(f"表: {table_name}")
            print(f"{'='*80}")

            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            print("\n表结构:")
            print(f"{'字段名':<20} {'类型':<15} {'是否必填':<10} {'是否主键':<10}")
            print("-"*80)
            for col in columns:
                not_null = "NOT NULL" if col[3] else ""
                primary_key = "PRIMARY KEY" if col[5] else ""
                print(f"{col[1]:<20} {col[2]:<15} {not_null:<10} {primary_key:<10}")

            # 获取数据统计
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\n数据行数: {count}")

            # 查看数据示例
            if count > 0:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 2")
                rows = cursor.fetchall()
                cursor.execute(f"PRAGMA table_info({table_name});")
                col_names = [col[1] for col in cursor.fetchall()]

                print("\n示例数据 (前2条):")
                for i, row in enumerate(rows, 1):
                    print(f"\n  第{i}行:")
                    for j, val in enumerate(row):
                        val_str = str(val)
                        if val_str == 'None':
                            val_str = 'NULL'
                        if len(val_str) > 60:
                            val_str = val_str[:60] + "..."
                        print(f"    {col_names[j]:<20}: {val_str}")

        conn.close()

    except Exception as e:
        print(f"\n错误: {e}")

def check_mysql_db():
    """检查MySQL数据库结构"""
    print_section("目标数据库 - MySQL (link_note)")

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

        # 查看每个表的详细结构
        for table in tables:
            table_name = table[0]
            print(f"\n{'='*80}")
            print(f"表: {table_name}")
            print(f"{'='*80}")

            # 获取表结构
            cursor.execute(f"DESCRIBE {table_name}")
            columns = cursor.fetchall()
            print("\n表结构:")
            print(f"{'字段名':<20} {'类型':<20} {'是否必填':<10} {'是否主键':<10} {'默认值':<15}")
            print("-"*80)
            for col in columns:
                not_null = "NOT NULL" if col[2] == 'NO' else ""
                primary_key = "PRIMARY KEY" if col[3] == 'PRI' else ""
                default_val = str(col[4]) if col[4] else ""
                print(f"{col[0]:<20} {col[1]:<20} {not_null:<10} {primary_key:<10} {default_val:<15}")

            # 获取数据统计
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"\n数据行数: {count}")

            # 查看数据示例
            if count > 0:
                cursor.execute(f"SELECT * FROM {table_name} LIMIT 2")
                rows = cursor.fetchall()
                cursor.execute(f"DESCRIBE {table_name}")
                col_names = [col[0] for col in cursor.fetchall()]

                print("\n示例数据 (前2条):")
                for i, row in enumerate(rows, 1):
                    print(f"\n  第{i}行:")
                    for j, val in enumerate(row):
                        val_str = str(val)
                        if val is None or val_str == 'None':
                            val_str = 'NULL'
                        if len(val_str) > 60:
                            val_str = val_str[:60] + "..."
                        print(f"    {col_names[j]:<20}: {val_str}")

        conn.close()

    except Exception as e:
        print(f"\n错误: {e}")

if __name__ == "__main__":
    print_section("数据库结构检查工具")

    # 检查源数据库
    check_sqlite_db()

    # 检查目标数据库
    check_mysql_db()

    print_section("检查完成")
