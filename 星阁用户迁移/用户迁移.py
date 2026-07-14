from cryptography.fernet import Fernet
import sqlite3
import base64
import pymysql
from pprint import pprint
import time
from passlib.context import CryptContext
import threading


# SECRET_KEY = b'vKzhTks8IF-E1XOrY9a7DDtlRQznkdWJirXVV9m3-4g='


# def decrypt_message(encrypted_message):
# 	# 确保 encrypted_message 是字节类型
# 	if isinstance(encrypted_message, str):
# 		encrypted_message = encrypted_message.encode('utf-8')

# 	f = Fernet(SECRET_KEY)
# 	decrypted_message = f.decrypt(encrypted_message)
# 	return decrypted_message.decode()


# sql_ = "SELECT username,password,email,register_time FROM USER_INFORMATION"

# conn = sqlite3.connect('STAR.db')
# cursor = conn.cursor()
# cursor.execute(sql_)
# user_data = cursor.fetchall()

user_data = open('users.txt', 'r', encoding='utf-8').readlines()


# def get_timestamp(time_str):
#     return int(time.mktime(time.strptime(time_str, '%Y-%m-%d')))



def _current_millis() -> int:
    return int(time.time() * 1000)


class TypedSnowflakeIDGenerator:
    def __init__(self, type_id: int = 0):
        """
        初始化带类型的精简雪花ID生成器
        :param type_id: ID 类型 (0 ~ 31)
        """
        if not (0 <= type_id < 32):
            raise ValueError("type_id must be between 0 and 31")

        self.type_id = type_id

        # 位分配
        self.sequence_bits = 7  # 每毫秒 128 个 ID (0-127)
        self.type_id_bits = 5  # 32 种类型 (0-31)
        self.max_sequence = (1 << self.sequence_bits) - 1  # 127

        self.type_id_shift = self.sequence_bits
        self.timestamp_left_shift = self.sequence_bits + self.type_id_bits  # 7 + 5 = 12

        # 起始时间戳：2024-01-01 00:00:00 UTC (毫秒)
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
                    # 序列号用完，等待下一毫秒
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


# === 类型常量定义 ===
USER_ID_TYPE = 1  # 用户

# === 预创建生成器===
user_id_gen = TypedSnowflakeIDGenerator(type_id=USER_ID_TYPE)


# === 便捷函数 ===
def generate_user_id() -> int:
    return user_id_gen.generate_id()


#数据库
AUTO_CREATE_DB=True
DB_USER='root'
DB_PASSWORD='Admin_888'
DB_HOST='139.224.222.205'
DB_PORT=3306
DB_NAME='link_note'


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(password: str) -> str:
    """
    对明文密码进行哈希
    """
    salt = 'p7YvTcE5sGhJfN8Ud1B3xK9LmQw2RnZ'
    return pwd_context.hash(password+salt)


def base64_encode(data: str):
    """
    对数据进行 Base64 编码
    """
    return base64.b64encode(data.encode('utf-8')).decode('utf-8')


def add_user_to_mysql(username, password, register_type, register_value, register_time):
    conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
    cursor = conn.cursor()
    sql = "INSERT INTO users (id, username, register_type, register_value, password_hash, last_check_in, experience, slogan, avatar, background, login_at, created_at, updated_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
    cursor.execute(sql, (generate_user_id(), username, register_type, register_value, password, 0, 0, '这个人很懒，什么都没留下~', None, None, 0, register_time, time.time()))
    conn.commit()
    conn.close()
    


# 检查数据库结构
def check_db_structure():
    print("\n" + "="*80)
    print("  检查数据库结构")
    print("="*80)

    # 检查SQLite数据库
    print("\n【源数据库 - SQLite (star.db)】")
    conn_sqlite = sqlite3.connect('star.db')
    cursor_sqlite = conn_sqlite.cursor()

    # 获取所有表名
    cursor_sqlite.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor_sqlite.fetchall()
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
        cursor_sqlite.execute(f"PRAGMA table_info({table_name});")
        columns = cursor_sqlite.fetchall()
        print("\n表结构:")
        for col in columns:
            print(f"  {col[1]:<20} {col[2]:<15} {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")

        # 获取数据统计
        cursor_sqlite.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor_sqlite.fetchone()[0]
        print(f"\n数据行数: {count}")

        # 查看数据示例
        if count > 0:
            cursor_sqlite.execute(f"SELECT * FROM {table_name} LIMIT 2")
            rows = cursor_sqlite.fetchall()
            cursor_sqlite.execute(f"PRAGMA table_info({table_name});")
            col_names = [col[1] for col in cursor_sqlite.fetchall()]

            print("\n示例数据 (前2条):")
            for i, row in enumerate(rows, 1):
                print(f"\n  第{i}行:")
                for j, val in enumerate(row):
                    val_str = str(val)
                    if len(val_str) > 60:
                        val_str = val_str[:60] + "..."
                    print(f"    {col_names[j]:<20}: {val_str}")

    conn_sqlite.close()

    # 检查MySQL数据库
    print("\n" + "="*80)
    print("\n【目标数据库 - MySQL (link_note)】")
    print("="*80)

    try:
        conn_mysql = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER,
                                     password=DB_PASSWORD, db=DB_NAME, charset='utf8mb4')
        cursor_mysql = conn_mysql.cursor()

        # 获取所有表名
        cursor_mysql.execute("SHOW TABLES")
        tables = cursor_mysql.fetchall()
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
            cursor_mysql.execute(f"DESCRIBE {table_name}")
            columns = cursor_mysql.fetchall()
            print("\n表结构:")
            for col in columns:
                print(f"  {col[0]:<20} {col[1]:<15} {'NOT NULL' if col[2] == 'NO' else ''} {'PRIMARY KEY' if col[3] == 'PRI' else ''}")

            # 获取数据统计
            cursor_mysql.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor_mysql.fetchone()[0]
            print(f"\n数据行数: {count}")

            # 查看数据示例
            if count > 0:
                cursor_mysql.execute(f"SELECT * FROM {table_name} LIMIT 2")
                rows = cursor_mysql.fetchall()
                cursor_mysql.execute(f"DESCRIBE {table_name}")
                col_names = [col[0] for col in cursor_mysql.fetchall()]

                print("\n示例数据 (前2条):")
                for i, row in enumerate(rows, 1):
                    print(f"\n  第{i}行:")
                    for j, val in enumerate(row):
                        val_str = str(val)
                        if len(val_str) > 60:
                            val_str = val_str[:60] + "..."
                        print(f"    {col_names[j]:<20}: {val_str}")

        conn_mysql.close()

    except Exception as e:
        print(f"\n错误: {e}")

    print("\n" + "="*80)
    print("  检查完成")
    print("="*80 + "\n")


# 运行数据库结构检查
check_db_structure()
    
    